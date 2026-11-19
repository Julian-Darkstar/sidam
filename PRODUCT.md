# SIDAM

## Platform
android

## Users and purpose
Equipo académico que prueba el enlace de un sensor con un Xiaomi 12 Lite, Android 14. El sistema final prevé alertas y contacto de emergencia; este incremento solo prueba comunicación y audio.

## Confirmed scope
Una pantalla de pruebas en español, aprobada el 19 de noviembre de 2026: conexión, último evento y control para detener alarma. Firmware SIDAM-F3 probado con nRF Connect. No realizar llamadas en este incremento. Mantener el reporte y distinguir evidencia física de simulación.

## Implementation
Aplicación nativa Android; elegimos Java y Android Views como decisión de implementación para usar directamente las API BLE y facilitar lectura del código. Uso en primer plano; desconecta y detiene audio al salir. Fondo y funcionamiento con pantalla bloqueada quedan fuera de este incremento.

## Incremento experimental del detector
La app 0.3 incorpora activación explícita y desactivación de la detección, estado de estimación de sesgo y origen del evento. La placa arranca con el detector desactivado y utiliza una secuencia de aceleración, giro y reposo. Los umbrales son experimentales y no certifican accidentes. Las pruebas positivas de software son sintéticas; la interfaz y los negativos físicos nuevos requieren comprobación en el Xiaomi. Se mantiene el funcionamiento en primer plano y sin llamadas.
