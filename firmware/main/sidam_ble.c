#include "sidam_ble.h"
#include "sidam_prealert.h"
#include "sidam_replay.h"
#include "esp_timer.h"
#include "freertos/FreeRTOS.h"
#include "freertos/queue.h"
#include "freertos/task.h"
#include <string.h>
#include <stdio.h>
#include "nimble/nimble_npl.h"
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
static const ble_uuid128_t command_uuid = SIDAM_UUID(3);
static const ble_uuid128_t detector_uuid = SIDAM_UUID(4);
static uint16_t detector_handle;
static uint16_t active_connection = BLE_HS_CONN_HANDLE_NONE;
static bool detector_subscribed;
static detector_stage_t detector_stage=DET_OFF;
static sidam_replay_t replay;
static uint64_t replay_started;
static detector_stage_t replay_logged_stage=DET_OFF;
static portMUX_TYPE config_lock=portMUX_INITIALIZER_UNLOCKED;
static bool detector_enabled,detector_soft;
static uint32_t detector_generation;
typedef struct { uint32_t generation; detector_stage_t stage; bool trigger; } detector_message_t;
static QueueHandle_t detector_queue;
void sidam_ble_detector_config(bool *enabled,uint32_t *generation,bool *soft) {
 taskENTER_CRITICAL(&config_lock);
 *enabled=detector_enabled;*generation=detector_generation;if(soft)*soft=detector_soft;
 taskEXIT_CRITICAL(&config_lock);
}
bool sidam_ble_detector_report(uint32_t generation,detector_stage_t stage,bool trigger) {
 detector_message_t m={generation,stage,trigger};
 return detector_queue && xQueueSend(detector_queue,&m,0)==pdTRUE;
}
static void notify_detector(void) {
 if(!detector_subscribed || active_connection==BLE_HS_CONN_HANDLE_NONE)return;
 char value[20];snprintf(value,sizeof(value),"R:%s%s",detector_enabled && detector_soft?"E_":"",replay.active?"REPLAY":replay.failed?"REPLAY_FAIL":sidam_detector_name(detector_stage));
 struct os_mbuf *data=ble_hs_mbuf_from_flat(value,strlen(value));
 if(data) { int rc=ble_gatts_notify_custom(active_connection,detector_handle,data);
  if(rc)ESP_LOGW("SIDAM_BLE","Estado detector no enviado rc=%d",rc); }
}
static uint8_t address_type;
static uint16_t status_handle;
static bool subscribed;
static bool test_pending;
static unsigned test_sequence;
static struct ble_npl_callout test_callout;
static const char *TAG = "SIDAM_BLE";
// Estado y temporizadores se usan únicamente en la cola del host BLE.
static sidam_prealert_t prealert;
static struct ble_npl_callout state_callout;
static char previous_snapshot[20];
static uint64_t now_ms(void) { return (uint64_t)(esp_timer_get_time()/1000); }
static void publish_state(void)
{
    char value[20];
    if (!sidam_prealert_format(&prealert, now_ms(), value, sizeof(value))) return;
    if (!strcmp(value, previous_snapshot)) return;
    strcpy(previous_snapshot, value);
    ESP_LOGI(TAG, "Estado de prealerta %s", value);
    if (!subscribed || active_connection == BLE_HS_CONN_HANDLE_NONE) return;
    struct os_mbuf *message = ble_hs_mbuf_from_flat(value, strlen(value));
    if (message) {
        int rc = ble_gatts_notify_custom(active_connection, status_handle, message);
        if (rc) ESP_LOGW(TAG, "Estado no enviado rc=%d; consultar mediante READ", rc);
    }
}
static void update_state(struct ble_npl_event *event)
{
    detector_message_t message;
    bool enabled;uint32_t generation;
    sidam_ble_detector_config(&enabled,&generation,NULL);
    while(xQueueReceive(detector_queue,&message,0)==pdTRUE) {
        if(!enabled || message.generation!=generation)continue;
        if(detector_stage!=message.stage){detector_stage=message.stage;notify_detector();}
        if(message.trigger) {
            if((detector_soft?sidam_prealert_trigger_soft(&prealert,now_ms()):sidam_prealert_trigger(&prealert,now_ms())))
                ESP_LOGW(TAG,"Patron experimental del sensor: inicia prealerta %s",detector_soft?"E (ensayo fisico)":"D (original)");
            else ESP_LOGI(TAG,"Patron ignorado: ya existe un ensayo activo");
        }
    }
    if(replay.active) {
        if(now_ms()-replay_started>10000) {
            sidam_replay_stop(&replay);replay.failed=true;
            ESP_LOGE(TAG,"SYNTH abortado por tiempo; no inicia prealerta");
            notify_detector();
        } else {
            unsigned target=(unsigned)((now_ms()-replay_started)/SIDAM_REPLAY_PERIOD_MS)+1;
            if(target>replay.index+20)target=replay.index+20;
            bool recognized=sidam_replay_advance(&replay,target);
            if(replay.detector.stage!=replay_logged_stage) {
                replay_logged_stage=replay.detector.stage;
                ESP_LOGI(TAG,"SYNTH muestras=%u fase=%s",replay.index,sidam_detector_name(replay_logged_stage));
            }
            if(recognized) {
                if(sidam_prealert_trigger_synthetic(&prealert,now_ms()))
                    ESP_LOGW(TAG,"SYNTH patron reconocido tras %u muestras; origen T",replay.index);
                else ESP_LOGW(TAG,"SYNTH no inicia prealerta: estado incompatible");
                notify_detector();
            } else if(replay.failed) {
                ESP_LOGE(TAG,"SYNTH sin patron; no inicia prealerta");notify_detector();
            }
        }
    }
    publish_state();
    int rc=ble_npl_callout_reset(&state_callout,ble_npl_time_ms_to_ticks32(100));
    if(rc)ESP_LOGE(TAG,"Seguimiento detenido rc=%d",rc);
}
static int gap_event(struct ble_gap_event *event, void *arg);

// Ejecutado en la cola del host BLE, un segundo después de escribir TEST.
// No se ejecuta desde la tarea de adquisición ni modifica los datos del sensor.
static void send_test_event(struct ble_npl_event *event)
{
    test_pending = false;
    if (!subscribed || active_connection == BLE_HS_CONN_HANDLE_NONE) return;
    char value[20]; // Cabe en los 20 bytes útiles del MTU BLE mínimo.
    unsigned sequence = (++test_sequence) % 1000000;
    snprintf(value, sizeof(value), "TEST_EVENT:%u", sequence);
    struct os_mbuf *message = ble_hs_mbuf_from_flat(value, strlen(value));
    if (!message) {
        ESP_LOGE(TAG, "Sin memoria para evento de prueba");
        return;
    }
    int rc = ble_gatts_notify_custom(active_connection, status_handle, message);
    // rc=0 indica entrega al stack, no confirma recepción en el teléfono.
    ESP_LOGI(TAG, "Evento de prueba %s; envio rc=%d", value, rc);
}
static int write_command(uint16_t connection, uint16_t attribute,
                         struct ble_gatt_access_ctxt *ctxt, void *arg)
{
    char command[20] = {0};
    uint16_t length = OS_MBUF_PKTLEN(ctxt->om);
    if (!length || length >= sizeof(command)) return BLE_ATT_ERR_INVALID_ATTR_VALUE_LEN;
    if (ble_hs_mbuf_to_flat(ctxt->om, command, length, NULL))
        return BLE_ATT_ERR_UNLIKELY;
    if (memchr(command, 0, length)) return BLE_ATT_ERR_VALUE_NOT_ALLOWED;
    if (!subscribed || connection != active_connection) return BLE_ATT_ERR_UNLIKELY;
    if(!strcmp(command,"REPLAY")) {
        bool enabled;uint32_t generation;
        sidam_ble_detector_config(&enabled,&generation,NULL);
        sidam_prealert_update(&prealert,now_ms());
        if(enabled || replay.active || test_pending || prealert.phase!=SIDAM_WATCH)
            return BLE_ATT_ERR_UNLIKELY;
        sidam_replay_start(&replay);replay_started=now_ms();replay_logged_stage=DET_OFF;
        ESP_LOGI(TAG,"SYNTH inicio: datos ficticios separados del sensor fisico");
        notify_detector();return 0;
    }
    if(replay.active && strcmp(command,"DISARM"))return BLE_ATT_ERR_UNLIKELY;
    if(!strcmp(command,"ARM") || !strcmp(command,"ARM_SOFT") || !strcmp(command,"DISARM")) {
        bool enable=strcmp(command,"DISARM")!=0;
        bool soft=!strcmp(command,"ARM_SOFT");
        sidam_prealert_update(&prealert,now_ms());
        if(enable && prealert.phase!=SIDAM_WATCH)return BLE_ATT_ERR_UNLIKELY;
        taskENTER_CRITICAL(&config_lock);
        detector_enabled=enable;detector_soft=soft;detector_generation++;
        taskEXIT_CRITICAL(&config_lock);
        if(!enable && replay.active) {
            sidam_replay_stop(&replay);ESP_LOGI(TAG,"SYNTH detenido por comando DISARM");
        }
        replay.failed=false;
        detector_stage=enable?DET_CAL:DET_OFF;
        ESP_LOGI(TAG,"Detector solicitado %s; perfil=%s aceleracion=%.2f g giro=%.1f grados/s",enable?"CAL":"OFF",soft?"ENSAYO_FISICO":"ORIGINAL",(double)(soft?SIDAM_SOFT_IMPACT_G:SIDAM_IMPACT_G),(double)(soft?SIDAM_SOFT_ROTATION_DPS:SIDAM_ROTATION_DPS));
        notify_detector();return 0;
    }
    if (test_pending && !strcmp(command, "SIM")) return BLE_ATT_ERR_UNLIKELY;
    if (strcmp(command, "TEST")) {
        sidam_prealert_update(&prealert, now_ms());
        sidam_prealert_t before = prealert;
        if (!sidam_prealert_command(&prealert, command, now_ms())) {
            publish_state();
            return BLE_ATT_ERR_VALUE_NOT_ALLOWED;
        }
        if ((prealert.phase == SIDAM_PRE || prealert.phase == SIDAM_CANCELLED) &&
            ble_npl_callout_reset(&state_callout, ble_npl_time_ms_to_ticks32(250))) {
            prealert = before;
            return BLE_ATT_ERR_INSUFFICIENT_RES;
        }
        publish_state();
        return 0;
    }
    if (test_pending || prealert.phase != SIDAM_WATCH) return BLE_ATT_ERR_UNLIKELY;
    test_pending = true;
    ble_npl_time_t delay;
    if (ble_npl_time_ms_to_ticks(1000, &delay) ||
        ble_npl_callout_reset(&test_callout, delay)) {
        test_pending = false;
        return BLE_ATT_ERR_INSUFFICIENT_RES;
    }
    ESP_LOGI(TAG, "TEST aceptado: notificacion prevista en 1 s");
    return 0;
}
static int read_status(uint16_t connection, uint16_t attribute,
                       struct ble_gatt_access_ctxt *ctxt, void *arg)
{
    // Origen S: inicio directo, D: sensor físico, T: detector con datos sintéticos.
    char status[20];
    if (!sidam_prealert_format(&prealert, now_ms(), status, sizeof(status)))
        return BLE_ATT_ERR_UNLIKELY;
    return os_mbuf_append(ctxt->om, status, strlen(status)) == 0
           ? 0 : BLE_ATT_ERR_INSUFFICIENT_RES;
}
static int read_detector(uint16_t c,uint16_t a,struct ble_gatt_access_ctxt *ctxt,void *arg) {
 char value[20];snprintf(value,sizeof(value),"R:%s%s",detector_enabled && detector_soft?"E_":"",replay.active?"REPLAY":replay.failed?"REPLAY_FAIL":sidam_detector_name(detector_stage));
 return os_mbuf_append(ctxt->om,value,strlen(value))==0?0:BLE_ATT_ERR_INSUFFICIENT_RES;
}
static const struct ble_gatt_svc_def services[] = {
    {.type = BLE_GATT_SVC_TYPE_PRIMARY, .uuid = &service_uuid.u,
     .characteristics = (struct ble_gatt_chr_def[]) {
        {.uuid = &status_uuid.u, .access_cb = read_status,
         .flags = BLE_GATT_CHR_F_READ | BLE_GATT_CHR_F_NOTIFY,
         .val_handle = &status_handle},
        {.uuid = &command_uuid.u, .access_cb = write_command,
         .flags = BLE_GATT_CHR_F_WRITE},
        {.uuid=&detector_uuid.u,.access_cb=read_detector,
         .flags=BLE_GATT_CHR_F_READ | BLE_GATT_CHR_F_NOTIFY,
         .val_handle=&detector_handle}, {0}}}, {0}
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
        else active_connection = event->connect.conn_handle;
        break;
    case BLE_GAP_EVENT_DISCONNECT:
        ESP_LOGI(TAG, "Desconexion reason=%d", event->disconnect.reason);
        active_connection = BLE_HS_CONN_HANDLE_NONE;
        if(replay.active){sidam_replay_stop(&replay);ESP_LOGI(TAG,"SYNTH detenido al desconectar");}
        subscribed = false;detector_subscribed=false;
        test_pending = false;
        ble_npl_callout_stop(&test_callout);
        advertise();
        break;
    case BLE_GAP_EVENT_SUBSCRIBE:
        if(event->subscribe.attr_handle==detector_handle)detector_subscribed=event->subscribe.cur_notify;
        if (event->subscribe.attr_handle == status_handle) {
            subscribed = event->subscribe.cur_notify;
            if (!subscribed) {
                if(replay.active){sidam_replay_stop(&replay);notify_detector();}
                ble_npl_callout_stop(&test_callout);
                test_pending = false;
            }
            ESP_LOGI(TAG, "Notificaciones habilitadas=%d", subscribed);
        }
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
    update_state(NULL);
}
static void host_task(void *arg)
{
    nimble_port_run();
    nimble_port_freertos_deinit();
}
esp_err_t sidam_ble_start(void)
{
    detector_queue=xQueueCreate(16,sizeof(detector_message_t));
    if(!detector_queue)return ESP_ERR_NO_MEM;
    esp_err_t err = nvs_flash_init();
    if (err != ESP_OK) return err; // No borrar NVS automaticamente.
    err = nimble_port_init();
    if (err != ESP_OK) return err;
    if (ble_npl_callout_init(&test_callout, nimble_port_get_dflt_eventq(),
                             send_test_event, NULL)) return ESP_FAIL;
    if (ble_npl_callout_init(&state_callout, nimble_port_get_dflt_eventq(),
                             update_state, NULL)) return ESP_FAIL;
    ble_hs_cfg.sync_cb = on_sync;
    ble_svc_gap_init();
    ble_svc_gatt_init();
    if (ble_svc_gap_device_name_set("SIDAM-F3") ||
        ble_gatts_count_cfg(services) || ble_gatts_add_svcs(services))
        return ESP_FAIL;
    nimble_port_freertos_init(host_task);
    return ESP_OK;
}
