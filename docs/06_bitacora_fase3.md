# Bitácora de fase 3

## 16 de noviembre de 2026 — reconexión

Conectamos el montaje de fase 2 sin botón ni zumbador. La computadora reconoció la ESP32-C3 en /dev/ttyACM0. Leímos el firmware existente sin reemplazarlo: recibimos 250 filas válidas de 19 campos; entre la primera y la última transcurrieron 4.98 s. Guardamos los valores originales en evidencias/fase3/reconexion_20261116.json. El inicio de la lectura incluyó una cabecera parcial; no la contamos como muestra. Esta prueba confirma recepción durante ese intervalo, no ausencia absoluta de errores ni estabilidad prolongada.

## Decisión de interfaz

Utilizaremos un Xiaomi 12 Lite con Android 14. A solicitud del equipo, proponemos reemplazar el zumbador por sonido generado en la aplicación móvil, con posible salida al intercomunicador del teléfono. La compatibilidad del intercomunicador y el funcionamiento con la pantalla bloqueada siguen pendientes. No hemos conectado botón ni buzzer. La llamada al contacto de emergencia todavía no está implementada.

## Primer incremento: diagnóstico Bluetooth

Conservamos fase-2 y trabajamos en la rama fase-3. Añadimos un servicio Bluetooth de bajo consumo mediante NimBLE, biblioteca incluida en ESP-IDF. El dispositivo se anuncia como SIDAM-F3. Una característica de solo lectura devuelve LINK_READY, que significa «el enlace responde», no «detección de accidentes lista» ni «sensor libre de fallos». La adquisición serial mantiene sus 19 columnas y ajustes anteriores. Los mensajes de diagnóstico adicionales se distinguen de las filas numéricas.

- Servicio: 7a1d0001-8e10-4b7c-a321-19d8c0f2b601.
- Característica de lectura: 7a1d0002-8e10-4b7c-a321-19d8c0f2b601.
- Una conexión simultánea; al desconectar, vuelve a anunciarse.
- Primer ensayo de laboratorio sin emparejamiento autenticado; no transporta datos personales ni órdenes de llamada. La seguridad del enlace queda pendiente para la integración.

La compilación inicial falló porque el entorno anterior tenía dependencias para Python 3.14 y ejecutaba Python 3.15. Preparamos un entorno aislado temporal con Python 3.12 y las restricciones de versiones de ESP-IDF; no modificamos la instalación original.

## Pruebas por ejecutar desde el teléfono

1. Buscar SIDAM-F3 con un cliente BLE y conectar.
2. Abrir el servicio indicado y leer la característica: esperamos LINK_READY.
3. Desconectar y comprobar que vuelve a aparecer; reconectar y leer de nuevo.
4. Conservar capturas de búsqueda, conexión y lectura junto con el registro serial.

Estas pruebas solo acreditarán el enlace y la lectura. Faltan notificaciones de eventos, app propia, audio, cancelación, detección y llamada. No usaremos una captura simulada como evidencia del teléfono.

Fuente de implementación consultada: ejemplo bleprph y cabeceras NimBLE de la instalación local ESP-IDF v6.1-beta1; https://github.com/espressif/esp-idf/tree/v6.1-beta1/examples/bluetooth/nimble/bleprph .

## Resultado de compilación y carga

Compilamos correctamente con ESP-IDF v6.1-beta1 y Python 3.12 aislado. Binario: 502096 bytes, dentro de la partición de aplicación de 1 MB. Cargamos el firmware fase-3-enlace-ble-01; la herramienta verificó el hash escrito y reinició la placa. Conservamos los registros de compilación y carga en evidencias/fase3/.

Tras la carga recibimos 249 filas válidas durante una ventana de cinco segundos. El archivo arranque_ble_01.txt corresponde a esa lectura posterior: no contiene el arranque completo ni confirma por sí solo el anuncio de radio. La búsqueda, conexión y lectura desde Android siguen pendientes; no declaramos validado el enlace físico hasta observarlas.

## 19 de noviembre de 2026 — conexión y lectura desde Android comprobadas

Probamos el enlace con nRF Connect en el Xiaomi 12 Lite con Android 14. La captura original `evidencias/fase3/android_ble_lectura_20261119.png` muestra el dispositivo SIDAM-F3 conectado (CONNECTED), sin vínculo persistente de emparejamiento (NOT BONDED). Descubrimos el servicio 7a1d0001-8e10-4b7c-a321-19d8c0f2b601 y leímos su característica 7a1d0002-8e10-4b7c-a321-19d8c0f2b601, con propiedad READ. Recibimos los bytes 4C-49-4E-4B-5F-52-45-41-44-59, que representan el texto LINK_READY.

**Resultado:** comprobamos conexión, descubrimiento del servicio y lectura de un mensaje desde el teléfono. La etiqueta «Unknown Service» de nRF Connect solo indica que el servicio propio no tiene un nombre reconocido por esa herramienta; la lectura coincide con nuestro diseño.

La captura no acredita desconexión y reconexión, alcance, estabilidad prolongada, autenticación, recepción de notificaciones espontáneas ni funcionamiento con pantalla bloqueada. Esas pruebas siguen pendientes. Tampoco acredita todavía detección de accidentes, audio o llamadas. Las menciones anteriores a enlace pendiente describen el estado previo a esta prueba.

**Siguiente incremento previsto:** incorporar notificaciones de eventos de prueba, para que el teléfono reciba cambios sin solicitar cada lectura, y distinguirlas claramente de una detección física. Después integraremos la aplicación y la cancelación.
