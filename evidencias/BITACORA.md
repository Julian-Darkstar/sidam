# Bitácora experimental

Fecha de preparación: 15 de octubre de 2026.
Hardware confirmado por el equipo: ESP32-C3 SuperMini + MPU6050.
Situación inicial declarada: componentes todavía sin conectar.

Registro histórico inicial: aún no había capturas. El estado vigente se resume al final de esta bitácora.

| Prueba | Fecha | Responsable | Archivo CSV / imagen | Resultado medido | Aceptación / observaciones |
|---|---|---|---|---|---|
| P01 | Pendiente | Por asignar | Pendiente | No ejecutada | |
| P02 | Pendiente | Por asignar | Pendiente | No ejecutada | |
| P03 | Pendiente | Por asignar | Pendiente | No ejecutada | |
| P04 | Pendiente | Por asignar | Pendiente | No ejecutada | |
| P05 | Pendiente | Por asignar | Pendiente | No ejecutada | |
| P06 | Pendiente | Por asignar | Pendiente | No ejecutada | |
| P07 | Pendiente | Por asignar | Pendiente | No ejecutada | |

En cada sesión registrar versión ESP-IDF, configuración, puerto, fotografía, orientación del sensor, duración, errores y cambios realizados. Las gráficas deben provenir del CSV de esa sesión. No usar señales sintéticas como evidencia física.


## Primer arranque reportado por el equipo

- I2C: responde en 0x68 con SDA=GPIO4 y SCL=GPIO5.
- WHO_AM_I: 0x70, identidad documentada del MPU6500.
- Firmware inicial: rechazó esa identidad porque solo admitía MPU6050.
- Ajuste: reconocimiento de ambos modelos y configuración específica del DLPF de aceleración del MPU6500.
- Pendiente: cargar el ajuste y registrar muestras físicas. Esta observación todavía no aprueba P01–P06.

## Adquisición confirmada por log compartido el 15 de octubre de 2026

El equipo reportó arranque correcto con SDA=GPIO4, SCL=GPIO5, dirección I2C=0x68 e identidad MPU6500 (WHO_AM_I=0x70). La aplicación superó las verificaciones de configuración y emitió la cabecera y seis filas CSV, con timestamps 362, 382, 402, 422, 442 y 462 ms.

Observaciones del fragmento: intervalo constante de 20 ms; aceleración X entre 1.02118 y 1.02484 g, Y y Z cercanas a cero. Esto es compatible con gravedad principalmente sobre X si el sensor estaba inmóvil en esa orientación. Giro Y entre 1.70992 y 1.98473 grados/s: posible sesgo si estaba inmóvil, pendiente de medir en una captura prolongada. Las columnas EMA cambian suavemente y la primera muestra coincide con la entrada, conforme a la inicialización implementada.

Alcance de la evidencia: demuestra inicialización y adquisición en este fragmento; no demuestra estabilidad prolongada, calibración, respuesta por eje ni reducción cuantificada del ruido. Pendientes captura de reposo de 30 s, movimientos, gráficas y análisis. P01 tiene evidencia de arranque; P02–P06 continúan pendientes de ejecución completa.

## Primera captura CSV y gráfica reales

Archivos: `reposo_01.csv` y `reposo_01.png` (se conservan los nombres originales).

- 1487 muestras; duración entre primera y última muestra: 29.800 s.
- Intervalo mediano: 20 ms; máximo: 40 ms; sin intervalos mayores de 40 ms.
- Mediana de magnitud de aceleración: 1.02290 g.
- La captura contiene cambios de orientación y rotaciones evidentes. Se clasifica como prueba exploratoria de movimiento, pese al nombre «reposo».
- La gráfica muestra seis ejes y comparación sin EMA/EMA, con suavizado y retardo visibles.
- No utilizar medias de giro o desviaciones estándar de esta captura como estimaciones de sesgo o ruido en reposo. Tampoco acredita aún cada movimiento controlado de P03/P04.
- Próxima prueba: `reposo_02.csv`, 30 s con el módulo inmóvil durante toda la captura, para evaluar P02 y P05. La primera captura no basta para aprobar P06, que requiere 60 s y revisión de errores seriales.

## Captura de reposo 02 — resultados reportados por el equipo

Archivos: `reposo_02.csv` y `reposo_02.png`. Captura indicada como inmóvil.

1497 muestras en 29.920 s; intervalo mediano y máximo de 20 ms; sin huecos >40 ms. Mediana de magnitud: 1.02534 g.

| Eje | Media sin EMA | Desviación sin EMA | Desviación EMA | Reducción de desviación |
|---|---:|---:|---:|---:|
| ax (g) | 1.02433 | 0.00341 | 0.00088 | 74.186% |
| ay (g) | -0.03710 | 0.00317 | 0.00144 | 54.783% |
| az (g) | 0.02577 | 0.00676 | 0.00549 | 18.710% |
| gx (grados/s) | 0.11166 | 0.45576 | 0.22213 | 51.262% |
| gy (grados/s) | 1.93385 | 0.32576 | 0.21477 | 34.073% |
| gz (grados/s) | 0.31481 | 0.19026 | 0.12011 | 36.871% |

P02 y P05 satisfacen los criterios numéricos internos propuestos sobre esta captura de reposo. El resultado depende de que el módulo permaneciera inmóvil. Las medias de giro son estimaciones de sesgo en esta sesión; no se ha aplicado corrección ni validado su estabilidad térmica. La magnitud está aproximadamente 2.53% por encima de 1 g, sin constituir una calibración de acelerómetro. No se deduce ausencia de errores I2C solo del CSV; revisar monitor. P03/P04 (orientaciones y giros por eje), P06 (60 s) y P07 (arranque sin sensor) siguen pendientes.

## Orientaciones 01 — revisión del CSV completo

1996 muestras en 39.960 s. Se identifican intervalos estables compatibles con +X (4–8 s: ~1.02 g), -Z (14–18 s: ~-0.96 g) y -Y (24–30 s: ~-1.01 g), tiempos relativos al inicio del CSV. Al final aparece una orientación oblicua. No hay mesetas que acrediten -X, +Y y +Z; P03 queda parcialmente demostrada y requiere completar esas posiciones. Las transiciones muestran movimiento, pero no sustituyen giros controlados por eje para P04. Se genera `orientaciones_01_completa.png` desde el CSV para incluir toda la captura; la imagen en vivo original solo conserva las últimas 500 muestras.

## Orientaciones 02 — revisión del CSV

1236 muestras en 24.740 s; intervalo mediano 20 ms, máximo 40 ms. Meseta +Y entre 6–14 s con ~0.984 g y meseta +Z entre 18–24 s con ~1.04–1.05 g (tiempos relativos al inicio). Se acreditan +Y y +Z; -X no aparece como posición estable. Junto con orientaciones_01 hay evidencia de cinco de las seis posiciones de P03. Falta una captura breve con X cercano a -1 g y Y/Z cercanos a cero.

## Captura denominada orientacion_menos_x

Archivo encontrado y revisado: 492 muestras en 9.820 s. Descartando el primer segundo, medianas ax=0.122345 g, ay=0.97766 g, az=0.10962 g. Los datos corresponden principalmente a +Y, no a -X; el nombre del archivo no acredita la orientación. No se requiere repetir las otras cinco posiciones. La posición -X sigue sin evidencia confirmada.

## Segundo intento de -X

`orientacion_menos_x_02.csv`: 488 muestras en 9.740 s. Entre 4–6 s medianas ax=+1.0222 g, ay=+0.0046 g, az=-0.0182 g; corresponde a +X. Entre 6–8 s se mantiene +X. Pendiente inversión de esa postura para registrar -X. No es un fallo del firmware.

## Tercer intento de -X

`orientacion_menos_x_03.csv`: 498 muestras en 9.960 s. De 4–6 s medianas ax=+0.1036 g, ay=-1.0107 g, az=+0.1352 g; corresponde principalmente a -Y. Al final hay inclinación adicional. -X sigue pendiente. Se añade lectura numérica EMA y eje dominante a la visualización para verificar la postura por datos y evitar indicaciones basadas en el USB de la placa.

## Cuarto intento de -X y alcance de la prueba

`orientacion_menos_x_04.csv`: 1986 muestras en 39.740 s. Se observan varias orientaciones, pero no un tramo continuo que cumpla ax entre -1.15 y -0.85 g con |ay| y |az| menores de 0.25 g. No se acredita -X. Se conserva la evidencia sin etiquetarla como aprobada.

La prueba de seis caras es una propuesta interna de caracterización, no un entregable explícito del cronograma. Se deja P03 como caracterización parcial (cinco orientaciones acreditadas), con -X pendiente y sin usarla como bloqueo para la entrega de adquisición, filtrado y visualización de fase 2. No se declara calibración completa de seis caras.


## -X confirmada en captura continua — P03 completada

`orientacion_continua_01.csv`: 12797 muestras, duración total 256.200 s. Se identifica un tramo continuo de -X desde 167.360 hasta 183.940 s relativos al inicio (16.580 s), con ax entre -1.15 y -0.85 g y |ay|/|az| menores de 0.25 g. Medianas: ax=-0.97321 g, ay=+0.01459 g, az=+0.14117 g. La componente Z residual indica cierta inclinación; la componente dominante es -X.

Se extrae ese intervalo sin alterar los timestamps ni los valores en `menos_x_confirmado.csv` y se genera `menos_x_confirmado.png`. Con las capturas anteriores quedan registradas las seis orientaciones de P03. Esto verifica respuesta por eje y signo; no equivale a calibración completa de seis caras ni a validación de detección de accidentes. P04 (giros controlados), P06 (60 s de estabilidad con revisión de errores) y P07 continúan pendientes según el protocolo interno.


## Estado consolidado — revisión del 16 de octubre de 2026

- P01: inicialización y adquisición comprobadas en log real.
- P02: reposo_02.csv, 1497 muestras en 29.920 s, intervalos de 20 ms.
- P03: seis orientaciones identificadas; no equivale a calibración completa.
- P05: menor desviación estándar EMA en los seis canales.
- P04, P06 y P07: pendientes según protocolo, sin resultados físicos inventados.
- Informe de Google Docs actualizado con requisitos, extractos de código, plan de pruebas, incidencias, figuras y comparación documental con SisFall y el controlador de Espressif. Bibliografía depurada y citas APA añadidas.
- El diagrama de conexiones propuesto no se añadió durante esta revisión; continúa sujeto a autorización específica.
