# Prueba de notificaciones Bluetooth — fase 3

Versión: fase-3-notify-02. Una notificación es un mensaje que la placa envía al teléfono sin que este solicite una lectura. En este ensayo generamos un evento artificial mediante un comando; no simulamos una medición del sensor ni lo presentamos como accidente detectado.

## Qué cambiamos

Conservamos el dispositivo SIDAM-F3 y el servicio 7a1d0001-8e10-4b7c-a321-19d8c0f2b601. En este servicio:

| Característica | Permisos | Uso |
|---|---|---|
| 7a1d0002-8e10-4b7c-a321-19d8c0f2b601 | READ y NOTIFY | Leer LINK_READY o recibir TEST_EVENT:n |
| 7a1d0003-8e10-4b7c-a321-19d8c0f2b601 | WRITE, con respuesta | Solicitar un ensayo escribiendo TEST |

La lectura manual sigue devolviendo LINK_READY; el último evento aparece en las notificaciones, no cambia ese valor de lectura. El contador n identifica emisiones de prueba desde el arranque, no accidentes. El mensaje cabe en el tamaño básico de intercambio BLE sin negociar un paquete mayor.

Al escribir TEST programamos el envío para aproximadamente un segundo después, sin detener el ciclo de adquisición. Rechazamos comandos distintos, tamaños incorrectos, peticiones sin suscripción y un segundo TEST mientras ya hay uno pendiente. Al desconectar o desactivar la suscripción cancelamos el envío pendiente. No reintentamos ni almacenamos eventos para una futura conexión. La aceptación de la escritura confirma la programación, no la recepción del aviso; las notificaciones BLE no incluyen confirmación de recepción a nivel de aplicación.

## Ensayo en Xiaomi 12 Lite con Android 14

1. Desconectar la sesión anterior de nRF Connect y volver a buscar SIDAM-F3. Si aparecen las propiedades antiguas, desconectar y actualizar los servicios con Refresh services; si persisten, cerrar y volver a abrir la app.
2. Conectar y abrir el servicio cuyo identificador comienza con 7a1d0001.
3. En 7a1d0002 habilitar notificaciones con el icono de varias flechas descendentes. Confirmar que queda activado; la flecha de lectura individual no activa la suscripción.
4. En 7a1d0003 pulsar escribir, elegir formato Text/UTF-8, introducir TEST en mayúsculas, sin espacios ni salto de línea, y enviar como escritura con respuesta. Si se utiliza formato hexadecimal, los cuatro bytes son 54 45 53 54.
5. Sin pulsar leer, esperar aproximadamente un segundo: esperamos TEST_EVENT:1 en la característica 7a1d0002 o en el registro. El número puede ser mayor si ya se enviaron eventos desde el arranque.
6. Repetir y verificar otro evento con contador distinto. Guardar una captura de la suscripción y del registro donde se vean la escritura y la notificación.

El icono de notificaciones puede variar según la versión de nRF Connect. «Unknown Service» y «Unknown Characteristic» son nombres genéricos de la herramienta para nuestros identificadores propios.

## Casos complementarios

- Sin habilitar notificaciones, TEST debe devolver error y no programar un evento.
- Un comando diferente o con salto de línea debe devolver error.
- Desconectar y reconectar exige volver a habilitar notificaciones; no debe aparecer un evento pendiente de la conexión anterior.
- Mantener el sensor funcionando durante las pruebas y registrar intervalos seriales. Un mensaje de envío correcto en consola no sustituye la evidencia de recepción del teléfono.

## Alcance

Este incremento no activa audio, cuenta regresiva, cancelación, detección ni llamadas. Tampoco valida uso en segundo plano, alcance o seguridad de producción. Las pruebas del teléfono se documentan como pendientes hasta recibir evidencia real.

## Resultado observado — 19 de noviembre de 2026

Prueba positiva comprobada con capturas originales: recibimos TEST_EVENT:2 y TEST_EVENT:3 en el Xiaomi mediante nRF Connect. Consultar la bitácora y los archivos android_notify_evento_2_20261119.png y android_notify_evento_3_20261119.png en evidencias/fase3/. Los casos complementarios permanecen pendientes; este resultado no acredita detección de accidentes ni aplicación Android propia.
