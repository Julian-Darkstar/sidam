#pragma once
#include <stdbool.h>
#include <stdint.h>
#define SIDAM_IMPACT_G 3.0f
#define SIDAM_ROTATION_DPS 120.0f
#define SIDAM_SOFT_IMPACT_G 1.20f
#define SIDAM_SOFT_ROTATION_DPS 30.0f
#define SIDAM_CALIBRATION_SAMPLES 200u

typedef enum { DET_OFF, DET_CAL, DET_READY, DET_IMPACT, DET_QUIET, DET_COOLDOWN, DET_GAP, DET_LIMIT } detector_stage_t;
typedef struct {
 detector_stage_t stage;
 unsigned count;
 double sum[4], sumsq[4];
 float bias[3], previous_acc[3];
 uint64_t first_ms,last_ms,impact_ms,quiet_ms,cooldown_ms;
 bool soft_profile;
 bool have_sample,rotated,quiet_active,calibrated;
} sidam_detector_t;
void sidam_detector_reset(sidam_detector_t *d);
void sidam_detector_reset_profile(sidam_detector_t *d,bool soft);
void sidam_detector_gap(sidam_detector_t *d);
bool sidam_detector_feed(sidam_detector_t *d,const float sample[6],uint64_t ms);
const char *sidam_detector_name(detector_stage_t stage);
