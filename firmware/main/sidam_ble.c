#include "sidam_ble.h"
#include <string.h>
#include "esp_log.h"
#include "nvs_flash.h"
#include "nimble/nimble_port.h"
#include "nimble/nimble_port_freertos.h"
#include "host/ble_hs.h"
#include "host/util/util.h"
#include "services/gap/ble_svc_gap.h"
#include "services/gatt/ble_svc_gatt.h"

// UUID canónico del servicio: 7a1d0001-8e10-4b7c-a321-19d8c0f2b601.
// NimBLE utiliza orden little-endian; característica de lectura: 7a1d0002-...
#define SIDAM_UUID(n) BLE_UUID128_INIT(0x01,0xb6,0xf2,0xc0,0xd8,0x19,0x21,0xa3,0x7c,0x4b,0x10,0x8e,n,0x00,0x1d,0x7a)
static const ble_uuid128_t service_uuid = SIDAM_UUID(1);
static const ble_uuid128_t status_uuid = SIDAM_UUID(2);
static uint8_t address_type;
static const char *TAG = "SIDAM_BLE";
static int gap_event(struct ble_gap_event *event, void *arg);

static int read_status(uint16_t connection, uint16_t attribute,
                       struct ble_gatt_access_ctxt *ctxt, void *arg)
{
    // Diagnóstico de enlace, no estado de detección ni alarma real.
    const char *status = "LINK_READY";
    return os_mbuf_append(ctxt->om, status, strlen(status)) == 0
           ? 0 : BLE_ATT_ERR_INSUFFICIENT_RES;
}
static const struct ble_gatt_svc_def services[] = {
    {.type = BLE_GATT_SVC_TYPE_PRIMARY, .uuid = &service_uuid.u,
     .characteristics = (struct ble_gatt_chr_def[]) {
        {.uuid = &status_uuid.u, .access_cb = read_status,
         .flags = BLE_GATT_CHR_F_READ}, {0}}}, {0}
};
static void advertise(void)
{
    struct ble_hs_adv_fields fields = {0};
    fields.flags = BLE_HS_ADV_F_DISC_GEN | BLE_HS_ADV_F_BREDR_UNSUP;
    fields.uuids128 = &service_uuid;
    fields.num_uuids128 = 1;
    fields.uuids128_is_complete = 1;
    int rc = ble_gap_adv_set_fields(&fields);
    if (!rc) {
        struct ble_hs_adv_fields response = {0};
        response.name = (uint8_t *)"SIDAM-F3";
        response.name_len = strlen("SIDAM-F3");
        response.name_is_complete = 1;
        rc = ble_gap_adv_rsp_set_fields(&response);
    }
    struct ble_gap_adv_params params = {0};
    params.conn_mode = BLE_GAP_CONN_MODE_UND;
    params.disc_mode = BLE_GAP_DISC_MODE_GEN;
    if (!rc) rc = ble_gap_adv_start(address_type, NULL, BLE_HS_FOREVER,
                                  &params, gap_event, NULL);
    ESP_LOGI(TAG, "Anuncio SIDAM-F3 rc=%d", rc);
}
static int gap_event(struct ble_gap_event *event, void *arg)
{
    switch (event->type) {
    case BLE_GAP_EVENT_CONNECT:
        ESP_LOGI(TAG, "Conexion status=%d", event->connect.status);
        if (event->connect.status) advertise();
        break;
    case BLE_GAP_EVENT_DISCONNECT:
        ESP_LOGI(TAG, "Desconexion reason=%d", event->disconnect.reason);
        advertise();
        break;
    case BLE_GAP_EVENT_ADV_COMPLETE: advertise(); break;
    default: break;
    }
    return 0;
}
static void on_sync(void)
{
    int rc = ble_hs_util_ensure_addr(0);
    if (!rc) rc = ble_hs_id_infer_auto(0, &address_type);
    if (rc) { ESP_LOGE(TAG, "Direccion BLE rc=%d", rc); return; }
    advertise();
}
static void host_task(void *arg)
{
    nimble_port_run();
    nimble_port_freertos_deinit();
}
esp_err_t sidam_ble_start(void)
{
    esp_err_t err = nvs_flash_init();
    if (err != ESP_OK) return err; // No borrar NVS automaticamente.
    err = nimble_port_init();
    if (err != ESP_OK) return err;
    ble_hs_cfg.sync_cb = on_sync;
    ble_svc_gap_init();
    ble_svc_gatt_init();
    if (ble_svc_gap_device_name_set("SIDAM-F3") ||
        ble_gatts_count_cfg(services) || ble_gatts_add_svcs(services))
        return ESP_FAIL;
    nimble_port_freertos_init(host_task);
    return ESP_OK;
}
