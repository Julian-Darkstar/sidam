# Actualización del firmware por Bluetooth (OTA) — FW 11, 1-dic-2026

## Motivo
Ya montado en el casco, cargar el firmware por USB obliga a quitar la tapa. Con la OTA el casco se actualiza desde la app, sin cables.

## Diseño
- **Memoria (2 MB):** dos copias de la aplicación de 960 KB (`ota_0` y `ota_1`) más `otadata` (`firmware/partitions.csv`). La NVS se queda en 0x9000 con 24 KB, así que se conservan el emparejamiento y el sesgo del giroscopio. El firmware ocupa ≈555 KB.
- **Servicio BLE:** tres características nuevas en el servicio SIDAM. Todas exigen un enlace cifrado, es decir, solo responden a un teléfono emparejado.
  - `…0005` control: `BEGIN:<bytes>`, `END`, `ABORT`; estado `O:RX/OK/ERR:<motivo>`.
  - `…0006` datos: bloques de MTU−3 bytes (253 con MTU 256), escritura con respuesta.
  - `…0007` versión: `V:<PROJECT_VER>`.
- **Validaciones del casco** (`firmware/main/sidam_ota.c`):
  - encabezado de imagen ESP32-C3 y proyecto `sidam`, revisado antes de escribir;
  - tamaño máximo;
  - imagen completa verificada con SHA-256 (`esp_ota_end`) antes de cambiar el arranque;
  - no se actualiza con una prealerta en curso, y el detector se apaga mientras se escribe;
  - si se pierde la conexión, la actualización se cancela.
- **Regreso automático:** `CONFIG_BOOTLOADER_APP_ROLLBACK_ENABLE`. La versión nueva arranca "a prueba" y se confirma 10 s después de que Bluetooth funciona. Si se reinicia antes, el cargador de arranque vuelve a la versión anterior.
- **App 0.9:** tarjeta "Firmware del casco" en Pruebas. Elige un `.bin` con el selector de archivos, revisa que sea de SIDAM, pide confirmación, envía la imagen con barra de avance y compara la versión al reconectar. Si Android guardó la tabla de servicios vieja, la vuelve a consultar.

## Prueba (1-dic, 22:03)
| Paso | Resultado |
|---|---|
| Carga inicial por USB (cargador de arranque + tabla + FW 11) con respaldo previo de los 2 MB | Correcta; el emparejamiento se conservó |
| OTA `fase-4-ota-11` → `fase-4-ota-11-prueba` (568 672 bytes) | 79 s (≈7 KB/s), imagen verificada |
| Reinicio y reconexión automática | 7 s; la app leyó la versión nueva |

Respaldo de la memoria previa: `respaldos/flash-fw10-antes-ota-2026-12-01.bin` (fuera del repositorio).

### Registro serie de la placa durante la prueba
`docs/evidencias_fase4_2026-12-01/serie/ota_serie.txt`. Extracto:
```
SIDAM_OTA: Firmware fase-4-ota-11 en ota_0
SIDAM_OTA: Recibiendo 568672 bytes en ota_1 (corre ota_0)
SIDAM_OTA: Imagen valida: proyecto sidam, version fase-4-ota-11-prueba (actual fase-4-ota-11)
SIDAM_OTA: Imagen verificada; se reinicia en ota_1
boot: Loaded app from partition at offset 0x110000
app_init: App version:      fase-4-ota-11-prueba
SIDAM_OTA: Version fase-4-ota-11-prueba confirmada en ota_1: se cancela el regreso automatico
```
