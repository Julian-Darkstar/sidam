#include "sidam_ble.h"
#include "sidam_prealert.h"
#include "sidam_replay.h"
#include "sidam_button.h"
#include "sidam_ota.h"
#include "driver/gpio.h"
#include "esp_timer.h"
#include "freertos/FreeRTOS.h"
#include "freertos/queue.h"
#include "freertos/task.h"
#include <string.h>
#include <stdlib.h>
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
#include "host/ble_store.h"
// Almacen de llaves de emparejamiento en NVS (CONFIG_BT_NIMBLE_NVS_PERSIST).
void ble_store_config_init(void);

// UUID canónico del servicio: 7a1d0001-8e10-4b7c-a321-19d8c0f2b601.
// NimBLE utiliza orden little-endian; característica de lectura: 7a1d0002-...
#define SIDAM_UUID(n) BLE_UUID128_INIT(0x01,0xb6,0xf2,0xc0,0xd8,0x19,0x21,0xa3,0x7c,0x4b,0x10,0x8e,n,0x00,0x1d,0x7a)
static const ble_uuid128_t service_uuid = SIDAM_UUID(1);
static const ble_uuid128_t status_uuid = SIDAM_UUID(2);
static const ble_uuid128_t command_uuid = SIDAM_UUID(3);
static const ble_uuid128_t detector_uuid = SIDAM_UUID(4);
static const ble_uuid128_t ota_control_uuid = SIDAM_UUID(5); // BEGIN:<bytes> / END / ABORT; estado O:...
static const ble_uuid128_t ota_data_uuid = SIDAM_UUID(6);    // bloques de la imagen (escritura con respuesta)
static const ble_uuid128_t version_uuid = SIDAM_UUID(7);     // V:<version del firmware>
static uint16_t detector_handle, ota_handle;
static char ota_status[24] = "O:IDLE";
static uint16_t active_connection = BLE_HS_CONN_HANDLE_NONE;
static bool detector_subscribed;
static detector_stage_t detector_stage=DET_OFF;
static sidam_replay_t replay;
static uint64_t replay_started;
static detector_stage_t replay_logged_stage=DET_OFF;
static portMUX_TYPE config_lock=portMUX_INITIALIZER_UNLOCKED;
static bool detector_enabled,detector_soft;
static uint32_t detector_generation;
typedef struct { uint32_t generation; detector_stage_t stage; bool trigger, has_features; sidam_detector_features_t features; } detector_message_t;
static QueueHandle_t detector_queue;
void sidam_ble_detector_config(bool *enabled,uint32_t *generation,bool *soft) {
 taskENTER_CRITICAL(&config_lock);
 *enabled=detector_enabled;*generation=detector_generation;if(soft)*soft=detector_soft;
 taskEXIT_CRITICAL(&config_lock);
}
bool sidam_ble_detector_report(uint32_t generation,detector_stage_t stage,bool trigger,const sidam_detector_features_t *features) {
 detector_message_t m={.generation=generation,.stage=stage,.trigger=trigger,.has_features=features!=NULL};
 if(features)m.features=*features;
 return detector_queue && xQueueSend(detector_queue,&m,0)==pdTRUE;
}
static void notify_detector(void) {
 if(!detector_subscribed || active_connection==BLE_HS_CONN_HANDLE_NONE)return;
 char value[20];snprintf(value,sizeof(value),"R:%s%s",detector_enabled && detector_soft?"E_":"",replay.active?"REPLAY":replay.failed?"REPLAY_FAIL":sidam_detector_name(detector_stage));
 struct os_mbuf *data=ble_hs_mbuf_from_flat(value,strlen(value));
 if(data) { int rc=ble_gatts_notify_custom(active_connection,detector_handle,data);
  if(rc)ESP_LOGW("SIDAM_BLE","Estado detector no enviado rc=%d",rc); }
}
// Resumen del patron evaluado (FW 10), <=20 bytes para el MTU por defecto:
// F:<puntaje>:<pico g x10>:<giro max grados/s>:<inclinacion grados>:<banderas hex>
// banderas: 1 disparo, 2 saturacion, 4 caida libre, 8 quietud, 16 giro, 32 descartado sin giro, 64 evaluado al cerrar la ventana de 6 s sin calma.
static void notify_features(const sidam_detector_features_t *f) {
 unsigned flags=(f->triggered?1:0)|(f->saturated?2:0)|(f->freefall?4:0)|(f->still?8:0)|(f->rotated?16:0)|(f->reason==1?32:0)|(f->reason==2?64:0);
 unsigned peak=(unsigned)(f->peak_g*10+.5f),dps=(unsigned)(f->peak_dps+.5f),tilt=(unsigned)(f->tilt_deg+.5f);
 if(peak>999)peak=999;
 if(dps>9999)dps=9999;
 if(tilt>180)tilt=180;
 char value[24];snprintf(value,sizeof(value),"F:%u:%u:%u:%u:%X",f->score>99?99:f->score,peak,dps,tilt,flags);
 ESP_LOGI("SIDAM_BLE","Patron evaluado %s (%s)",value,f->triggered?"dispara":"descartado");
 if(!detector_subscribed || active_connection==BLE_HS_CONN_HANDLE_NONE)return;
 struct os_mbuf *data=ble_hs_mbuf_from_flat(value,strlen(value));
 if(data) { int rc=ble_gatts_notify_custom(active_connection,detector_handle,data);
  if(rc)ESP_LOGW("SIDAM_BLE","Resumen de patron no enviado rc=%d",rc); }
}
// Salud del sensor (cada 5 s desde la tarea de adquisicion): Q:<% perdidas>:<reinicios>:<|a| mg>:<|giro| grados/s>
static portMUX_TYPE health_lock = portMUX_INITIALIZER_UNLOCKED;
static char health_text[21];
static bool health_pending;
void sidam_ble_health(const char *text) {
 taskENTER_CRITICAL(&health_lock);
 strncpy(health_text,text,sizeof(health_text)-1);health_text[sizeof(health_text)-1]=0;health_pending=true;
 taskEXIT_CRITICAL(&health_lock);
}
static void notify_health(void) {
 char value[21];bool pending;
 taskENTER_CRITICAL(&health_lock);
 pending=health_pending;health_pending=false;memcpy(value,health_text,sizeof(value));
 taskEXIT_CRITICAL(&health_lock);
 if(!pending || !detector_subscribed || active_connection==BLE_HS_CONN_HANDLE_NONE)return;
 struct os_mbuf *data=ble_hs_mbuf_from_flat(value,strlen(value));
 if(data)ble_gatts_notify_custom(active_connection,detector_handle,data);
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
// Pulsador fisico: se lee cada 10 ms en la tarea esp_timer y se aplica en la cola del host BLE,
// donde vive el estado de prealerta (mismo hilo que los comandos del telefono).
static sidam_button_t button;
static volatile bool button_event;
static portMUX_TYPE button_lock=portMUX_INITIALIZER_UNLOCKED;
static void poll_button(void *arg)
{
    bool was_started=button.started;
    if (sidam_button_step(&button, gpio_get_level(SIDAM_BUTTON_GPIO) == 0)) {
        taskENTER_CRITICAL(&button_lock); button_event=true; taskEXIT_CRITICAL(&button_lock);
    }
    if (!was_started && button.stuck_at_start)
        ESP_LOGW("SIDAM_BTN","GPIO%d en nivel bajo al iniciar: se ignora hasta soltar; revisar boton y soldadura",SIDAM_BUTTON_GPIO);
}
static esp_err_t button_start(void)
{
    const gpio_config_t config = {
        .pin_bit_mask = 1ULL << SIDAM_BUTTON_GPIO, .mode = GPIO_MODE_INPUT,
        .pull_up_en = GPIO_PULLUP_ENABLE, .pull_down_en = GPIO_PULLDOWN_DISABLE,
        .intr_type = GPIO_INTR_DISABLE,
    };
    esp_err_t err = gpio_config(&config);
    if (err != ESP_OK) return err;
    const esp_timer_create_args_t args = { .callback = poll_button, .name = "sidam_btn" };
    esp_timer_handle_t timer;
    err = esp_timer_create(&args, &timer);
    if (err == ESP_OK) err = esp_timer_start_periodic(timer, SIDAM_BUTTON_POLL_MS * 1000);
    if (err == ESP_OK) ESP_LOGI("SIDAM_BTN","Boton de cancelacion en GPIO%d (a GND, pull-up interno)",SIDAM_BUTTON_GPIO);
    return err;
}
static void handle_button(void)
{
    bool pressed;
    taskENTER_CRITICAL(&button_lock); pressed=button_event; button_event=false; taskEXIT_CRITICAL(&button_lock);
    if (!pressed) return;
    unsigned id=(unsigned)prealert.id;
    switch (sidam_button_apply(&prealert, now_ms())) {
    case SIDAM_BUTTON_CANCELLED: ESP_LOGW("SIDAM_BTN","Boton: prealerta %u cancelada",id); break;
    case SIDAM_BUTTON_RESET: ESP_LOGW("SIDAM_BTN","Boton: alerta %u finalizada, vuelta a vigilancia",id); break;
    case SIDAM_BUTTON_ALREADY_CANCELLED: ESP_LOGI("SIDAM_BTN","Boton: prealerta %u ya estaba cancelada",id); break;
    default: ESP_LOGI("SIDAM_BTN","Boton presionado sin prealerta ni alerta activa; sin accion"); break;
    }
}
static void update_state(struct ble_npl_event *event)
{
    notify_health();
    detector_message_t message;
    bool enabled;uint32_t generation;
    sidam_ble_detector_config(&enabled,&generation,NULL);
    while(xQueueReceive(detector_queue,&message,0)==pdTRUE) {
        if(!enabled || message.generation!=generation)continue;
        if(message.has_features)notify_features(&message.features);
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
    handle_button();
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
        detector_stage=enable?DET_READY:DET_OFF; // FW 10: sesgo conocido, sin calibracion al activar
        ESP_LOGI(TAG,"Detector solicitado %s; perfil=%s aceleracion=%.2f g giro=%.1f grados/s",enable?"READY":"OFF",soft?"ENSAYO_FISICO":"ORIGINAL",(double)(soft?SIDAM_SOFT_IMPACT_G:SIDAM_IMPACT_G),(double)(soft?SIDAM_SOFT_ROTATION_DPS:SIDAM_ROTATION_DPS));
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
// ---------- Actualizacion por Bluetooth (OTA) ----------
static void ota_notify(void) {
    if (active_connection == BLE_HS_CONN_HANDLE_NONE) return;
    struct os_mbuf *om = ble_hs_mbuf_from_flat(ota_status, strlen(ota_status));
    if (om) ble_gatts_notify_custom(active_connection, ota_handle, om);
}
static int ota_control(uint16_t connection, uint16_t attribute, struct ble_gatt_access_ctxt *ctxt, void *arg) {
    if (ctxt->op == BLE_GATT_ACCESS_OP_READ_CHR)
        return os_mbuf_append(ctxt->om, ota_status, strlen(ota_status)) == 0 ? 0 : BLE_ATT_ERR_INSUFFICIENT_RES;
    char cmd[24] = {0};
    uint16_t length = OS_MBUF_PKTLEN(ctxt->om);
    if (!length || length >= sizeof(cmd) || ble_hs_mbuf_to_flat(ctxt->om, cmd, length, NULL)) return BLE_ATT_ERR_INVALID_ATTR_VALUE_LEN;
    bool ok = true;
    if (!strncmp(cmd, "BEGIN:", 6)) {
        // No se actualiza con una prealerta en curso; el detector se apaga durante la escritura.
        sidam_prealert_update(&prealert, now_ms());
        if (prealert.phase != SIDAM_WATCH || replay.active) { snprintf(ota_status, sizeof(ota_status), "O:ERR:OCUPADO"); ok = false; }
        else {
            taskENTER_CRITICAL(&config_lock);
            detector_enabled = false; detector_generation++;
            taskEXIT_CRITICAL(&config_lock);
            detector_stage = DET_OFF; notify_detector();
            ok = sidam_ota_begin((uint32_t)strtoul(cmd + 6, NULL, 10), ota_status, sizeof(ota_status));
        }
    } else if (!strcmp(cmd, "END")) ok = sidam_ota_end(ota_status, sizeof(ota_status));
    else if (!strcmp(cmd, "ABORT")) { sidam_ota_abort(); snprintf(ota_status, sizeof(ota_status), "O:IDLE"); }
    else return BLE_ATT_ERR_VALUE_NOT_ALLOWED;
    ota_notify();
    return ok ? 0 : BLE_ATT_ERR_UNLIKELY;
}
static int ota_data(uint16_t connection, uint16_t attribute, struct ble_gatt_access_ctxt *ctxt, void *arg) {
    static uint8_t block[512];
    uint16_t length = OS_MBUF_PKTLEN(ctxt->om);
    if (!length || length > sizeof(block) || ble_hs_mbuf_to_flat(ctxt->om, block, length, NULL)) return BLE_ATT_ERR_INVALID_ATTR_VALUE_LEN;
    if (!sidam_ota_write(block, length, ota_status, sizeof(ota_status))) { ota_notify(); return BLE_ATT_ERR_UNLIKELY; }
    return 0; // el avance se confirma con la respuesta de cada escritura
}
static int read_version(uint16_t c, uint16_t a, struct ble_gatt_access_ctxt *ctxt, void *arg) {
    char v[40]; snprintf(v, sizeof(v), "V:%s", sidam_ota_version());
    return os_mbuf_append(ctxt->om, v, strlen(v)) == 0 ? 0 : BLE_ATT_ERR_INSUFFICIENT_RES;
}
static const struct ble_gatt_svc_def services[] = {
    {.type = BLE_GATT_SVC_TYPE_PRIMARY, .uuid = &service_uuid.u,
     .characteristics = (struct ble_gatt_chr_def[]) {
        {.uuid = &status_uuid.u, .access_cb = read_status,
         .flags = BLE_GATT_CHR_F_READ | BLE_GATT_CHR_F_READ_ENC | BLE_GATT_CHR_F_NOTIFY,
         .val_handle = &status_handle},
        {.uuid = &command_uuid.u, .access_cb = write_command,
         .flags = BLE_GATT_CHR_F_WRITE | BLE_GATT_CHR_F_WRITE_ENC},
        {.uuid=&detector_uuid.u,.access_cb=read_detector,
         .flags=BLE_GATT_CHR_F_READ | BLE_GATT_CHR_F_READ_ENC | BLE_GATT_CHR_F_NOTIFY,
         .val_handle=&detector_handle},
        {.uuid = &ota_control_uuid.u, .access_cb = ota_control,
         .flags = BLE_GATT_CHR_F_READ | BLE_GATT_CHR_F_READ_ENC | BLE_GATT_CHR_F_WRITE | BLE_GATT_CHR_F_WRITE_ENC | BLE_GATT_CHR_F_NOTIFY,
         .val_handle = &ota_handle},
        {.uuid = &ota_data_uuid.u, .access_cb = ota_data,
         .flags = BLE_GATT_CHR_F_WRITE | BLE_GATT_CHR_F_WRITE_ENC},
        {.uuid = &version_uuid.u, .access_cb = read_version,
         .flags = BLE_GATT_CHR_F_READ | BLE_GATT_CHR_F_READ_ENC}, {0}}}, {0}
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
        if (sidam_ota_active()) { sidam_ota_abort(); snprintf(ota_status, sizeof(ota_status), "O:IDLE"); }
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
    case BLE_GAP_EVENT_ENC_CHANGE:
        // status=0: enlace cifrado con un telefono emparejado (bonding).
        ESP_LOGI(TAG, "Cifrado del enlace status=%d", event->enc_change.status);
        break;
    case BLE_GAP_EVENT_REPEAT_PAIRING: {
        // El telefono olvido la placa y vuelve a emparejar: borrar la llave vieja y aceptar.
        struct ble_gap_conn_desc desc;
        if (ble_gap_conn_find(event->repeat_pairing.conn_handle, &desc) == 0)
            ble_store_util_delete_peer(&desc.peer_id_addr);
        ESP_LOGI(TAG, "Emparejamiento repetido: se reemplaza la llave anterior");
        return BLE_GAP_REPEAT_PAIRING_RETRY;
    }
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
    // Bluetooth funciona: si esta version llego por OTA, se confirma a los 10 s (si no, regreso automatico).
    static esp_timer_handle_t confirm;
    const esp_timer_create_args_t a = {.callback = (esp_timer_cb_t)sidam_ota_confirm, .name = "ota_ok"};
    if (!confirm && esp_timer_create(&a, &confirm) == ESP_OK) esp_timer_start_once(confirm, 10 * 1000 * 1000);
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
    // Emparejamiento desde Ajustes de Bluetooth: la placa no tiene pantalla ni teclado,
    // por lo que usa "Just Works" con Secure Connections y guarda la llave (bonding).
    ble_hs_cfg.sm_io_cap = BLE_HS_IO_NO_INPUT_OUTPUT;
    ble_hs_cfg.sm_bonding = 1;
    ble_hs_cfg.sm_mitm = 0;
    ble_hs_cfg.sm_sc = 1;
    ble_hs_cfg.sm_our_key_dist = BLE_SM_PAIR_KEY_DIST_ENC | BLE_SM_PAIR_KEY_DIST_ID;
    ble_hs_cfg.sm_their_key_dist = BLE_SM_PAIR_KEY_DIST_ENC | BLE_SM_PAIR_KEY_DIST_ID;
    ble_hs_cfg.store_status_cb = ble_store_util_status_rr;
    ble_store_config_init();
    ble_svc_gap_init();
    ble_svc_gatt_init();
    if (ble_svc_gap_device_name_set("SIDAM-F3") ||
        ble_gatts_count_cfg(services) || ble_gatts_add_svcs(services))
        return ESP_FAIL;
    nimble_port_freertos_init(host_task);
    // Un fallo del boton no debe impedir BLE ni la deteccion: se registra y se continua.
    err = button_start();
    if (err != ESP_OK) ESP_LOGE("SIDAM_BTN","Boton no disponible: %s", esp_err_to_name(err));
    return ESP_OK;
}
