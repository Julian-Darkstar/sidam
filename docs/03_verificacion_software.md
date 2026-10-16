# Verificación del software de fase 2

Registro histórico de verificación previa al montaje: 15 de octubre de 2026.

**Estado posterior:** cargamos y ejecutamos el firmware en la placa y realizamos capturas seriales reales ese mismo día. Las frases de pruebas pendientes que siguen describen la verificación inicial. Consultar el [índice de evidencias](04_indice_evidencias.md) y el estado consolidado de la bitácora.

## Firmware

Compilación completa correcta con ESP-IDF local 6.1 beta1, destino `esp32c3`, consola USB Serial/JTAG y FreeRTOS a 1000 Hz. Binario generado de 167536 bytes. Directorio temporal de compilación: `/tmp/sidam-build` (no forma parte de la entrega).

Comando usado, desde `sidam/firmware`, con el entorno ESP-IDF activado:

```bash
idf.py -B /tmp/sidam-build set-target esp32c3 build
```

ESP-IDF emitió avisos Kconfig de sus componentes BLE/FATFS; el proceso terminó con `Project build complete`. No se ha cargado ni ejecutado el firmware en la placa.

## Herramientas de captura y análisis

Se verificó que el parser acepta una fila de 19 campos y rechaza texto de arranque y valores NaN. Se procesó un CSV sintético de 100 filas, intervalo de 20 ms y aceleración Z de 1 g. El analizador reportó los valores esperados y manejó desviación estándar cero sin dividir entre cero.

El CSV sintético se creó solo en `/tmp`, separado de `evidencias/`. Estas verificaciones prueban el procesamiento de archivos, no el sensor, la conexión serial ni la respuesta física del filtro.

Se instalaron pyserial y matplotlib en `sidam/.venv`. La herramienta generó correctamente una imagen de seis paneles desde el CSV sintético y se inspeccionó su legibilidad. Se usó backend Agg sin ventana; su aviso de interfaz no interactiva es esperado. La adquisición serial en vivo sigue pendiente de conectar el hardware.
