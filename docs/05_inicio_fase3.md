# Inicio de fase 3 — diagnóstico del 16 de noviembre de 2026

## Alcance del anteproyecto

La fase 3 promete lógica de impacto, rotación e inmovilidad; prealerta con zumbador y cancelación; y envío de un indicador por Bluetooth de bajo consumo a una aplicación genérica en el teléfono. No requiere desarrollar todavía una aplicación móvil propia. El cronograma original la ubica del 12 de octubre al 6 de noviembre; registramos la ejecución real sin modificar esas fechas.

## Base disponible

Disponemos de ESP32-C3 SuperMini, sensor identificado como MPU6500 por WHO_AM_I=0x70, adquisición I2C, salida CSV y filtro EMA. Usamos SDA=GPIO4, SCL=GPIO5, AD0 a tierra y alimentación USB. El firmware actual todavía no contiene detección, Bluetooth ni cancelación.

Podemos comenzar el software sin nuevos componentes. Para la demostración completa falta confirmar un zumbador, su circuito de manejo según tensión/corriente, un pulsador de cancelación y un teléfono con aplicación cliente BLE. No elegimos conexiones del zumbador hasta conocer sus características. Batería, cargador y montaje definitivo en casco corresponden a integración posterior.

## Decisiones y limitaciones

- El anteproyecto menciona cancelación tanto de 10 como de 15 segundos y alerta en menos de 3 segundos. Debemos distinguir detección/prealerta de envío definitivo; no es posible esperar 15 segundos antes del envío y enviar esa misma alerta en menos de 3 segundos desde el impacto. Propuesta pendiente: ventana configurable de 15 segundos y medir por separado los tiempos de detección, cancelación y notificación.
- Los rangos actuales, ±2 g y ±250 grados/s, fueron elegidos para movimiento suave. Revisaremos rangos, frecuencia y escalas antes de ensayos de detección. El MPU6500 admite hasta ±16 g y ±2000 grados/s, pero eso no garantiza capturar cualquier impacto ni permite validar accidentes reales.
- EMA suaviza y retrasa los picos. Separaremos el camino de visualización del usado para evaluar eventos; los umbrales serán parámetros experimentales, no valores clínicos ni resultados validados.
- El sesgo de giro Y observado en reposo fue aproximadamente 1.93385 grados/s. Debemos estimar el sesgo nuevamente antes de usar inmovilidad/rotación como criterios.
- Quedan del protocolo anterior: giros suaves en ambos sentidos por eje, reposo de 60 segundos con diagnóstico y arranque sin sensor. Los incorporaremos a la verificación inicial sin inventar resultados.

## Secuencia propuesta

1. Conservar la etiqueta fase-2 como referencia y desarrollar en una rama de fase 3.
2. Confirmar arranque y adquisición con el montaje existente, sin cargar firmware nuevo de entrada.
3. Implementar estados: vigilancia, posible evento, prealerta, cancelado y alerta; definir tiempos y comportamiento ante errores del sensor.
4. Probar las transiciones con entradas controladas y datos guardados; distinguir simulación de evidencia física.
5. Implementar un servicio BLE que permita leer estado, recibir avisos y solicitar cancelación; verificar primero el enlace sin depender de provocar un evento físico.
6. Integrar pulsador y zumbador cuando conozcamos sus características; temporizar sin bloquear la adquisición.
7. Guardar logs y evidencias de cancelación, vencimiento de ventana, reconexión y movimientos cotidianos sin alerta. Documentar parámetros y límites del ensayo.

## Conexión inicial

Conectar por USB el montaje que funcionó en fase 2. No cambiar cables con alimentación conectada. Cerrar visualizadores y monitores que ocupen el puerto. La revisión inicial es de diagnóstico; la conexión no autoriza por sí sola a reemplazar el firmware. No necesitamos golpes, caídas ni pruebas sobre una persona.

## Fuentes técnicas consultadas

- Espressif: Bluetooth LE en ESP32-C3 y soporte NimBLE: https://docs.espressif.com/projects/esp-idf/en/stable/esp32c3/api-guides/ble/overview.html
- TDK: especificación MPU6500: https://product.tdk.com/system/files/dam/doc/product/sensor/mortion-inertial/imu/data_sheet/mpu-6500-datasheet2.pdf
- Anteproyecto original: cronograma de fase 3 y matriz de riesgos (PDF conservado en anteproyecto/ del espacio de trabajo).
