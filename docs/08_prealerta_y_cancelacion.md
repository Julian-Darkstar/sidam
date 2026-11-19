# Prealerta de ensayo y cancelación

Incremento del 19 de noviembre de 2026. Firmware fase-3-prealert-03 y app Android 0.2. La práctica Bluetooth independiente y su APK 0.1 se conservan como registros de la versión anterior.

## Qué implementamos

La ESP32 controla una ventana de 15 segundos. El teléfono muestra el tiempo recibido; no decide por su cuenta si vence el plazo. Iniciamos esta ventana únicamente con un comando de simulación, todavía sin detección física ni llamadas. No conectamos un botón físico en este incremento.

| Estado | Significado y comportamiento |
|---|---|
| Vigilancia de ensayo | Podemos iniciar una prealerta artificial desde la app. No significa que ya exista detección automática. |
| Prealerta | Sonido repetido en primer plano y cuenta de segundos comunicada por la placa. El botón de cancelación envía el identificador del ensayo. |
| Cancelación confirmada | La placa aceptó la cancelación antes del vencimiento. La app detiene el sonido. Dos segundos después la placa vuelve a vigilancia. |
| Alerta de prueba | Venció el plazo; mostramos la confirmación y un sonido corto. No hacemos llamadas. Para otro ensayo hay que pulsar Finalizar ensayo y volver a vigilancia. |

La cancelación al llegar exactamente al plazo se rechaza. Un comando dirigido a otro identificador también se rechaza. Repetir la cancelación durante su estado de confirmación no inicia una operación distinta. Al apagar o reiniciar la placa se pierde el estado de ensayo; no implementamos persistencia de emergencias en esta versión.

## Pérdida de Bluetooth

La placa conserva el reloj aunque el teléfono se desconecte. Al reconectar, la app habilita notificaciones y lee el estado actual. Si el plazo venció sin teléfono, devuelve alerta de prueba. La app no supone cancelación al salir ni realiza una llamada al reconectar. El audio se detiene al abandonar la pantalla o perder la conexión.

Mientras recibimos prealertas, verificamos la llegada de actualizaciones. Si pasan 3.5 s sin otro estado, detenemos el audio de prealerta y solicitamos una lectura; no inventamos que el evento se canceló ni que venció. Las notificaciones no confirman recepción a nivel de aplicación y el sonido continúa dependiendo del teléfono.

## Protocolo BLE

Conservamos el servicio 7a1d0001 y las características 7a1d0002 (lectura y avisos) y 7a1d0003 (escritura). El resto de cada UUID es -8e10-4b7c-a321-19d8c0f2b601.

- SIM inicia un ensayo si estamos en vigilancia o cancelación confirmada.
- CANCEL:n cancela el ensayo n si aún está en prealerta.
- RESET:n vuelve desde alerta de prueba a vigilancia, con identificador coincidente.
- TEST conserva el evento breve anterior, disponible en vigilancia y sin otra emisión pendiente.
- S:n:PRE:t comunica el ensayo y sus segundos restantes.
- S:n:WATCH:0, S:n:CANCEL:0 y S:n:ALERT:0 comunican los otros estados.

La lectura ahora devuelve el estado S:... y sustituye LINK_READY en este firmware. La app 0.2 exige el firmware nuevo. Los paquetes caben en 20 bytes. El temporizador revisa el reloj cada 250 ms y notifica los cambios de segundos o de estado; no bloquea el muestreo del sensor. El contador se limita a seis dígitos y reinicia con la placa, por lo que no identifica eventos de forma persistente entre reinicios.

## Pruebas para el Xiaomi

Instalar la app 0.2 sobre la anterior, desconectar nRF Connect y abrir SIDAM. Buscar la placa y esperar avisos activados y el estado de vigilancia.

1. Pulsar Iniciar prealerta de prueba. Verificar el tiempo descendente y sonido. Antes de cero, pulsar Estoy bien y cancelar prealerta. Esperar Cancelación confirmada y el retorno a vigilancia. Guardar video.
2. Iniciar otro ensayo y dejar pasar los 15 segundos. Esperar Alerta de prueba confirmada, sin llamada. Pulsar Finalizar ensayo para volver a vigilancia. Guardar video.
3. Iniciar otro ensayo, salir de la app unos 20 segundos y volver a conectar. Esperar la alerta vencida de la placa. Guardar video. No confundir la detención del sonido al salir con una cancelación.
4. Consultar estado mediante el botón de lectura cuando haya duda sobre la conexión. Registrar los errores y las interrupciones.

No se necesitan golpes ni caídas. El botón Detener sonido silencia localmente; no cancela la prealerta. El botón Estoy bien requiere respuesta de la placa para mostrar la cancelación. Las pruebas físicas anteriores deben registrarse como pendientes hasta recibir sus evidencias.

## Validación de software

Extraemos la máquina de estados a sidam_prealert.c, independiente de Bluetooth, para comprobar con un reloj controlado las transiciones, el límite de tiempo y comandos obsoletos. Las pruebas en firmware/tests/prealert_test.c se compilan con un compilador C del equipo; no son ensayos del sensor. En Java conservamos las 11 pruebas previas y añadimos 14 casos de formato de estado válido e inválido. Los resultados se guardan en evidencias/fase3/prealerta/.

El logo aprobado se incorpora al encabezado y al icono de la app 0.2. No editamos el contenido de la práctica independiente para hacer parecer que ya mostraba estas nuevas funciones. No medimos precisión de detección ni capacidad de atención de emergencias.

## Actualización de evidencia física del 19 de noviembre de 2026

La primera prueba cuenta con capturas del Xiaomi: vigilancia, prealerta con 13 segundos y cancelación confirmada por la placa. Se conservan en evidencias/fase3/prealerta/. No se acreditan con estas imágenes el sonido, la duración total o el retorno posterior a vigilancia. Los ensayos de vencimiento y desconexión siguen pendientes. La práctica Bluetooth anterior permanece sin cambios.

### Vencimiento observado

Una captura posterior muestra Alerta de prueba confirmada y el botón para finalizar el ensayo. La evidencia está en evidencias/fase3/prealerta/android_plazo_agotado_20261119.png. Confirma el estado final mostrado por la app; no constituye una medición de los 15 segundos ni evidencia de una llamada. El retorno manual y el ensayo con desconexión siguen pendientes.

### Salida de la pantalla observada

Se confirmó la detención del sonido al salir y se recibió una captura con la sesión detenida. Falta reconectar para comprobar el estado que conservó la ESP32. Este resultado no equivale a cancelación ni a validación de ejecución en segundo plano.

### Aviso de vencimiento confirmado

En el Xiaomi se confirmó que el aviso al llegar a cero dura cuatro segundos, conforme al código. El sonido termina y el estado de alerta permanece hasta finalizar el ensayo. Esta confirmación resuelve la duda anterior sobre reproducción continua; no equivale a una medición instrumental de duración.

### Recuperación del estado comprobada en un ensayo

Tras la confirmación del procedimiento de desconexión durante la cuenta y posterior reconexión, recibimos una captura con conexión activa y alerta de prueba confirmada. Se conserva como android_reconexion_alerta_20261119.png. Comprobamos la recuperación del estado de la placa para este ensayo; no equivale a reconexión automática ni ejecución de la app en segundo plano. El retorno manual posterior a vigilancia queda pendiente de evidencia propia.
