#pragma once
#include "esp_err.h"
#include "sidam_detector.h"
esp_err_t sidam_ble_start(void);

void sidam_ble_detector_config(bool *enabled,uint32_t *generation,bool *soft);
bool sidam_ble_detector_report(uint32_t generation,detector_stage_t stage,bool trigger,const sidam_detector_features_t *features);
/** Publica un resumen de salud del sensor (<=20 bytes) en la caracteristica del detector. */
void sidam_ble_health(const char *text);
