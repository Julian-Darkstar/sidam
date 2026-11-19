# Prueba integrada con datos sintéticos

Firmware fase-3-replay-05 y app 0.4. Incremento del 19 de noviembre de 2026. El objetivo es recorrer detector, BLE, aplicación, audio y cancelación sin golpear ni dejar caer el montaje. No es evidencia de detección física de un accidente.

## Diferencia respecto de las pruebas anteriores

- TEST solo pide una notificación de diagnóstico.
- SIM inicia la prealerta directamente y permite probar su temporizador.
- REPLAY entrega una secuencia ficticia al mismo código sidam_detector_feed compilado en la placa. Solo si el detector reconoce el patrón se inicia la prealerta. Es una instancia separada para no mezclar estimación de sesgo sintética y física.
- El origen S identifica inicio directo por botón, D identifica patrón del sensor y T identifica el detector alimentado con datos sintéticos. La app 0.4 presenta esos orígenes por separado. Ninguno representa una detección validada de accidente.

## Datos conocidos y tiempos

El patrón se conserva en firmware/tests/fixtures/secuencia_positiva_sintetica.csv y se genera con la misma función del firmware. Tiene 401 filas con periodo virtual de 10 ms. Primero proporciona reposo ficticio, luego una muestra de aceleración de 3.5 g y giro Y de 150 grados/s, y después reposo otra vez. El giro de reposo de 2 grados/s permite estimar un sesgo ficticio. No se utilizan esos valores para corregir el sensor real.

La función del detector reconoce la secuencia al procesar la muestra 353, índice 352, a los 3520 ms virtuales. El firmware distribuye su procesamiento en la cola Bluetooth, sin bloquear la adquisición física, y tarda aproximadamente cuatro segundos en condiciones normales. Los tiempos del patrón son virtuales, no una medida de latencia de radio. La cuenta de prealerta de 15 segundos sí utiliza el reloj real de la ESP32 y comienza después del reconocimiento.

Los datos ficticios no se insertan en el CSV serial de 19 campos del sensor. Ese flujo continúa conteniendo lecturas físicas. La consola identifica la prueba con SYNTH y los paquetes de prealerta usan T:n:PRE:t. El archivo de patrón tiene un encabezado propio con tiempo virtual y está separado de las evidencias de adquisición.

## Condiciones y manejo de interrupciones

REPLAY exige vigilancia, detector físico desactivado, cliente conectado con notificaciones y ausencia de otro ensayo pendiente. Mientras se procesa bloqueamos ARM, SIM y TEST. DISARM permite detener la secuencia antes de que se reconozca el patrón. Si se desconecta el cliente o desactiva la suscripción de estado durante la reproducción, abortamos sin iniciar la prealerta.

Una vez iniciada la prealerta T, se aplican las reglas anteriores: cancelar exige el identificador vigente, perder conexión no cancela la cuenta y al reconectar se consulta el estado de la placa. No hacemos llamadas.

La característica del detector informa R:REPLAY durante el procesamiento. Si la secuencia termina sin reconocimiento o supera el tiempo máximo real de diez segundos, informa R:REPLAY_FAIL y no fuerza una prealerta; el registro serial conserva el motivo. Se puede repetir o cerrar la prueba. El detector físico sigue desactivado. No se activa REPLAY al arrancar: requiere pulsar el control explícito.

## Procedimiento en el Xiaomi

1. Instalar app 0.4 sobre la anterior y conectar con el firmware 05. Desconectar cualquier sesión de nRF Connect.
2. Si hay una alerta anterior, finalizarla para volver a vigilancia. Verificar Detector desactivado; si está activo, pulsar Desactivar detección.
3. Pulsar Probar secuencia sintética en el detector. No mover el montaje. Esperar el texto Procesando secuencia sintética.
4. Al cabo de unos cuatro segundos debe aparecer Prealerta por datos sintéticos con la cuenta regresiva, y el audio habitual. Debe verse origen sintético, no Posible evento del sensor.
5. Antes de cero, pulsar Estoy bien y cancelar prealerta. Esperar Cancelación confirmada por la placa y el retorno a vigilancia.
6. Guardar video de toda la secuencia o capturas del procesamiento, prealerta sintética y cancelación. Si no se inicia, conservar el registro y no presentarlo como prueba aprobada.

Ensayo adicional opcional: repetir y dejar vencer los 15 s para comprobar Alerta de ensayo con datos sintéticos. Después finalizar manualmente. No necesitamos activar el detector físico ni modificar su umbral para este incremento.

## Validación y alcance

Las pruebas C verifican el reconocimiento por sidam_detector_feed, origen T, cancelación, ausencia de un segundo disparo y detención de la reproducción. La regresión mantiene los casos previos del detector y del temporizador. Las pruebas Java verifican mensajes T válidos e inválidos y que no se etiqueten como origen D.

La compilación no acredita recepción en el teléfono. La prueba integrada física desde la app y su audio se registrarán cuando se reciba evidencia real. Aunque la placa y el celular participen físicamente, las entradas al algoritmo siguen siendo sintéticas: no se acreditan umbrales ni sensibilidad a impactos del sensor. La prueba positiva física del sensor continúa pendiente.

La práctica independiente de Bluetooth y el anteproyecto compartido se conservan sin cambios. Este documento y la bitácora son el registro de trabajo previo al informe final de fase 3.

## Resultado comunicado y evidencia recibida

El 19 de noviembre completamos el ensayo en el Xiaomi y confirmamos su funcionamiento. Conservamos el video de 16.767 s en evidencias/fase3/prueba_integrada_sintetica/prueba_xiaomi_20261119.mp4. Los fotogramas de 6 y 14 s muestran, respectivamente, Prealerta por datos sintéticos con cuenta de 15 s y Cancelación confirmada por la placa. Las capturas están en la misma carpeta. La confirmación del equipo incluye el funcionamiento del audio; los fotogramas verifican únicamente la parte visual. Con esto cerramos el recorrido de prealerta y cancelación con datos sintéticos; permanece pendiente la detección positiva con el sensor físico.
