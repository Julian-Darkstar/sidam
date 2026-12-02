# Patrón positivo sintético

secuencia_positiva_sintetica.csv se genera con sidam_replay_sample, la misma función que usa el firmware para REPLAY. Contiene 401 filas, tiempo virtual de 0 a 4000 ms y unidades físicas ficticias. No contiene mediciones del sensor.

Las primeras 200 filas son reposo con giro Y=2 grados/s para estimar sesgo sintético. En el índice 200 aparecen ax=3.5 g y gy=150 grados/s; las filas posteriores vuelven a reposo. El detector reconoce el patrón al procesar la fila 352 (índice 351, 3510 ms virtuales) desde el firmware 08; hasta el 07 era la fila 353 (3520 ms). La reproducción se detiene al reconocerlo, sin necesitar las filas restantes.

Generación: compilar firmware/tests/replay_test.c con sidam_replay.c, sidam_detector.c y sidam_prealert.c, y ejecutar el binario con la ruta del CSV como único argumento. Sin argumentos solo ejecuta las verificaciones.
