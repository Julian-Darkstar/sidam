# Índice de evidencias — fase 2

## Relación con el informe

| Sección / prueba | Archivos completos | Interpretación |
|---|---|---|
| 2.1 Montaje / P01 | [ESP32](../informe/fotos_circuito/esp32_conexiones.png), [IMU](../informe/fotos_circuito/imu_conexiones.png), [bitácora](../evidencias/BITACORA.md) | Fotografías del montaje real; identidad reportada 0x70, dirección 0x68 |
| 2.2 Elaboración | [Firmware](../firmware/main/sidam.c), [visualización](../herramientas/visualizar.py), [análisis](../herramientas/analizar.py) | Adquisición, EMA y CSV; modo continuo hasta cierre manual |
| 2.3 Reposo / P02, P05 | [reposo_02.csv](../evidencias/reposo_02.csv), [figura](../informe/fase2_reposo.png) | Captura de reposo usada para las estadísticas |
| 2.4 Orientaciones / P03 | [orientaciones_01.csv](../evidencias/orientaciones_01.csv), [orientaciones_02.csv](../evidencias/orientaciones_02.csv), [orientacion_continua_01.csv](../evidencias/orientacion_continua_01.csv) | Fuentes de las seis orientaciones |
| 2.4 -X | [menos_x_confirmado.csv](../evidencias/menos_x_confirmado.csv), [figura](../informe/fase2_menos_x.png) | Extracto de la captura continua: 167.360–183.940 s relativos al comienzo, sin alterar valores ni timestamps |
| 2.4.1 Evidencia conjunta | [seis_orientaciones.png](../informe/rubrica/seis_orientaciones.png), [generación](../informe/rubrica/generar_figuras.py) | Figura derivada de los CSV; no es una captura nueva |
| 2.5 Movimiento | [reposo_01.csv](../evidencias/reposo_01.csv), [figura](../informe/fase2_movimiento.png) | El nombre original dice reposo, pero hubo movimiento; no se usa para estimar ruido en reposo |
| 2.6–2.8 Revisión | [Protocolo](02_validacion_fase2.md), [bitácora](../evidencias/BITACORA.md) | Evidencia P01/P02/P03/P05; P04/P06/P07 pendientes |
| Compras | [Recortes y costos](../informe/evidencia_compra/LEEME.md) | Costos de compra; los paquetes no son precios unitarios |

Los archivos `orientacion_menos_x.csv` y los intentos `_02`, `_03` y `_04` se conservan como registro del proceso. No acreditan por su nombre la postura -X; la bitácora explica sus resultados. La confirmación procede del tramo de `orientacion_continua_01.csv`.

## Reproducir la revisión sin hardware

Desde la raíz del repositorio y con las dependencias instaladas:

```bash
python herramientas/analizar.py evidencias/reposo_02.csv
python herramientas/visualizar.py --archivo evidencias/orientacion_continua_01.csv
```

El analizador excluye el primer segundo para las estadísticas de reposo. No usar esas estadísticas para capturas con movimiento. Las figuras originales de sesiones en vivo pueden conservar solo las últimas 500 muestras; abrir el CSV permite revisar todo el historial. Los errores I2C se consultan en consola: el CSV solo almacena muestras válidas.

El log de arranque transcrito en el informe procede de la consola compartida durante la prueba. No disponemos aquí de un archivo original completo de ese monitor; no lo presentamos como una captura de pantalla nueva.
