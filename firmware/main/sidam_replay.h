#pragma once
#include "sidam_detector.h"
#define SIDAM_REPLAY_SAMPLES 401u
#define SIDAM_REPLAY_PERIOD_MS 10u

typedef struct {
 sidam_detector_t detector;
 unsigned index;
 bool active,completed,failed;
} sidam_replay_t;
void sidam_replay_sample(unsigned index,float out[6]);
void sidam_replay_start(sidam_replay_t *r);
void sidam_replay_stop(sidam_replay_t *r);
bool sidam_replay_advance(sidam_replay_t *r,unsigned target);
