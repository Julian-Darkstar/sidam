#pragma once
#include <stdbool.h>
#include <stdint.h>
#include "sidam_prealert.h"
// Pulsador de cancelacion: contacto NA entre GPIO10 y GND, pull-up interno (activo en bajo).
#define SIDAM_BUTTON_GPIO 10
#define SIDAM_BUTTON_POLL_MS 10u
#define SIDAM_BUTTON_STABLE_POLLS 3u   // 30 ms estables filtran rebotes.
typedef struct { uint8_t low_count, high_count; bool pressed, stuck_at_start, started; } sidam_button_t;
// Se llama cada SIDAM_BUTTON_POLL_MS con el nivel leido; devuelve true una vez por pulsacion.
bool sidam_button_step(sidam_button_t *b, bool low);
typedef enum { SIDAM_BUTTON_CANCELLED, SIDAM_BUTTON_ALREADY_CANCELLED, SIDAM_BUTTON_RESET, SIDAM_BUTTON_NO_PREALERT } sidam_button_result_t;
// Equivale al control de detener alerta de la app en cada fase, con las mismas reglas BLE:
// PRE -> CANCEL:id ("Estoy bien"); ALERT -> RESET:id ("Finalizar ensayo y volver a vigilancia").
sidam_button_result_t sidam_button_apply(sidam_prealert_t *s, uint64_t now);
