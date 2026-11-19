# Versión actual: 0.5 — ensayo físico suave

Usar firmware fase-3-ensayo-06. El botón de activación envía ARM_SOFT: 1.20 g y 30 grados/s, seguidos de 1.5 s de reposo. Origen E identifica sensor real con parámetros reducidos; D/S/T mantienen sus significados. Véase [procedimiento](../docs/11_ensayo_fisico_suave.md). La prueba física queda pendiente de evidencia.

# SIDAM Android — aplicaciones de pruebas

## Versión vigente 0.4

Añade [prueba integrada sintética](../docs/10_prueba_integrada_sintetica.md) con firmware fase-3-replay-05. En vigilancia y con el detector físico desactivado, Probar secuencia sintética en el detector procesa datos ficticios y espera reconocimiento antes de iniciar la prealerta. La app muestra el origen T explícitamente. No requiere golpes ni activa llamadas. La validación en el Xiaomi de esta ruta queda pendiente de nuevas evidencias.

## Antecedente de la versión 0.3

Añade activación explícita del detector experimental del sensor y su estado mediante una segunda suscripción BLE. Requiere firmware fase-3-detector-04. Inicia desactivado al arrancar la placa. Consultar [detector experimental](../docs/09_detector_experimental.md): primero reposo y movimientos suaves, sin golpes ni caídas. La pantalla distingue origen simulado de patrón experimental del sensor. La app conserva uso en primer plano, sin llamadas; salir no desactiva la detección en la placa.

## Antecedente de la versión 0.2

Incluye prealerta de ensayo y cancelación confirmada por la ESP32. Requiere firmware fase-3-prealert-03. Consultar [procedimiento de prealerta](../docs/08_prealerta_y_cancelacion.md) para los nuevos controles y pruebas. Al conectar lee S:n:estado:segundos. Conserva el evento TEST anterior, disponible en vigilancia. El logo aprobado aparece en el encabezado y el icono. Las transiciones físicas de esta versión se mantienen pendientes hasta recibir evidencia del Xiaomi.

## Antecedente de la versión 0.1

El procedimiento siguiente describe la prueba inicial de enlace y sonido que ya comprobamos; sus capturas y APK se conservan como historial.

Aplicación nativa para comprobar el enlace Bluetooth y un aviso sonoro con el firmware fase-3-notify-02. Teléfono de referencia: Xiaomi 12 Lite con Android 14. No solicita acceso a contactos ni permisos de llamada; no realiza llamadas, no detecta accidentes y no envía mensajes.

## Instalación y prueba

1. Instalar el APK de depuración. Android puede solicitar autorización para instalar desde la aplicación utilizada para abrirlo.
2. Cerrar o desconectar nRF Connect: la placa admite un teléfono conectado a la vez.
3. Abrir SIDAM · Pruebas y mantener la pantalla abierta. Pulsar Buscar placa y conceder permiso para dispositivos cercanos.
4. Elegir la placa encontrada. Esperar «Conectado · avisos activados»: confirma que la placa aceptó la suscripción.
5. Ajustar el volumen multimedia y pulsar Solicitar evento de prueba. Esperar TEST_EVENT:n y un sonido de cuatro segundos. Pulsar Detener sonido para cortarlo antes.
6. Repetir el ensayo. Guardar capturas del último evento y del registro. Al salir de la pantalla detenemos el audio y desconectamos; volver exige buscar de nuevo.

«Probar sonido del teléfono» solo prueba el reproductor local y no acredita recepción Bluetooth. «Detener sonido» silencia la app; aún no envía una cancelación al sensor. Los eventos recibidos son ensayos solicitados mediante TEST, nunca accidentes. El audio usa la salida seleccionada por Android, que podría ser un intercomunicador; hay que comprobarlo físicamente. No forzamos volumen ni prometemos audio con pantalla bloqueada.

La app busca por el identificador del servicio, no únicamente por el nombre anunciado. Si hay varias placas se selecciona una de la lista. La búsqueda termina a los 12 segundos y la preparación de una conexión vence a los 15 segundos. Mostramos errores y permitimos repetir manualmente. No hay reconexión automática todavía. Los registros permanecen en memoria durante la sesión, sin grabar contactos ni enviar datos a Internet.

## Compilar

JDK 17, Android SDK con plataforma 35 y Gradle 8.11.1. Crear local.properties con sdk.dir apuntando al SDK propio o definir ANDROID_HOME. Con el wrapper de Gradle:

```sh
./gradlew assembleDebug
```

APK generado: app/build/outputs/apk/debug/app-debug.apk. Utiliza una firma de depuración: es una entrega de laboratorio, no una publicación en Play Store. No guardar claves privadas de publicación en el repositorio.

Pruebas de mensajes sin teléfono: `tests/run.sh` (JDK 17). Comprueban qué mensajes reconocemos; no sustituyen pruebas de radio, sonido ni ciclo de vida en Android.

## Decisiones

Usamos Java, Android Views y componentes Material para mantener pocas dependencias y exponer las API BLE con claridad. La primera versión funciona en primer plano. El soporte de segundo plano requiere un incremento separado con pruebas de permisos, servicio y restricciones de energía de Xiaomi. El código admite Android 8 o superior; el objetivo de validación física sigue siendo Android 14, aún pendiente hasta probar este APK.

## Fuentes

- Conexión BLE: https://developer.android.com/develop/connectivity/bluetooth/ble/connect-gatt-server
- Permisos: https://developer.android.com/develop/connectivity/bluetooth/bt-permissions
- Audio: https://developer.android.com/media/optimize/audio-focus

## Estado de verificación de esta entrega

Compilación y Android Lint ejecutados; pruebas de protocolo correctas. Quedan avisos no bloqueantes de traducción de textos, compatibilidad futura y versiones de dependencias. La inspección visual en emulador no pudo completarse por fallos de arranque del dispositivo virtual disponible. La instalación, BLE, audio, salida al intercomunicador y comportamiento al salir siguen pendientes de verificar en el Xiaomi. No presentamos la evidencia de nRF Connect como evidencia de esta app.

### Actualización de la prueba física

El 19 de noviembre se recibió video de la app en el Xiaomi: se observa suscripción, recepción de TEST_EVENT:4 tras solicitar TEST y ejecución de audio; el usuario confirmó el funcionamiento sonoro. Video y fotogramas se conservan en evidencias/fase3/android/. La salida concreta (altavoz/intercomunicador), la detención manual y el segundo plano siguen pendientes de caracterizar. Esta evidencia actualiza el estado de validación física indicado anteriormente.
