#include "sidam_ota.h"
#include "esp_ota_ops.h"
#include "esp_app_desc.h"
#include "esp_image_format.h"
#include "esp_log.h"
#include "esp_system.h"
#include "esp_timer.h"
#include <stdio.h>
#include <string.h>

static const char *TAG = "SIDAM_OTA";
static esp_ota_handle_t handle;
static const esp_partition_t *target;
static uint32_t expected, received;
static bool active, header_checked;
// Los primeros bytes se acumulan para revisar el descriptor de la aplicacion antes de escribir.
#define HEAD_LEN (sizeof(esp_image_header_t) + sizeof(esp_image_segment_header_t) + sizeof(esp_app_desc_t))
static uint8_t head[HEAD_LEN];

bool sidam_ota_active(void) { return active; }
uint32_t sidam_ota_received(void) { return received; }
const char *sidam_ota_version(void) { return esp_app_get_description()->version; }

void sidam_ota_abort(void) {
    if (active) { esp_ota_abort(handle); ESP_LOGW(TAG, "Actualizacion cancelada en %lu/%lu bytes", (unsigned long)received, (unsigned long)expected); }
    active = false;
}

bool sidam_ota_begin(uint32_t size, char *msg, size_t len) {
    sidam_ota_abort();
    target = esp_ota_get_next_update_partition(NULL);
    if (!target) { snprintf(msg, len, "O:ERR:SIN_COPIA"); return false; }
    if (size < HEAD_LEN || size > target->size) { snprintf(msg, len, "O:ERR:TAMANO"); return false; }
    // Escritura secuencial: borra cada sector al llegar, sin bloquear Bluetooth varios segundos.
    esp_err_t err = esp_ota_begin(target, OTA_WITH_SEQUENTIAL_WRITES, &handle);
    if (err != ESP_OK) { snprintf(msg, len, "O:ERR:BEGIN_%x", err); return false; }
    expected = size; received = 0; header_checked = false; active = true;
    ESP_LOGI(TAG, "Recibiendo %lu bytes en %s (corre %s)", (unsigned long)size, target->label, esp_ota_get_running_partition()->label);
    snprintf(msg, len, "O:RX:0");
    return true;
}

static bool check_header(char *msg, size_t len) {
    const esp_image_header_t *h = (const esp_image_header_t *)head;
    const esp_app_desc_t *d = (const esp_app_desc_t *)(head + sizeof(esp_image_header_t) + sizeof(esp_image_segment_header_t));
    if (h->magic != ESP_IMAGE_HEADER_MAGIC || h->chip_id != ESP_CHIP_ID_ESP32C3) { snprintf(msg, len, "O:ERR:NO_ES_C3"); return false; }
    if (d->magic_word != ESP_APP_DESC_MAGIC_WORD || strncmp(d->project_name, "sidam", sizeof(d->project_name))) { snprintf(msg, len, "O:ERR:NO_ES_SIDAM"); return false; }
    ESP_LOGI(TAG, "Imagen valida: proyecto %s, version %s (actual %s)", d->project_name, d->version, sidam_ota_version());
    return true;
}

bool sidam_ota_write(const uint8_t *data, size_t n, char *msg, size_t len) {
    if (!active) { snprintf(msg, len, "O:ERR:SIN_BEGIN"); return false; }
    if (received + n > expected) { sidam_ota_abort(); snprintf(msg, len, "O:ERR:EXCEDE"); return false; }
    size_t offset = 0;
    if (!header_checked) {
        size_t take = received + n < HEAD_LEN ? n : HEAD_LEN - received;
        memcpy(head + received, data, take);
        received += take; offset = take;
        if (received < HEAD_LEN) { snprintf(msg, len, "O:RX:%lu", (unsigned long)received); return true; }
        if (!check_header(msg, len)) { sidam_ota_abort(); return false; }
        header_checked = true;
        esp_err_t err = esp_ota_write(handle, head, HEAD_LEN);
        if (err != ESP_OK) { sidam_ota_abort(); snprintf(msg, len, "O:ERR:WRITE_%x", err); return false; }
    }
    if (offset < n) {
        esp_err_t err = esp_ota_write(handle, data + offset, n - offset);
        if (err != ESP_OK) { sidam_ota_abort(); snprintf(msg, len, "O:ERR:WRITE_%x", err); return false; }
        received += n - offset;
    }
    snprintf(msg, len, "O:RX:%lu", (unsigned long)received);
    return true;
}

static void restart_cb(void *arg) { esp_restart(); }

bool sidam_ota_end(char *msg, size_t len) {
    if (!active) { snprintf(msg, len, "O:ERR:SIN_BEGIN"); return false; }
    if (received != expected) { sidam_ota_abort(); snprintf(msg, len, "O:ERR:INCOMPLETO"); return false; }
    active = false;
    esp_err_t err = esp_ota_end(handle); // verifica la imagen completa (segmentos y SHA-256)
    if (err != ESP_OK) { snprintf(msg, len, "O:ERR:IMAGEN_%x", err); ESP_LOGE(TAG, "Imagen rechazada: %s", esp_err_to_name(err)); return false; }
    err = esp_ota_set_boot_partition(target);
    if (err != ESP_OK) { snprintf(msg, len, "O:ERR:BOOT_%x", err); return false; }
    ESP_LOGI(TAG, "Imagen verificada; se reinicia en %s", target->label);
    snprintf(msg, len, "O:OK");
    // Reinicio diferido: deja salir la confirmacion por Bluetooth.
    static esp_timer_handle_t t;
    const esp_timer_create_args_t a = {.callback = restart_cb, .name = "ota_restart"};
    if (!t && esp_timer_create(&a, &t) != ESP_OK) esp_restart();
    esp_timer_start_once(t, 1500 * 1000);
    return true;
}

void sidam_ota_confirm(void) {
    const esp_partition_t *running = esp_ota_get_running_partition();
    esp_ota_img_states_t state;
    if (esp_ota_get_state_partition(running, &state) == ESP_OK && state == ESP_OTA_IMG_PENDING_VERIFY) {
        esp_ota_mark_app_valid_cancel_rollback();
        ESP_LOGI(TAG, "Version %s confirmada en %s: se cancela el regreso automatico", sidam_ota_version(), running->label);
    } else {
        ESP_LOGI(TAG, "Firmware %s en %s", sidam_ota_version(), running->label);
    }
}
