#pragma once
#include <stdbool.h>
#include <stddef.h>
#include <stdint.h>
/* Actualizacion del firmware por Bluetooth (OTA).
 * El telefono escribe BEGIN:<bytes>, luego la imagen en bloques y al final END.
 * La imagen se escribe en la copia que no esta corriendo; se valida (encabezado, proyecto "sidam",
 * suma SHA-256 de ESP-IDF) antes de cambiar el arranque. Si la version nueva no confirma que
 * arranco bien (BLE activo 10 s), el cargador de arranque regresa sola a la anterior. */
bool sidam_ota_begin(uint32_t size, char *msg, size_t len);
bool sidam_ota_write(const uint8_t *data, size_t n, char *msg, size_t len);
bool sidam_ota_end(char *msg, size_t len);
void sidam_ota_abort(void);
bool sidam_ota_active(void);
uint32_t sidam_ota_received(void);
/** Marca la version actual como buena si estaba a prueba tras una OTA. */
void sidam_ota_confirm(void);
/** Version del firmware que corre (PROJECT_VER). */
const char *sidam_ota_version(void);
