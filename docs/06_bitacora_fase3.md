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

## 19 de noviembre de 2026 — segundo incremento, notificaciones de prueba

Añadimos a la característica de estado la posibilidad de enviar notificaciones y creamos una característica de escritura para TEST. El comando programa un aviso TEST_EVENT:n aproximadamente un segundo después en la cola de Bluetooth, sin detener la adquisición del sensor. Separar el evento de la respuesta de escritura permite comprobar que el teléfono recibe un aviso sin pedir una lectura.

Documentamos el protocolo, las condiciones de rechazo y el procedimiento reproducible en docs/07_prueba_notificaciones_ble.md. Cancelamos eventos pendientes al perder conexión o suscripción. Los eventos son artificiales y no constituyen detecciones físicas. Conservamos como comprobada solo la conexión y lectura de la primera versión; la recepción de notificaciones en Android requiere una nueva captura.

El entorno de Python 3.12 que utilizamos antes estaba en /tmp y ya no existía. Creamos .idf-venv dentro del proyecto, excluido del repositorio, con las versiones de dependencias requeridas por ESP-IDF. Usamos un directorio de compilación independiente, firmware/build-fase3, para no mezclar la configuración del entorno antiguo.

### Verificación del segundo incremento

Compilamos y cargamos fase-3-notify-02; la herramienta verificó el hash escrito. El binario ocupa 0x7ae40 bytes y cabe en la partición de 1 MB. Guardamos compilación y carga en notify_02_compilacion.txt y notify_02_carga.txt. En la lectura posterior de cinco segundos recibimos 249 muestras válidas, con intervalo mediano de 20.0 ms y máximo de 40.0 ms. Conservamos el registro serial y el resumen JSON en evidencias/fase3/. Esta lectura corta no sustituye la prueba prolongada ni la recepción de notificaciones en Android, todavía pendiente.

## 19 de noviembre de 2026 — recepción de notificaciones comprobada en Android

Enviamos el comando TEST desde nRF Connect y observamos TEST_EVENT:2 y TEST_EVENT:3 en dos capturas del Xiaomi 12 Lite con Android 14. Ambas muestran SIDAM-F3 conectado, la característica 7a1d0002 con propiedades NOTIFY y READ, el descriptor de suscripción con «Notifications enabled» y TEST en la característica de escritura 7a1d0003.

Conservamos las capturas originales en evidencias/fase3/android_notify_evento_2_20261119.png y android_notify_evento_3_20261119.png. Los mensajes visibles coinciden con el formato programado y tienen contadores consecutivos: acreditamos recepción de dos eventos de prueba diferentes en el teléfono con la suscripción habilitada. Son eventos solicitados por comando, no detecciones físicas de accidente.

Esta evidencia completa la prueba positiva de notificaciones del segundo incremento. No permite medir el retardo de un segundo, pues no incluye marcas de tiempo precisas de escritura y recepción, ni demuestra estabilidad prolongada, reconexión, funcionamiento en segundo plano o rechazo de comandos inválidos. Esos ensayos continúan pendientes. El número 2 no implica pérdida del evento 1: las capturas aportadas documentan únicamente los eventos 2 y 3.

Siguiente incremento propuesto: aplicación Android que se conecte al servicio y reciba estos eventos, inicialmente con señalización visual y audio de prueba. La detección física, la cancelación y las llamadas se verificarán por separado.

## 19 de noviembre de 2026 — aplicación Android de primer plano

Aprobamos una pantalla de pruebas en español y construimos una app nativa con Java y componentes Material. Busca el identificador del servicio SIDAM, permite elegir la placa y confirma la suscripción antes de habilitar TEST. Al recibir TEST_EVENT:n muestra el evento y reproduce cuatro segundos de sonido; podemos detenerlo manualmente. También permite probar el audio local, claramente identificado para no confundirlo con recepción Bluetooth.

Mantenemos el funcionamiento en primer plano: al salir se detienen el audio, la búsqueda y la conexión. No implementamos llamadas, contactos, cancelación remota ni detección en este incremento. La ruta de audio depende de Android; la salida por intercomunicador requiere un ensayo físico separado.

La compilación del APK de depuración fue correcta. Ejecutamos 11 casos de validación de mensajes (válidos e inválidos); los resultados fueron correctos. Estas pruebas no demuestran comunicación desde la app ni sonido audible en el Xiaomi. Conservamos las evidencias de nRF Connect por separado: acreditan el firmware, no esta aplicación.

Utilizamos JDK 17 aislado para compatibilidad con Gradle 8.11.1 y Android Gradle Plugin 8.9.2. El SDK disponible incluye Android 35, suficiente para compilar con objetivo Android 14. La guía de uso y compilación se encuentra en android/README.md. Primer intento del emulador falló durante el arranque; reintentamos con gráficos simplificados, sin presentar capturas reconstruidas como evidencia.

### Verificación de la aplicación y límites de la evidencia

La revisión Android Lint terminó sin errores. Quedan avisos de compatibilidad con versiones futuras, textos por trasladar a recursos para traducción y actualización opcional de dependencias; conservamos el informe completo. Corregimos los errores de manejo de permisos antes de generar la entrega. Comprobamos que el manifiesto del APK no declara permisos de llamada, contactos ni Internet.

No completamos la inspección visual en emulador: los intentos con el dispositivo virtual API 37 fallaron al arrancar o permanecieron fuera de línea, incluso con gráficos simplificados y sin aceleración. No generamos una imagen sustituta de la interfaz. La presentación, la conexión real y el audio se dejan pendientes de validar en el Xiaomi; este límite se comunicará al entregar el APK.

El paquete de depuración local se entrega como entregables/SIDAM-fase3-pruebas-0.1.apk. Guardamos la huella SHA-256, resultados del protocolo y registros de compilación/Lint en evidencias/fase3/android/. El APK es un archivo generado y no se incluye en el historial de código; el proyecto Android y su lanzador Gradle permiten reconstruirlo. No cargamos cambios nuevos en la ESP32 para este incremento.

## 19 de noviembre de 2026 — prueba física de la aplicación en Xiaomi

Probamos la app en el Xiaomi 12 Lite con Android 14 y confirmamos verbalmente su funcionamiento satisfactorio, incluido el sonido. Conservamos el video original aportado, de 19.365 s, como evidencias/fase3/android/prueba_xiaomi_20261119.mp4. Extraemos fotogramas a los 10 y 17 s, sin reconstruir la interfaz ni modificar el contenido, para facilitar su inclusión posterior en el reporte.

En la grabación observamos la interfaz en modo oscuro con la tipografía configurada por el teléfono. Al inicio aparece el último evento TEST_EVENT:3 y la sesión detenida al salir de la pantalla. El registro visible documenta una nueva conexión y suscripción a las 14:09:26; después aparece una prueba local de sonido. Al final observamos TEST_EVENT:4 y el registro de solicitud/aceptación de TEST a las 14:09:35, recepción a las 14:09:36 e inicio de audio a las 14:09:36. Las marcas del registro tienen resolución de segundos: no son una medición precisa de latencia. La secuencia acredita recepción desde la app propia después de reconectar y la ejecución de la ruta de reproducción. La confirmación del sonido audible procede del reporte de quien realizó el ensayo; no atribuimos una salida específica al altavoz o al intercomunicador sin confirmarla.

Actualizamos el estado anterior de «pendiente en Xiaomi»: contamos ya con evidencia de la interfaz física, conexión/suscripción, recepción del evento de prueba y confirmación de audio. La prueba local de sonido y el audio disparado por recepción están identificados por separado. El control Detener sonido aparece habilitado durante la reproducción y deshabilitado al finalizar; la grabación por sí sola no permite asegurar si el final observado fue manual o automático.

Siguen pendientes detección física, cancelación remota/botón, llamada al contacto, identificación de la salida de audio, funcionamiento en segundo plano y estabilidad prolongada. No consideramos TEST_EVENT una detección de accidente. El siguiente incremento será definir la máquina de estados de detección/prealerta/cancelación y su protocolo con la app, conservando una ruta explícita de ensayos sin llamadas.

## 19 de noviembre de 2026 — propuesta de identidad visual

Preparamos un emblema personalizado de casco para SIDAM a solicitud del equipo. Usamos como referencia la forma deportiva de un casco e incorporamos un sensor y señal inalámbrica alusivos a la adquisición inercial y Bluetooth. Conservamos la propuesta original transparente y su descripción en assets/identidad/. No reemplazamos todavía el icono del APK 0.1 probado; la integración visual se realizará con el siguiente incremento de la aplicación. Este recurso es ilustrativo, no evidencia de funcionamiento del circuito.

## 19 de noviembre de 2026 — práctica independiente de Bluetooth

Elaboramos una práctica adicional sobre conexión BLE, lectura, escritura y notificaciones entre ESP32-C3 y Android, incluyendo app propia y audio de prueba. El documento de 14 páginas incorpora el logo aprobado, los fragmentos de código explicados y capturas reales. Se conserva en practicas/bluetooth/Practica_Bluetooth_ESP32_Android.docx. No modificamos el informe del anteproyecto; la integración final de fase 3 se realizará cuando estén terminadas sus funciones y pruebas.

## 19 de noviembre de 2026 — prealerta controlada por la placa

Implementamos una máquina de estados independiente para vigilancia, prealerta de ensayo, cancelación confirmada y alerta de prueba. La placa mide 15 segundos y valida el identificador al cancelar. El tiempo continúa sin conexión; la app consulta el estado al reconectar. No vinculamos aún el inicio con el sensor ni habilitamos llamadas. Las decisiones y el procedimiento de pruebas se encuentran en docs/08_prealerta_y_cancelacion.md.

Actualizamos la app a 0.2 e incorporamos el logo aprobado. La interfaz presenta el tiempo informado por la placa y espera su confirmación para cancelar. Conservamos TEST como diagnóstico breve. Añadimos 14 casos de protocolo de estados en Java a los 11 casos previos; las pruebas C verifican límites, cancelación y reinicio de ensayo. Ambas compilaciones y la revisión Android Lint terminaron correctamente. La revisión visual y las transiciones físicas en el Xiaomi requieren evidencia nueva; las capturas anteriores acreditan la versión anterior.

### Carga y comprobación serial del incremento de prealerta

Cargamos fase-3-prealert-03 en la ESP32 conectada y la herramienta verificó el hash escrito. En una ventana posterior de cinco segundos recibimos 250 muestras válidas; intervalo mediano 20.0 ms y máximo 20.0 ms. Guardamos el registro, el resumen, las compilaciones y la carga en evidencias/fase3/prealerta/. El APK 0.2 está en entregables/SIDAM-fase3-prealerta-0.2.apk con huella SHA-256. No declaramos comprobadas todavía las transiciones físicas ni la cancelación desde el teléfono. El emulador disponible ya había fallado en la versión anterior; la nueva interfaz requiere revisión en el Xiaomi.

## 19 de noviembre de 2026 — prealerta y cancelación desde el Xiaomi

Recibimos tres capturas originales de la app 0.2 en el Xiaomi. La primera muestra la conexión con avisos activados y vigilancia de ensayo; la segunda muestra prealerta con 13 segundos restantes y el botón Estoy bien y cancelar prealerta habilitado; la tercera muestra Cancelación confirmada por la placa. El logo aprobado aparece en la interfaz real.

Conservamos los archivos en evidencias/fase3/prealerta/: android_vigilancia_20261119.png, android_prealerta_13s_20261119.png y android_cancelacion_confirmada_20261119.png. Acreditamos la visualización del estado inicial, una cuenta restante recibida y la confirmación de cancelación. Las imágenes fijas no miden la duración total del plazo ni demuestran sonido audible, detención del audio o retorno posterior a vigilancia; no declaramos esos resultados adicionales a partir de estas capturas.

La etiqueta Último evento sin mensajes corresponde al diagnóstico TEST_EVENT separado; no niega que la prealerta de ensayo se haya iniciado y cancelado. No cambiamos la práctica Bluetooth independiente: estas evidencias pertenecen al incremento posterior.

Quedan por verificar en el teléfono el vencimiento sin cancelar, el retorno manual desde alerta a vigilancia y la continuidad del plazo al desconectar/reconectar. La detección física, el botón de cancelación y las llamadas siguen sin implementar.

## 19 de noviembre de 2026 — alerta de ensayo por vencimiento

Recibimos una captura adicional de cancelación y una captura del estado Alerta de prueba confirmada con el texto El plazo terminó y No se realizó ninguna llamada. La pantalla conserva conexión con avisos activados y ofrece Finalizar ensayo y volver a vigilancia. Guardamos los archivos android_cancelacion_adicional_20261119.png y android_plazo_agotado_20261119.png en evidencias/fase3/prealerta/.

Acreditamos la visualización del estado de alerta por vencimiento en la app propia. Las capturas no miden la duración exacta del plazo ni muestran todavía el retorno posterior a vigilancia, el sonido o una desconexión durante la cuenta regresiva. La primera imagen corresponde a cancelación y la segunda a alerta; no inferimos que sean estados sucesivos de un mismo ensayo, pues el código exige iniciar un nuevo ensayo después de cancelar.

Quedan pendientes la continuidad del plazo sin conexión, la comprobación del retorno manual y la confirmación del comportamiento sonoro al cancelar. La práctica Bluetooth independiente y el informe compartido permanecen sin cambios.

## 19 de noviembre de 2026 — confirmación del comportamiento sonoro

Durante las pruebas en el Xiaomi confirmamos que el sonido se detuvo al cancelar la prealerta. También reportamos que, al llegar a cero, el sonido permaneció hasta regresar a vigilancia. Esto complementa las capturas con una observación sonora del ensayo; no disponemos de una medición de cuánto tiempo transcurrió entre el vencimiento y el retorno.

La observación del vencimiento debe contrastarse antes de cerrar la verificación: en el código de app 0.2, PRE usa reproducción repetida, mientras que la entrada en ALERT solicita un aviso no repetido con el archivo de cuatro segundos. Volver a WATCH ejecuta stopSound. Por ello no damos por demostrado un bucle indefinido en ALERT ni modificamos la implementación a partir de una duración que no medimos. Conservamos el reporte de campo tal como fue comunicado y dejamos pendiente comprobar la duración después de cero sin tocar la pantalla.

Acreditamos por reporte de la prueba la detención al cancelar y al regresar a vigilancia. Sigue pendiente el ensayo de desconexión y reconexión durante el plazo. No modificamos el APK ni la práctica independiente al registrar esta observación.

## 19 de noviembre de 2026 — salida de la aplicación

Confirmamos que el sonido se detiene al salir de la app. La captura android_salida_sesion_detenida_20261119.png muestra Sesión detenida al salir de la pantalla, ausencia de estado actualizado y disponibilidad de Buscar placa. Conservamos este resultado como verificación del cierre de sesión de la aplicación de primer plano.

Esta observación no demuestra cancelación del ensayo en la ESP32 ni su estado posterior. También es distinta de comprobar cuánto dura el sonido después del vencimiento manteniendo la app abierta: esa duración sigue sin medirse. Para verificar la continuidad del plazo debemos reconectar y leer el estado vigente, sin reiniciar ni desconectar la alimentación de la placa.

## 19 de noviembre de 2026 — duración del aviso al vencer confirmada

Confirmamos durante la prueba del Xiaomi que, al llegar a cero, el aviso sonoro dura cuatro segundos. Esta aclaración resuelve la observación previa: el comportamiento reportado coincide con el audio no repetido previsto al entrar en ALERT. El estado de alerta puede permanecer visible después de terminar el sonido; se abandona mediante Finalizar ensayo y volver a vigilancia.

Registramos la duración como confirmación del ensayo comunicada por el equipo, sin atribuirle precisión instrumental. La cancelación y la salida de la app detienen el audio según las comprobaciones anteriores. La lectura del estado después de desconectar y reconectar sigue pendiente de evidencia; no se acredita con esta confirmación sonora.

## 19 de noviembre de 2026 — recuperación del estado al reconectar

Realizamos el ensayo indicado: salir de la app durante la prealerta y reconectar después del plazo, sin reiniciar ni cortar la alimentación de la placa. Confirmamos su realización y conservamos la captura android_reconexion_alerta_20261119.png en evidencias/fase3/prealerta/.

La pantalla muestra Conectado y avisos activados, Alerta de prueba confirmada, El plazo terminó y el control para finalizar el ensayo. En combinación con la confirmación del procedimiento, acreditamos que en este ensayo el vencimiento no se canceló por salir del cliente y que la app recuperó el estado de alerta de la ESP32 al volver a conectar. La imagen aislada muestra el estado final; no mide el intervalo desconectado ni prueba recuperación automática, funcionamiento en segundo plano o persistencia tras reiniciar la placa.

Estado consolidado de este incremento: contamos con capturas de vigilancia, prealerta, cancelación confirmada, alerta por vencimiento, salida de la app y recuperación de alerta al reconectar. Confirmamos verbalmente que cancelar detiene el sonido y que el aviso de vencimiento dura cuatro segundos. Sigue sin registrarse una captura posterior al botón Finalizar ensayo que acredite el retorno manual a vigilancia. La detección física, el botón y las llamadas siguen pendientes; no consideramos los eventos de ensayo accidentes reales.

## 19 de noviembre de 2026 — primera lógica experimental del sensor

Implementamos un detector temporal en C separado del transporte BLE. Utiliza aceleración, giro corregido y un intervalo de baja variación antes de solicitar la prealerta. Parte desactivado; ARM pide estimación de sesgo en reposo y DISARM detiene nuevas detecciones. No conectamos aún botón, no implementamos llamadas y no realizamos pruebas sobre una persona.

Cambiamos adquisición a ±8 g, ±1000 grados/s y 100 Hz nominales, con factores de conversión 4096 y 32.8. Los 19 campos CSV permanecen, pero no son intercambiables los factores crudos de fase 2. El detector usa valores físicos antes de EMA. Parámetros, criterios de huecos/saturación y limitaciones se explican en docs/09_detector_experimental.md.

La comunicación distingue S para simulaciones y D para patrones experimentales del sensor. Una característica adicional informa si el detector está desactivado, estimando sesgo, listo o revisando un candidato. La app 0.3 permite activarlo y muestra el origen de la prealerta. La placa sigue siendo responsable del plazo y de confirmar cancelaciones.

Pasaron las pruebas sintéticas de detector, integración lógica, estado y protocolo Java. Reprodujimos las 1497 muestras de reposo_02.csv (29.920 s) y obtuvimos cero eventos en esa captura anterior; no la presentamos como ensayo físico nuevo ni como validación de impactos. Conservamos las salidas en evidencias/fase3/detector/. La interfaz, activación y pruebas negativas físicas de este incremento requieren evidencia nueva del Xiaomi.

### Carga y adquisición del firmware del detector

Compilamos y cargamos fase-3-detector-04; la herramienta verificó el hash escrito. La app 0.3 se compiló y pasó Android Lint sin errores, con 42 avisos no bloqueantes conservados en el informe. En una observación serial de 10 s recibimos 998 filas válidas en 9.99 s entre primera y última, con intervalo mediano 10.0 ms y máximo 20.0 ms. Guardamos CSV, registro y resumen en evidencias/fase3/detector/. No controlamos la postura ni activamos el detector con la herramienta de captura; esta medición verifica adquisición, no reposo ni detección.

La instalación y revisión de la interfaz 0.3, la estimación física de sesgo y los ensayos negativos con el detector activado requieren confirmación posterior en el Xiaomi. La práctica Bluetooth independiente y el documento compartido del anteproyecto permanecen sin cambios. El APK de prueba está en entregables/SIDAM-fase3-detector-0.3.apk, con huella registrada.

## 19 de noviembre de 2026 — estimación de sesgo y detector listo en Android

Recibimos tres capturas de la app 0.3: búsqueda con placa encontrada, Estimando sesgo y Detector experimental activo esperando una secuencia. El equipo aclaró que las imágenes se enviaron fuera de orden; no utilizamos su orden de recepción como prueba de una regresión desde listo a estimación ni como diagnóstico de falla.

Conservamos android_busqueda_03_20261119.png, android_estimando_sesgo_posterior_20261119.png y android_detector_activo_20261119.png en evidencias/fase3/detector/. El nombre del segundo archivo es una denominación inicial de guardado, no acredita que el estado ocurriera después de listo. Acreditamos búsqueda, conexión con avisos y presencia de los estados de estimación y listo. Esto no equivale a una calibración completa del sensor ni a validación de detección de accidentes.

No cambiamos código ni cargamos otra versión con motivo de estas capturas. Quedan pendientes reposo prolongado con detector activo, movimientos suaves sin prealerta y desactivación física. La práctica Bluetooth y el documento compartido permanecen sin cambios.

## 19 de noviembre de 2026 — ensayo negativo comunicado con detector activo

Tras indicar reposo sobre mesa durante 30 s y después inclinaciones y giros suaves, el equipo reportó que no apareció ninguna alerta y la app siguió mostrando Detector experimental activo esperando una secuencia. Registramos el resultado como ensayo negativo comunicado por quien realizó la prueba, asociado al procedimiento indicado. No contamos con cronometraje ni registro serial sincronizado para separar o medir exactamente cada tramo.

El resultado es compatible con la regla diseñada: reposo o movimiento suave no satisfacen por sí solos aceleración alta, giro y reposo posterior. No inferimos precisión, tasa general de falsos positivos ni validación de accidentes. Los casos positivos ejecutados hasta ahora siguen siendo sintéticos. Queda por documentar la desactivación desde la app y realizar una prueba positiva controlada del sistema sin confundir simulación con evidencia del sensor.

## 19 de noviembre de 2026 — desactivación confirmada por el equipo

Después de solicitar pulsar Desactivar detección y comprobar Detector desactivado, el equipo confirmó el resultado. Registramos la desactivación como observación comunicada de la app 0.3, sin captura adicional. Con las evidencias anteriores contamos con activación, estado listo, ensayo negativo comunicado y desactivación. Esto no completa la validación de detección física de accidentes: el caso positivo del detector continúa verificado con señales sintéticas y no se han integrado botón físico ni llamadas.

## 19 de noviembre de 2026 — preparación de prueba integrada sintética

Añadimos REPLAY para procesar muestras ficticias conocidas con una instancia del mismo detector que corre en la placa. Esta ruta no llama a SIM para forzar la prealerta: exige el reconocimiento del patrón por sidam_detector_feed. Las entradas del sensor real permanecen separadas y el detector físico debe estar desactivado. El nuevo origen T acompaña la prealerta, su cancelación y el estado posterior; D queda reservado al patrón físico y S al inicio directo.

La secuencia se conserva en firmware/tests/fixtures/, generada por sidam_replay_sample. La prueba de software reconoció el patrón en la muestra 353, tiempo virtual 3520 ms. Comprobamos cancelación T y ausencia de repetición. Añadimos ocho casos de mensajes T en Java y mantuvimos la regresión anterior. El procesamiento por Bluetooth se reparte en ciclos y no sustituye las filas seriales físicas por datos artificiales.

La guía completa está en docs/10_prueba_integrada_sintetica.md. La app 0.4 ofrece un botón explícito y muestra Prealerta por datos sintéticos. La recepción en el Xiaomi, el audio y la cancelación de esta ruta requieren evidencia nueva. No presentamos el caso como detección positiva del sensor físico ni como validación de accidentes.

Compilamos firmware 05 y app 0.4 correctamente; la revisión Android terminó sin errores bloqueantes. Cargamos firmware 05 por USB y verificamos 300 filas físicas CSV durante aproximadamente tres segundos, sin iniciar REPLAY desde la computadora. Las comprobaciones C y Java pasaron. Conservamos los registros de compilación, carga, pruebas y la huella SHA-256 del APK en evidencias/fase3/prueba_integrada_sintetica/. El instalador está en entregables/SIDAM-fase3-prueba-integrada-0.4.apk. La validación de la nueva pantalla y del recorrido por radio en el Xiaomi queda pendiente de la prueba del equipo; no la damos por realizada.

## 19 de noviembre de 2026 — prueba integrada sintética confirmada en Xiaomi

Realizamos el recorrido con firmware 05 y app 0.4; confirmamos que todo funcionó y conservamos el video original de 16.767 s en evidencias/fase3/prueba_integrada_sintetica/prueba_xiaomi_20261119.mp4. En el fotograma de 6 s se observa Prealerta por datos sintéticos, cuenta de 15 segundos, conexión con avisos activados y detector físico desactivado. En el de 14 s se observa Cancelación confirmada por la placa. Guardamos ambos fotogramas como capturas para la futura entrega. El funcionamiento del audio queda respaldado por la confirmación de quien realizó la prueba; la revisión de estos fotogramas solo acredita los estados visibles.

Registramos como satisfactorio el recorrido con entradas sintéticas: algoritmo en ESP32, comunicación BLE, prealerta en Android y cancelación confirmada. Esta evidencia no acredita detección positiva mediante movimientos del sensor ni accidentes reales. En este video no damos por probado el vencimiento del plazo de esta nueva ruta. La prueba física positiva del sensor, el botón y las llamadas siguen pendientes; no modificamos todavía el informe final compartido de fase 3.

## 19 de noviembre de 2026 — preparación del ensayo físico suave

Tras aprobar un ensayo con menor exigencia de movimiento, incorporamos el perfil separado de 1.20 g y 30 grados/s, manteniendo 1.5 s de reposo final y los controles de calidad de datos. Conservamos el perfil original de 3 g y 120 grados/s. La app 0.5 activa explícitamente ARM_SOFT y presenta el origen E; los ensayos sintéticos conservan T. No damos por comprobado el disparo físico: primero revisaremos un intento suave y sus evidencias, sin golpes ni caídas. El procedimiento y los límites están en docs/11_ensayo_fisico_suave.md.

Compilamos firmware 06 y app 0.5, ejecutamos la regresión C y los casos Java incluyendo origen E. La revisión Android terminó con 0 errores y 48 advertencias, sin dar por verificada visualmente la nueva pantalla en el teléfono. Cargamos firmware 06 por USB y recibimos 298 filas físicas CSV en aproximadamente tres segundos, sin activar detección desde la computadora. Conservamos registros y huella SHA-256 en evidencias/fase3/ensayo_fisico_suave/. El instalador es entregables/SIDAM-fase3-ensayo-fisico-0.5.apk. La respuesta al movimiento real y el recorrido E por radio quedan pendientes de evidencia del equipo.

## 19 de noviembre de 2026 — evidencia del ensayo positivo con sensor real y perfil suave

Realizamos el ensayo con movimiento manual del montaje y conservamos el video recibido, de 85.784 s, en evidencias/fase3/ensayo_fisico_suave/prueba_xiaomi_20261119.mp4. Revisamos fotogramas que muestran candidato de aceleración, comprobación de inmovilidad y Prealerta de ensayo físico suave. El fotograma de 63 s muestra la prealerta; el de 65 s muestra Cancelación confirmada por la placa; el de 67 s muestra regreso a Vigilancia. El perfil sigue activo tras cancelar. Al final del video, después de nuevos movimientos, se observa una segunda prealerta (fotograma de 84 s); no se ve su resolución antes de terminar la grabación.

Registramos evidencia visual satisfactoria del recorrido con el sensor real y umbrales reducidos: detección experimental, recepción en Android, cancelación confirmada y regreso a vigilancia. No usamos este video para atribuir valores medidos de aceleración o giro: no recibimos un CSV sincronizado ni registro serial del ensayo. Los valores 1.20 g y 30 grados/s describen la configuración, no mediciones extraídas del video. Tampoco acreditamos por los fotogramas el audio ni el vencimiento del plazo de esta ruta. Los intentos previos sin prealerta muestran que no todo movimiento completa la secuencia; no calculamos sensibilidad ni tasas de falsos positivos con esta evidencia.

Esta comprobación corresponde al perfil E de ensayo físico suave. No valida el perfil original de 3 g y 120 grados/s ni accidentes reales. Cancelar una prealerta no desactiva el detector: al terminar debemos cancelar o finalizar el evento pendiente y pulsar Desactivar detección. El informe compartido y la práctica independiente se conservan sin cambios hasta completar la fase.

## 19 de noviembre de 2026 — revisión de alcance antes del informe de fase 3

Contrastamos el cronograma del anteproyecto con los resultados. La fase 3 original promete lógica de impacto, rotación e inmovilidad, ventana de cancelación con zumbador y un indicador BLE recibido por una app genérica. Contamos con lógica y pruebas automatizadas, lectura/notificaciones y escritura en nRF Connect, y prealerta/cancelación/vencimiento en app propia. El ensayo físico suave documenta activación desde sensor y cancelación, usando parámetros reducidos. La confirmación final del equipo cierra el procedimiento indicado de cancelación del evento pendiente y desactivación; esa confirmación es textual, sin una nueva captura del estado final.

Debemos explicar como adaptación el sonido en Android en lugar del zumbador y la cancelación en pantalla; no hemos conectado pulsador ni zumbador. La app propia amplía el alcance originalmente previsto para escáner genérico. Las capturas del escáner acreditan diagnóstico y notificaciones TEST_EVENT, mientras que la detección desde sensor está documentada en nuestra app: no afirmaremos que el video físico demuestra una alerta del sensor recibida en nRF Connect.

Para el informe faltan consolidación y redacción conforme a la rúbrica: problema y solución, método incremental, explicación técnica de adquisición/detector/perfiles/estados/BLE/app, plan y resultados de pruebas con procedencia, capturas y referencias, conclusiones y límites. Debemos separar evidencia sintética, perfil físico reducido y perfil original. No hay validación física del perfil original, amplitudes medidas del ensayo filmado ni medición sincronizada de latencia. Si se exige literalmente la demostración en un escáner genérico, queda por registrar el estado de una prealerta/alerta en nRF Connect; la integración por radio en app propia ya tiene evidencia.

No declaramos fase 3 equivalente al entregable literal original sin señalar esas adaptaciones. Antes del cierre del proyecto quedan integración física y alimentación, caracterización con más ensayos y tratamiento de desconexión/segundo plano. El alcance original no exige implementar llamadas en esta entrega; el contacto de emergencia pertenece a la ampliación móvil que planteamos. La reconexión observada es manual y no demuestra recuperación automática. La salida a intercomunicador tampoco tiene evidencia propia. No iniciamos estas ampliaciones al revisar el alcance.

## 19 de noviembre de 2026 — prealerta y vencimiento en nRF Connect e informe

Conservamos el video recibido de nRF Connect de 76.796 s en evidencias/fase3/nrf_prealerta/prueba_nrf_20261119.mp4. Los primeros intentos muestran notificaciones deshabilitadas; después las habilitamos y enviamos SIM. El fotograma de 60 s muestra S:4:PRE:13 y el de 74 s muestra S:4:ALERT:0, con R:OFF y suscripción de estado activa. La prueba verifica estados de un evento simulado en un cliente genérico; no corresponde a movimiento físico ni a una medición de latencia.

Integramos la fase 3 antes de las referencias del documento compartido, conservando anteproyecto y fase 2. Actualizamos portada y agregamos una aclaración de estado actual, dejando las fechas históricas de fase 2. El avance contiene solución, elaboración técnica, fragmentos de código, revisión y plan de pruebas, experimentación visual, resultados medidos, conclusiones, comparación con la versión anterior y referencias adicionales. Distinguimos orígenes S, T, E y D y mantenemos explícitas las limitaciones. La práctica independiente Bluetooth se conserva sin cambios.

Verificamos el contenido y la colocación de la nueva sección mediante lectura del documento y revisión de su exportación PDF. El documento compartido tiene 44 páginas; la fase 3 comienza en la 31 y las referencias en la 43. Los ocho apartados de la rúbrica tienen ubicación documentada en informe/fase3/revision_rubrica.json. Conservamos copia Word exportada y revisada visualmente, con paginación propia del formato. Ampliamos la imagen nRF y usamos tipografía monoespaciada en los fragmentos de código. Publicamos la rama fase-3 del repositorio público con código, evidencia completa, informe y APK 0.5 de pruebas. La etiqueta fase-2 y la práctica independiente no se modificaron. Esta revisión acredita cobertura documental; no garantiza una calificación ni convierte el prototipo en un sistema validado de seguridad.
