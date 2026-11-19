# Detección experimental a partir del sensor

Firmware fase-3-detector-04 y app 0.3. Fecha del incremento: 19 de noviembre de 2026. Añadimos una primera regla temporal para estudiar una secuencia de aceleración, giro y reposo. No es un clasificador validado de accidentes ni utiliza todavía llamadas, GPS o el botón físico.

## Activación y uso inicial

El detector arranca desactivado. La simulación de prealerta permanece disponible como prueba independiente. Instalar la app 0.3, conectar con el firmware 04 y pulsar Activar detección experimental. Dejar el montaje sobre una mesa, inmóvil, unos segundos. La app debe pasar de Estimando sesgo a Detector experimental activo. Para terminar, pulsar Desactivar detección; este control no cancela una prealerta que ya esté en curso.

No golpeamos la placa, no dejamos caer el montaje y no probamos con una persona ni en circulación. La primera comprobación física es de reposo y movimientos manuales suaves, donde no esperamos alertas. El caso positivo se prueba inicialmente con datos sintéticos en el código del detector, identificado como tal. No interpretamos que un movimiento suave no dispare como un fallo: el umbral no pretende detectar una simple inclinación.

Salir de la app corta audio y conexión, pero no desactiva el detector de la placa. Al reconectar se consultan tanto la prealerta vigente como el estado del detector. Al reiniciar la ESP32 pierde sus eventos y vuelve a detector desactivado. No implementamos almacenamiento persistente de emergencias.

## Configuración del sensor y escalas

| Ajuste | Versión anterior | Incremento actual |
|---|---|---|
| Rango de aceleración | ±2 g | ±8 g, registro ACCEL_CONFIG=0x10 |
| Conversión de aceleración | 16384 cuentas por g | 4096 cuentas por g |
| Rango de velocidad angular | ±250 grados/s | ±1000 grados/s, GYRO_CONFIG=0x10 |
| Conversión de giro | 131 cuentas por grado/s | 32.8 cuentas por grado/s |
| Divisor de muestreo | 19, 50 Hz nominales | 9, 100 Hz nominales |
| Tarea de adquisición | 20 ms | 10 ms |

Conservamos DLPF=3 y, para MPU6500, ACCEL_CONFIG2=3. El cambio amplía el margen antes de saturación y reduce resolución. La tasa se verifica con timestamps reales, no solo con el divisor programado. El módulo se identificó previamente como MPU6500 por WHO_AM_I=0x70. No trasladamos pines ni alimentación: seguimos con SDA=4, SCL=5 y USB.

El CSV conserva sus 19 campos y unidades físicas, pero los valores crudos ahora corresponden a rangos distintos. No se deben convertir las capturas nuevas con los factores antiguos. EMA con alfa 0.2 permanece para comparación visual; el detector recibe las unidades físicas antes de EMA, aunque esas lecturas ya pasan por el filtro interno del sensor. Ampliar el rango no garantiza capturar cualquier impacto.

## Reglas iniciales y su significado

Todos los valores siguientes son parámetros de ingeniería propuestos para el banco de pruebas, no umbrales clínicos, legales ni valores de una certificación.

1. Estimamos el sesgo del giroscopio con al menos 200 lecturas y 1.9 s de datos válidos. Exigimos magnitud de aceleración de 0.85 a 1.15 g y magnitud de giro menor de 10 grados/s durante la estimación. Rechazamos el lote si la desviación por eje de giro supera 1.5 grados/s o la de magnitud de aceleración supera 0.03 g. Esto estima sesgo de giro; no calibra por completo el acelerómetro ni estima postura absoluta.
2. Buscamos una magnitud de aceleración de al menos 3 g, incluida la gravedad que mide el acelerómetro. Un solo punto válido puede abrir un candidato; no lo llamamos impacto confirmado.
3. Dentro de los primeros 1.5 s del candidato exigimos giro corregido de al menos 120 grados/s. Si falta, descartamos la secuencia.
4. Después exigimos 1.5 s continuos compatibles con reposo: magnitud de aceleración entre 0.85 y 1.15 g, giro corregido menor de 8 grados/s y cambio entre vectores consecutivos de aceleración menor de 0.06 g. Si vuelve a moverse, reiniciamos este tiempo. Esto es una condición de baja variación de lectura, no una prueba de inmovilidad absoluta.
5. El candidato completo dispone de hasta 5 s desde el punto de aceleración. Si cumple, solicita la prealerta habitual de 15 s y entra en una pausa de 10 s para evitar repetir el mismo patrón. La placa solo inicia una nueva prealerta si está en vigilancia.

Si pasan más de 50 ms entre dos muestras válidas, o hay timestamps no crecientes o números no finitos, descartamos la secuencia y volvemos a estimar sesgo. Si no llega ningún dato durante más de 100 ms mostramos falta de datos. Una lectura por eje de al menos 7.9 g o 990 grados/s se considera próxima a saturación: no la tratamos como un pico cuantificado y exigimos reposo de nuevo. Esto puede causar falsos negativos; registrarlo es parte de las limitaciones del prototipo.

## Comunicación y origen de los eventos

La característica 7a1d0004-8e10-4b7c-a321-19d8c0f2b601 permite leer y recibir el estado del detector. Envía R:OFF, R:CAL, R:READY, R:IMPACT, R:QUIET, R:COOLDOWN, R:GAP o R:LIMIT. La app traduce esos códigos a mensajes en español.

ARM solicita activar y estimar sesgo, únicamente en vigilancia. DISARM desactiva el detector y no cancela una prealerta ya iniciada. Cada cambio de activación usa una generación interna; la tarea Bluetooth ignora reportes antiguos de otra generación. La adquisición publica cambios mediante una cola y no modifica directamente el estado BLE. La cola se atiende cada 100 ms; el envío al teléfono no es una notificación garantizada de emergencia.

Conservamos S:n:PRE:t para la simulación y usamos D:n:PRE:t para el patrón experimental del sensor. El origen acompaña los estados CANCEL, ALERT y WATCH posteriores. La app diferencia ambos textos. Los comandos CANCEL:n y RESET:n siguen dirigidos al identificador vigente. TEST conserva el diagnóstico breve. Una desconexión no cancela ni desactiva el detector.

## Pruebas de software realizadas

- Detector puro en C con señales sintéticas: estimación de sesgo, un minuto de reposo, secuencia positiva, pausa entre eventos, aceleración sin giro, giro aislado, movimiento sin reposo, huecos de datos, saturación, NaN y timestamps repetidos. No son pruebas físicas del sensor.
- Integración lógica sintética: el detector produce un único evento, genera D:1:PRE:15 y acepta CANCEL:1. Esta prueba no recorre la radio ni el teléfono.
- Máquina de estados: verifica el origen D para sensor y S para simulación, el plazo y las cancelaciones.
- Reproducción offline de reposo_02.csv: 1497 muestras reales anteriores, 29.920 s y cero eventos. La fuente es de fase 2 a 50 Hz y no valida el rango nuevo ni impactos; solo comprueba el tratamiento de una captura de reposo existente.
- Java: casos anteriores y nuevos de protocolo que distinguen D de S y rechazan formatos incompatibles.

Archivos reproducibles en firmware/tests/ y android/tests/. Los resultados están en evidencias/fase3/detector/. El código principal es firmware/main/sidam_detector.c. Las pruebas físicas del incremento quedan pendientes hasta recibir captura o registro nuevo del Xiaomi.

## Próximos ensayos físicos

| Ensayo | Qué esperamos | Estado inicial |
|---|---|---|
| Arranque sin activar | Detector desactivado, adquisición válida | Adquisición recibida; confirmar estado desactivado en la app |
| Activación sobre mesa | Estimación de sesgo y detector listo | Pendiente |
| Reposo al menos 30 s | Sin prealerta del sensor | Pendiente |
| Inclinaciones y giros suaves | Datos presentes y sin prealerta del sensor | Pendiente |
| Desactivación | Estado desactivado sin nuevas detecciones | Pendiente |
| Simulación de regresión | SIM sigue iniciando prealerta y CANCEL la detiene | Pendiente en app 0.3 |

No damos por medidos precisión, sensibilidad, especificidad ni falsos positivos de conducción. La evaluación de la salida por intercomunicador, segundo plano, persistencia, seguridad del enlace, botón físico y llamada al contacto permanecen fuera de este incremento. El informe final de fase 3 y la práctica Bluetooth independiente no se modifican todavía.

## Referencias técnicas

- TDK InvenSense. MPU6500 Register Map and Descriptions: https://invensense.tdk.com/wp-content/uploads/2015/02/MPU-6500-Register-Map2.pdf . Rangos, registros y sensibilidad; los umbrales del detector son decisiones propias de ensayo.
- Espressif. ESP32-C3 Bluetooth LE: https://docs.espressif.com/projects/esp-idf/en/latest/esp32c3/api-guides/ble/overview.html .

## Comprobación de adquisición posterior a la carga

Recibimos 998 muestras válidas durante una observación de 10 s, con 9.99 s entre primera y última. El intervalo mediano fue 10 ms y el máximo 20 ms. No controlamos postura ni activamos la detección desde esta captura. Los valores corroboran el ritmo de adquisición recibido; no prueban ausencia absoluta de pérdida ni una detección de accidentes. Archivos: adquisicion_inicial_04.csv y resumen_adquisicion_04.json en evidencias/fase3/detector/.

Para repetir las comprobaciones de software desde sidam: ejecutar `firmware/tests/run.sh`, `python3 firmware/tests/replay_rest.py` y `android/tests/run.sh` con compilador C, Python y JDK 17 disponibles.

## Evidencia física recibida de la app 0.3

El 19 de noviembre recibimos capturas de búsqueda, conexión, estimación de sesgo y detector activo. Se enviaron fuera de orden, según aclaración del equipo; no inferimos de su orden de envío un reinicio de la estimación. El estado listo está acreditado en android_detector_activo_20261119.png. Reposo prolongado, movimientos suaves y desactivación permanecen pendientes de registro.

### Resultado comunicado del ensayo negativo

Después del procedimiento indicado de reposo y movimientos suaves, el equipo confirmó ausencia de alertas y permanencia en esperando una secuencia. Se registra como observación del ensayo, sin medición independiente de duración ni trazas sincronizadas de cada tramo. No acredita sensibilidad a impactos ni una tasa general de falsos positivos. La prueba positiva del detector continúa respaldada únicamente por entradas sintéticas de software.

### Desactivación confirmada

El equipo confirmó el estado Detector desactivado después de pulsar el control correspondiente. Se registra por confirmación textual, sin captura nueva. La validación positiva física, la precisión de detección y la integración de llamadas siguen pendientes.
