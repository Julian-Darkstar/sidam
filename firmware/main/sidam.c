#include "sidam_ble.h"
#include <stdint.h>
#include <stdio.h>
#include <stdbool.h>
#include "driver/i2c_master.h"
#include "esp_log.h"
#include "esp_timer.h"
#include "freertos/FreeRTOS.h"
#include "freertos/task.h"

// GPIO propuestos: comprobar las etiquetas de la placa antes de conectar.
#define SDA_GPIO 4
#define SCL_GPIO 5
#define PERIOD_MS 10
#define ALPHA 0.2f
static const char *TAG = "SIDAM";
static i2c_master_dev_handle_t imu;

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
        sidam_detector_reset_profile(&detector,soft);pending_trigger=false;queue_warned=false;
        previous_generation=generation;last_valid=ms;sent_stage=DET_OFF;
    }
    if(!enabled)return;
    if(sample) {
        bool calibrated=detector.calibrated;
        pending_trigger|=sidam_detector_feed(&detector,sample,ms);
        last_valid=ms;
        if(!calibrated && detector.calibrated)
            ESP_LOGI(TAG,"Sesgo giro estimado: %.4f %.4f %.4f grados/s",
                     (double)detector.bias[0],(double)detector.bias[1],(double)detector.bias[2]);
    }else if(ms-last_valid>100 && detector.stage!=DET_GAP) {
        sidam_detector_gap(&detector);pending_trigger=false;
    }
    if(pending_trigger || detector.stage!=sent_stage) {
        if(sidam_ble_detector_report(generation,detector.stage,pending_trigger)) {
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
static int16_t signed_word(const uint8_t *p)
{
    uint16_t u = ((uint16_t)p[0] << 8) | p[1];
    return (int16_t)((u & 0x8000) ? (int32_t)u - 65536 : u);
}
static esp_err_t init_imu(void)
{
    ESP_LOGI(TAG, "Pines configurados: SDA=GPIO%d SCL=GPIO%d", SDA_GPIO, SCL_GPIO);
    vTaskDelay(pdMS_TO_TICKS(150)); // margen de encendido del sensor
    i2c_master_bus_handle_t bus;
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
    ESP_LOGI(TAG, "Modelo identificado por WHO_AM_I: %s", is_mpu6500 ? "MPU6500" : "MPU6050");
    // Reset, despertar con reloj PLL X, todos los ejes activos.
    if ((err = write_reg(0x6B, 0x80)) != ESP_OK) return err;
    vTaskDelay(pdMS_TO_TICKS(100));
    const uint8_t settings[][2] = {
        {0x6B, 0x01}, {0x6C, 0x00},
        {0x1A, 0x03}, // DLPF de giro; en MPU6050 también configura aceleración.
        {0x19, 9},    // 1 kHz / (1 + 9) = 100 Hz.
        {0x1B, 0x10}, // +/-1000 grados/s, 32.8 LSB/(grado/s).
        {0x1C, 0x10}, // +/-8 g, 4096 LSB/g.
    };
    for (size_t i = 0; i < sizeof(settings)/sizeof(settings[0]); ++i) {
        if ((err = write_reg(settings[i][0], settings[i][1])) != ESP_OK) return err;
        uint8_t actual;
        if ((err = read_regs(settings[i][0], &actual, 1)) != ESP_OK) return err;
        if (actual != settings[i][1]) {
            ESP_LOGE(TAG, "Configuracion no coincide: registro 0x%02x escrito=0x%02x leido=0x%02x",
                     settings[i][0], settings[i][1], actual);
            return ESP_ERR_INVALID_RESPONSE;
        }
    }
    if (is_mpu6500) {
        // MPU6500 tiene un DLPF independiente para aceleración.
        // ACCEL_FCHOICE_B=0, A_DLPF_CFG=3; no escribir este registro en MPU6050.
        if ((err = write_reg(0x1D, 0x03)) != ESP_OK) return err;
        uint8_t actual;
        if ((err = read_regs(0x1D, &actual, 1)) != ESP_OK) return err;
        if (actual != 0x03) {
            ESP_LOGE(TAG, "ACCEL_CONFIG2 (0x1D): escrito=0x03 leido=0x%02x", actual);
            return ESP_ERR_INVALID_RESPONSE;
        }
    }
    vTaskDelay(pdMS_TO_TICKS(100));
    return ESP_OK;
}
void app_main(void)
{
    esp_err_t err = init_imu();
    if (err != ESP_OK) {
        ESP_LOGE(TAG, "Inicializacion: %s. Revisar alimentacion, SDA/SCL y AD0; reiniciar.", esp_err_to_name(err));
        return;
    }
    ESP_ERROR_CHECK(sidam_ble_start());
    ESP_LOGI(TAG,"Adquisicion 100 Hz nominales; +/-8 g, +/-1000 grados/s; detector OFF hasta ARM");
    puts("t_ms,ax_raw,ay_raw,az_raw,gx_raw,gy_raw,gz_raw,ax_g,ay_g,az_g,gx_dps,gy_dps,gz_dps,ax_f_g,ay_f_g,az_f_g,gx_f_dps,gy_f_dps,gz_f_dps");
    float filtered[6] = {0};
    bool first = true;
    TickType_t wake = xTaskGetTickCount();
    while (true) {
        bool delivered=false;
        // INT_STATUS DATA_RDY evita publicar dos veces la misma muestra.
        uint8_t status;
        err = read_regs(0x3A, &status, 1);
        if (err == ESP_OK && (status & 1)) {
            uint8_t bytes[14];
            err = read_regs(0x3B, bytes, sizeof(bytes));
            if (err == ESP_OK) {
                int16_t raw[6];
                float scaled[6];
                for (int i = 0; i < 6; ++i) {
                    int offset = i < 3 ? i * 2 : (i + 1) * 2; // omitir temperatura
                    raw[i] = signed_word(bytes + offset);
                    scaled[i] = raw[i] / (i < 3 ? 4096.0f : 32.8f);
                    filtered[i] = first ? scaled[i] : ALPHA * scaled[i] + (1 - ALPHA) * filtered[i];
                }
                first = false;
                detector_step(scaled,(uint64_t)(esp_timer_get_time()/1000));
                delivered=true;
                printf("%lld", (long long)(esp_timer_get_time()/1000));
                for (int i = 0; i < 6; ++i) printf(",%d", raw[i]);
                for (int i = 0; i < 6; ++i) printf(",%.5f", (double)scaled[i]);
                for (int i = 0; i < 6; ++i) printf(",%.5f", (double)filtered[i]);
                putchar('\n');
            }
        }
        if(!delivered)detector_step(NULL,(uint64_t)(esp_timer_get_time()/1000));
        if (err != ESP_OK) {
            ESP_LOGW(TAG, "Lectura omitida: %s", esp_err_to_name(err));
            first = true; // no arrastrar el filtro tras un intervalo sin datos
        }
        vTaskDelayUntil(&wake, pdMS_TO_TICKS(PERIOD_MS));
    }
}
