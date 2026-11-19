#pragma once
#include <stdbool.h>
#include <stdint.h>
#include <stddef.h>
#define SIDAM_CANCEL_WINDOW_MS 15000u

typedef enum { SIDAM_WATCH, SIDAM_PRE, SIDAM_CANCELLED, SIDAM_ALERT } sidam_phase_t;
typedef struct {
    sidam_phase_t phase;
    bool detector_source;
    bool synthetic_source;
    bool soft_source;
    uint32_t id;
    uint64_t deadline_ms;
} sidam_prealert_t;
void sidam_prealert_update(sidam_prealert_t *s, uint64_t now);
bool sidam_prealert_command(sidam_prealert_t *s, const char *command, uint64_t now);
bool sidam_prealert_format(sidam_prealert_t *s, uint64_t now, char *out, size_t capacity);

bool sidam_prealert_trigger(sidam_prealert_t *s,uint64_t now);

bool sidam_prealert_trigger_soft(sidam_prealert_t *s,uint64_t now);
bool sidam_prealert_trigger_synthetic(sidam_prealert_t *s,uint64_t now);
