#include "sidam_ble.h"
#include <stdint.h>
#include <stdio.h>
#include <math.h>
#include <stdbool.h>
#include "driver/i2c_master.h"
#include "driver/gpio.h"
#include "rom/ets_sys.h"
#include "esp_log.h"
#include "esp_timer.h"
#include "freertos/FreeRTOS.h"
#include "freertos/task.h"
#include "nvs.h"
#include "esp_cpu.h"
#include "sidam_imu_unpack.h"

// GPIO propuestos: comprobar las etiquetas de la placa antes de conectar.
#define SDA_GPIO 4
#define SCL_GPIO 5
#define PERIOD_MS 10
#define ALPHA 0.2f
#ifndef SIDAM_CSV_SERIE
#define SIDAM_CSV_SERIE 0
#endif
static const char *TAG = "SIDAM";
static i2c_master_dev_handle_t imu;

// Sesgo del giroscopio guardado en NVS: el detector arranca sin pedir reposo al activarse.
static float stored_bias[3]={SIDAM_DEFAULT_BIAS_X,SIDAM_DEFAULT_BIAS_Y,SIDAM_DEFAULT_BIAS_Z};
static void load_bias(void)
{
    nvs_handle_t h;size_t len=sizeof(stored_bias);float b[3];
    if(nvs_open("sidam",NVS_READONLY,&h)!=ESP_OK){ESP_LOGI(TAG,"Sesgo: sin registro, se usa el medido (%.2f %.2f %.2f)",(double)stored_bias[0],(double)stored_bias[1],(double)stored_bias[2]);return;}
    if(nvs_get_blob(h,"gyro_bias",b,&len)==ESP_OK && len==sizeof(b)){
        for(int i=0;i<3;i++)stored_bias[i]=b[i];
        ESP_LOGI(TAG,"Sesgo guardado: %.2f %.2f %.2f grados/s",(double)b[0],(double)b[1],(double)b[2]);
    }
    nvs_close(h);
}
static void save_bias(const float *b)
{
    static uint64_t last_save;uint64_t now=(uint64_t)(esp_timer_get_time()/1000);
    float change=0;for(int i=0;i<3;i++){float d=b[i]-stored_bias[i];change+=d*d;}
    for(int i=0;i<3;i++)stored_bias[i]=b[i];
    if(change<.25f || (last_save && now-last_save<60000))return; // <0.5 grados/s o menos de 1 min: no desgastar la flash
    nvs_handle_t h;
    if(nvs_open("sidam",NVS_READWRITE,&h)==ESP_OK){
        if(nvs_set_blob(h,"gyro_bias",b,3*sizeof(float))==ESP_OK && nvs_commit(h)==ESP_OK){
            last_save=now;ESP_LOGI(TAG,"Sesgo refinado y guardado: %.2f %.2f %.2f grados/s",(double)b[0],(double)b[1],(double)b[2]);
        }
        nvs_close(h);
    }
}
static void detector_step(const float *sample,uint64_t ms)
{
    static sidam_detector_t detector;
    static uint32_t previous_generation=UINT32_MAX;
    static uint64_t last_valid;
    static detector_stage_t sent_stage=DET_OFF;
    static bool pending_trigger,queue_warned;
    bool enabled,soft;uint32_t generation;
    sidam_ble_detector_config(&enabled,&generation,&soft);
    if(generation!=previous_generation) {
        sidam_detector_start_with_bias(&detector,soft,stored_bias);pending_trigger=false;queue_warned=false;
        previous_generation=generation;last_valid=ms;sent_stage=DET_OFF;
    }
    if(!enabled)return;
    if(sample) {
        bool calibrated=detector.calibrated;
        pending_trigger|=sidam_detector_feed(&detector,sample,ms);
        last_valid=ms;
        if(detector.bias_updated){detector.bias_updated=false;save_bias(detector.bias);}
        if(!calibrated && detector.calibrated)
            ESP_LOGI(TAG,"Sesgo giro estimado: %.4f %.4f %.4f grados/s",
                     (double)detector.bias[0],(double)detector.bias[1],(double)detector.bias[2]);
    }else if(ms-last_valid>100 && detector.stage!=DET_GAP) {
        sidam_detector_gap(&detector);pending_trigger=false;
    }
    bool features=detector.features.valid;
    if(pending_trigger || features || detector.stage!=sent_stage) {
        if(sidam_ble_detector_report(generation,detector.stage,pending_trigger,features?&detector.features:NULL)) {
            detector.features.valid=false;
            ESP_LOGI(TAG,"Detector %s%s",sidam_detector_name(detector.stage),
                     pending_trigger?"; patron experimental completo":"");
            sent_stage=detector.stage;pending_trigger=false;queue_warned=false;
        }else if(!queue_warned) {
            ESP_LOGW(TAG,"Cola detector ocupada; se reintentara publicar");queue_warned=true;
        }
    }
}
static esp_err_t read_regs(uint8_t reg, uint8_t *out, size_t len)
{
    return i2c_master_transmit_receive(imu, &reg, 1, out, len, 100);
}
static esp_err_t write_reg(uint8_t reg, uint8_t value)
{
    const uint8_t bytes[] = {reg, value};
    return i2c_master_transmit(imu, bytes, sizeof(bytes), 100);
}
// Autoprueba de la rutina en ensamblador contra la referencia en C y medicion de ciclos.
// Si no coincide, se usa la version en C (el sistema sigue funcionando y queda registrado).
static uint32_t (*imu_unpack)(const uint8_t *, int16_t *) = sidam_imu_unpack;
static void check_asm_unpack(void)
{
    static const uint8_t vectors[][14] = {
        {0x08,0x00, 0x00,0x00, 0x00,0x00, 0x12,0x34, 0x00,0x10, 0xFF,0xF0, 0x00,0x00}, // +1 g en X a +/-16 g
        {0x7F,0xFF, 0x80,0x00, 0xFF,0xFF, 0xAB,0xCD, 0x7F,0xFF, 0x80,0x00, 0x00,0x01}, // extremos
        {0xF8,0x00, 0x01,0x23, 0xFE,0xDC, 0x00,0x00, 0x80,0x01, 0x7F,0xFE, 0xC0,0x00}, // signos mixtos
        {0}, // rafaga en ceros (lectura fallida)
    };
    bool ok = true;
    for (size_t v = 0; v < sizeof(vectors) / sizeof(vectors[0]); ++v) {
        int16_t a[6], c[6];
        uint32_t sa = sidam_imu_unpack(vectors[v], a), sc = sidam_imu_unpack_ref(vectors[v], c);
        for (int i = 0; i < 6; ++i) ok &= a[i] == c[i];
        ok &= sa == sc;
    }
    // Ciclos de CPU por llamada (promedio de 1000), ensamblador vs C compilado con el mismo -O.
    int16_t out[6]; volatile uint32_t sink = 0;
    uint32_t t0 = esp_cpu_get_cycle_count();
    for (int i = 0; i < 1000; ++i) sink += sidam_imu_unpack(vectors[i & 3], out);
    uint32_t t1 = esp_cpu_get_cycle_count();
    for (int i = 0; i < 1000; ++i) sink += sidam_imu_unpack_ref(vectors[i & 3], out);
    uint32_t t2 = esp_cpu_get_cycle_count();
    (void)sink;
    ESP_LOGI(TAG, "Ensamblador RISC-V sidam_imu_unpack: autoprueba %s; %lu ciclos/llamada (C: %lu)",
             ok ? "correcta" : "FALLIDA, se usa la version en C",
             (unsigned long)((t1 - t0) / 1000), (unsigned long)((t2 - t1) / 1000));
    if (!ok) imu_unpack = sidam_imu_unpack_ref;
}
static i2c_master_bus_handle_t bus;
// Libera el bus para reintentar desde cero (fallos I2C intermitentes observados el 1-dic en la placa armada).
static void release_imu(void)
{
    if (imu) { i2c_master_bus_rm_device(imu); imu = NULL; }
    if (bus) { i2c_del_master_bus(bus); bus = NULL; }
}
static esp_err_t write_verified(uint8_t reg, uint8_t value)
{
    esp_err_t err = ESP_FAIL;
    for (int attempt = 0; attempt < 3; ++attempt) {
        uint8_t actual = 0;
        if ((err = write_reg(reg, value)) == ESP_OK && (err = read_regs(reg, &actual, 1)) == ESP_OK) {
            if (actual == value) return ESP_OK;
            ESP_LOGW(TAG, "Registro 0x%02x escrito=0x%02x leido=0x%02x (intento %d)", reg, value, actual, attempt + 1);
            err = ESP_ERR_INVALID_RESPONSE;
        }
        vTaskDelay(pdMS_TO_TICKS(10));
    }
    return err;
}
// Recuperacion del bus I2C. Si la ESP32 se reinicia a mitad de una lectura (reset por USB,
// boton o vigilante) el sensor sigue alimentado y queda esperando bits: puede retener SDA en
// bajo o responder desfasado. Se generan pulsos de SCL hasta que suelte SDA y luego un STOP.
static void recover_i2c_bus(void)
{
    gpio_config_t io = {
        .pin_bit_mask = (1ULL << SDA_GPIO) | (1ULL << SCL_GPIO),
        .mode = GPIO_MODE_INPUT_OUTPUT_OD, .pull_up_en = GPIO_PULLUP_ENABLE,
    };
    gpio_config(&io);
    gpio_set_level(SDA_GPIO, 1); gpio_set_level(SCL_GPIO, 1); ets_delay_us(10);
    int pulses = 0;
    for (; pulses < 18; ++pulses) {       // 9 bits por byte; 18 cubre un byte y su ACK con margen
        gpio_set_level(SCL_GPIO, 0); ets_delay_us(10);
        gpio_set_level(SCL_GPIO, 1); ets_delay_us(10);
        if (pulses >= 9 && gpio_get_level(SDA_GPIO)) break;
    }
    // STOP: SDA sube mientras SCL esta en alto.
    gpio_set_level(SCL_GPIO, 0); ets_delay_us(10);
    gpio_set_level(SDA_GPIO, 0); ets_delay_us(10);
    gpio_set_level(SCL_GPIO, 1); ets_delay_us(10);
    gpio_set_level(SDA_GPIO, 1); ets_delay_us(10);
    gpio_reset_pin(SDA_GPIO); gpio_reset_pin(SCL_GPIO);
    ESP_LOGI(TAG, "Bus I2C recuperado (%d pulsos de SCL)", pulses + 1);
}
static uint8_t settings[][2] = { // 0x6B puede pasar a 0x00 si el reloj del giroscopio no arranca
    {0x6B, 0x01}, {0x6C, 0x00},
    {0x1A, 0x03}, // DLPF de giro; en MPU6050 también configura aceleración.
    {0x19, 9},    // 1 kHz / (1 + 9) = 100 Hz.
    {0x1B, 0x18}, // +/-2000 grados/s, 16.4 LSB/(grado/s) (FW 10: menos saturacion en caidas).
    {0x1C, 0x18}, // +/-16 g, 2048 LSB/g (FW 10: impactos reales superan 8 g).
};
static bool imu_is_6500;
// Diagnostico de arranque del sensor: 30 lecturas a 100 Hz. Datos "vivos" = la aceleracion
// cambia entre lecturas (siempre hay ruido) y el giroscopio no es exactamente cero.
typedef struct { bool alive_acc, alive_gyro; int32_t acc_span, gyro_abs_max; } imu_probe_t;
static imu_probe_t probe_imu(void)
{
    imu_probe_t r = {0};
    int16_t mn = INT16_MAX, mx = INT16_MIN, raw[6];
    uint8_t b[14];
    for (int i = 0; i < 30; ++i) {
        vTaskDelay(pdMS_TO_TICKS(10));
        if (read_regs(0x3B, b, sizeof(b)) != ESP_OK) continue;
        sidam_imu_unpack(b, raw);
        if (raw[2] < mn) mn = raw[2];
        if (raw[2] > mx) mx = raw[2];
        for (int k = 3; k < 6; ++k) { int32_t a = raw[k] < 0 ? -raw[k] : raw[k]; if (a > r.gyro_abs_max) r.gyro_abs_max = a; }
    }
    r.acc_span = (int32_t)mx - mn;
    r.alive_acc = r.acc_span > 0;
    r.alive_gyro = r.gyro_abs_max > 0;
    return r;
}
// El reloj recomendado (CLKSEL=1) sale del oscilador del giroscopio. Si el giroscopio no oscila,
// el chip deja de muestrear y repite la ultima lectura. Entonces se usa el oscilador interno.
static void check_imu_clock(void)
{
    imu_probe_t pll = probe_imu();
    ESP_LOGI(TAG, "Diagnostico sensor (reloj del giroscopio): aceleracion %s (variacion %ld), giroscopio %s (max %ld)",
             pll.alive_acc ? "viva" : "CONGELADA", (long)pll.acc_span, pll.alive_gyro ? "vivo" : "EN CERO", (long)pll.gyro_abs_max);
    if (pll.alive_acc && pll.alive_gyro) return;
    write_reg(0x6B, 0x00);
    vTaskDelay(pdMS_TO_TICKS(50));
    imu_probe_t osc = probe_imu();
    ESP_LOGW(TAG, "Diagnostico sensor (oscilador interno): aceleracion %s (variacion %ld), giroscopio %s (max %ld)",
             osc.alive_acc ? "viva" : "CONGELADA", (long)osc.acc_span, osc.alive_gyro ? "vivo" : "EN CERO", (long)osc.gyro_abs_max);
    if (osc.alive_acc && !osc.alive_gyro)
        ESP_LOGE(TAG, "GIROSCOPIO SIN RESPUESTA: el acelerometro funciona con el oscilador interno. Reemplazar el modulo del sensor.");
    if (osc.alive_acc && !pll.alive_acc) { settings[0][1] = 0x00; ESP_LOGW(TAG, "Se usa el oscilador interno (0x6B=0x00)"); }
    else write_reg(0x6B, settings[0][1]);
}
// Vigilante de configuracion: el sensor se alimenta del 3V3 de la ESP32 y una caida breve lo
// reinicia a sus valores de fabrica (+/-2 g, +/-250 grados/s) sin que la ESP32 se entere; las
// lecturas quedarian mal escaladas. Cada segundo se relee la configuracion y se reescribe si cambio.
static esp_err_t write_verified(uint8_t reg, uint8_t value);
static unsigned imu_resets;
static void imu_config_watchdog(void)
{
    uint8_t v;
    for (size_t i = 0; i < sizeof(settings) / sizeof(settings[0]); ++i) {
        if (read_regs(settings[i][0], &v, 1) != ESP_OK) return; // bus ocupado: se revisa en el siguiente ciclo
        if (v != settings[i][1]) {
            imu_resets++;
            ESP_LOGW(TAG, "Sensor reiniciado (registro 0x%02x=0x%02x, esperado 0x%02x); reconfigurando. Reinicios: %u",
                     settings[i][0], v, settings[i][1], imu_resets);
            for (size_t k = 0; k < sizeof(settings) / sizeof(settings[0]); ++k) write_verified(settings[k][0], settings[k][1]);
            if (imu_is_6500) write_verified(0x1D, 0x03);
            return;
        }
    }
}
static esp_err_t init_imu(void)
{
    ESP_LOGI(TAG, "Pines configurados: SDA=GPIO%d SCL=GPIO%d", SDA_GPIO, SCL_GPIO);
    vTaskDelay(pdMS_TO_TICKS(150)); // margen de encendido del sensor
    recover_i2c_bus();
    const i2c_master_bus_config_t config = {
        .i2c_port = -1, .sda_io_num = SDA_GPIO, .scl_io_num = SCL_GPIO,
        .clk_source = I2C_CLK_SRC_DEFAULT, .glitch_ignore_cnt = 7,
        .flags.enable_internal_pullup = true,
    };
    esp_err_t err = i2c_new_master_bus(&config, &bus);
    if (err != ESP_OK) return err;
    int address = 0;
    for (int a = 0x68; a <= 0x69; ++a) {
        err = i2c_master_probe(bus, a, 100);
        if (err == ESP_OK) { address = a; break; }
        if (err != ESP_ERR_NOT_FOUND) return err;
    }
    if (!address) {
        ESP_LOGE(TAG, "Ningun dispositivo responde en 0x68/0x69");
        return ESP_ERR_NOT_FOUND;
    }
    const i2c_device_config_t device = {
        .dev_addr_length = I2C_ADDR_BIT_LEN_7,
        .device_address = address, .scl_speed_hz = 100000,
    };
    err = i2c_master_bus_add_device(bus, &device, &imu);
    if (err != ESP_OK) return err;
    uint8_t who = 0;
    err = read_regs(0x75, &who, 1);
    if (err != ESP_OK) return err;
    ESP_LOGI(TAG, "I2C=0x%02x WHO_AM_I=0x%02x", address, who);
    if (who != 0x68 && who != 0x70) {
        ESP_LOGE(TAG, "Identidad inesperada: registro 0x75=0x%02x; esperado MPU6050=0x68 o MPU6500=0x70.", who);
        return ESP_ERR_INVALID_RESPONSE;
    }
    const bool is_mpu6500 = who == 0x70;
    imu_is_6500 = is_mpu6500;
    ESP_LOGI(TAG, "Modelo identificado por WHO_AM_I: %s", is_mpu6500 ? "MPU6500" : "MPU6050");
    // Reset, despertar con reloj PLL X, todos los ejes activos.
    if ((err = write_reg(0x6B, 0x80)) != ESP_OK) return err;
    vTaskDelay(pdMS_TO_TICKS(100));

    for (size_t i = 0; i < sizeof(settings)/sizeof(settings[0]); ++i) {
        if ((err = write_verified(settings[i][0], settings[i][1])) != ESP_OK) {
            ESP_LOGE(TAG, "Configuracion no coincide en registro 0x%02x tras 3 intentos", settings[i][0]);
            return err;
        }
    }
    if (is_mpu6500) {
        // MPU6500 tiene un DLPF independiente para aceleración.
        // ACCEL_FCHOICE_B=0, A_DLPF_CFG=3; no escribir este registro en MPU6050.
        if ((err = write_verified(0x1D, 0x03)) != ESP_OK) return err;
    }
    vTaskDelay(pdMS_TO_TICKS(100));
    return ESP_OK;
}
void app_main(void)
{
    // BLE primero: el casco sigue visible y emparejado aunque el sensor tarde en responder.
    ESP_ERROR_CHECK(sidam_ble_start()); // inicializa NVS
    load_bias();
    check_asm_unpack();
    esp_err_t err;
    for (int attempt = 1; (err = init_imu()) != ESP_OK; ++attempt) {
        ESP_LOGE(TAG, "Inicializacion del sensor fallo (%s), intento %d. Revisar soldaduras de SDA/SCL, VCC y GND; reintentando.",
                 esp_err_to_name(err), attempt);
        release_imu();
        vTaskDelay(pdMS_TO_TICKS(attempt < 5 ? 200 : 2000));
    }
    check_imu_clock();
    ESP_LOGI(TAG,"Adquisicion 100 Hz nominales; +/-16 g, +/-2000 grados/s; detector OFF hasta ARM");
    if (SIDAM_CSV_SERIE) puts("t_ms,ax_raw,ay_raw,az_raw,gx_raw,gy_raw,gz_raw,ax_g,ay_g,az_g,gx_dps,gy_dps,gz_dps,ax_f_g,ay_f_g,az_f_g,gx_f_dps,gy_f_dps,gz_f_dps");
    float filtered[6] = {0};
    bool first = true;
    TickType_t wake = xTaskGetTickCount();
    while (true) {
        bool delivered=false;
        static unsigned health_ok, health_bad, health_ticks; static double health_a, health_w;
        // INT_STATUS DATA_RDY evita publicar dos veces la misma muestra.
        uint8_t status;
        err = read_regs(0x3A, &status, 1);
        if (err == ESP_OK && (status & 1)) {
            uint8_t bytes[14];
            err = read_regs(0x3B, bytes, sizeof(bytes));
            int16_t raw[6];
            // Conversion en ensamblador: 6 ejes con signo y |a|^2 crudo en un recorrido.
            // Aceleracion 0 en los tres ejes es imposible (siempre hay gravedad): rafaga invalida.
            if (err == ESP_OK && imu_unpack(bytes, raw) == 0) err = ESP_ERR_INVALID_RESPONSE;
            if (err == ESP_OK) {
                float scaled[6];
                for (int i = 0; i < 6; ++i) {
                    scaled[i] = raw[i] / (i < 3 ? 2048.0f : 16.4f);
                    filtered[i] = first ? scaled[i] : ALPHA * scaled[i] + (1 - ALPHA) * filtered[i];
                }
                first = false;
                health_ok++;
                health_a += sqrt((double)scaled[0]*scaled[0] + (double)scaled[1]*scaled[1] + (double)scaled[2]*scaled[2]);
                health_w += sqrt((double)scaled[3]*scaled[3] + (double)scaled[4]*scaled[4] + (double)scaled[5]*scaled[5]);
                detector_step(scaled,(uint64_t)(esp_timer_get_time()/1000));
                delivered=true;
#if SIDAM_CSV_SERIE
                // Registro crudo por serie (fases 2-3). Desactivado en FW 10: 100 lineas/s ocupaban
                // el USB todo el tiempo; el resumen de salud Q: cada 5 s lo reemplaza.
                printf("%lld", (long long)(esp_timer_get_time()/1000));
                for (int i = 0; i < 6; ++i) printf(",%d", raw[i]);
                for (int i = 0; i < 6; ++i) printf(",%.5f", (double)scaled[i]);
                for (int i = 0; i < 6; ++i) printf(",%.5f", (double)filtered[i]);
                putchar('\n');
#endif
            }
        }
        if(!delivered)detector_step(NULL,(uint64_t)(esp_timer_get_time()/1000));
        static unsigned watchdog_ticks;
        if (++watchdog_ticks >= 100) { watchdog_ticks = 0; imu_config_watchdog(); }
        if (err != ESP_OK) health_bad++;
        if (++health_ticks >= 500) { // ~5 s: resumen de salud del sensor por serie y BLE
            unsigned total = health_ok + health_bad;
            char q[24];
            snprintf(q, sizeof(q), "Q:%u:%u:%u:%u", total ? health_bad * 100 / total : 100, imu_resets,
                     health_ok ? (unsigned)(health_a / health_ok * 1000) : 0, health_ok ? (unsigned)(health_w / health_ok) : 0);
            ESP_LOGI(TAG, "Salud sensor %s (perdidas %%, reinicios, |a| mg, |giro| grados/s)", q);
            sidam_ble_health(q);
            health_ok = health_bad = health_ticks = 0; health_a = health_w = 0;
        }
        if (err != ESP_OK) {
            ESP_LOGW(TAG, "Lectura omitida: %s", esp_err_to_name(err));
            first = true; // no arrastrar el filtro tras un intervalo sin datos
        }
        vTaskDelayUntil(&wake, pdMS_TO_TICKS(PERIOD_MS));
    }
}
