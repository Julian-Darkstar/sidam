#pragma once
#include <stdbool.h>
#include <stdint.h>
#define SIDAM_IMPACT_G 3.0f
#define SIDAM_ROTATION_DPS 120.0f
#define SIDAM_SOFT_IMPACT_G 1.20f
#define SIDAM_SOFT_ROTATION_DPS 30.0f
#define SIDAM_CALIBRATION_SAMPLES 200u
#define SIDAM_CALIBRATION_MAX_DPS 25.0f
// Fase posterior al movimiento brusco: basta movimiento suave sostenido, no inmovilidad.
#define SIDAM_GENTLE_MS 1500u
#define SIDAM_GENTLE_MIN_G 0.60f
#define SIDAM_GENTLE_MAX_G 1.50f
#define SIDAM_GENTLE_DPS 60.0f
// En el perfil de ensayo lo suave debe quedar por debajo de sus umbrales de candidato.
#define SIDAM_SOFT_GENTLE_MIN_G 0.70f
#define SIDAM_SOFT_GENTLE_MAX_G 1.15f
#define SIDAM_SOFT_GENTLE_DPS 25.0f
// Saturacion con el sensor a +/-16 g y +/-2000 grados/s (fase 4, FW 10).
#define SIDAM_ACC_SAT_G 15.9f
#define SIDAM_GYRO_SAT_DPS 1990.0f
// Evaluacion por puntaje (FW 10). Senales tomadas de sistemas publicos:
// impacto fuerte y sostenido, giro, caida libre previa (patente Livall US10897947B2),
// cambio de orientacion y quietud posterior. Ver docs del detector.
#define SIDAM_STRONG_G 8.0f            // impacto fuerte (perfil original)
#define SIDAM_SOFT_STRONG_G 2.5f
#define SIDAM_HIGH_DPS 300.0f          // giro alto (perfil original)
#define SIDAM_SOFT_HIGH_DPS 90.0f
#define SIDAM_SUSTAINED_SAMPLES 3u     // >=30 ms sobre el umbral a 100 Hz
#define SIDAM_FREEFALL_G 0.5f
#define SIDAM_FREEFALL_MS 100u
#define SIDAM_FREEFALL_WINDOW_MS 1500u
#define SIDAM_TILT_DEG 45.0f           // cambio de orientacion claro
#define SIDAM_FREEFALL_IMPACT_G 6.0f   // caida libre como consecuencia solo si el golpe posterior es real (moto 2-dic: topes 3.4-4.0 g)
#define SIDAM_CONSEQ_TILT_DEG 40.0f    // inclinacion que cuenta como consecuencia (solo con giro alto); casco 1-dic: rodar 46 grados
#define SIDAM_TILT_SMALL_DEG 25.0f
#define SIDAM_STILL_G 0.10f            // quietud: |a-1 g| y giro bajos todo el tramo suave
#define SIDAM_STILL_DPS 15.0f
#define SIDAM_EVAL_WINDOW_MS 6000u     // se evalua a mas tardar 6 s despues del impacto (con o sin calma)
#define SIDAM_SCORE_TRIGGER 5u
// Sesgo conocido (FW 10): al activar no se pide dejar el casco quieto. Se usa el sesgo guardado
// en NVS o, si no hay, el medido tras resoldar el modulo (26-nov). Se refina solo en reposo casual.
#define SIDAM_DEFAULT_BIAS_X (-8.82f)
#define SIDAM_DEFAULT_BIAS_Y 0.05f
#define SIDAM_DEFAULT_BIAS_Z (-9.66f)
#define SIDAM_REFINE_MAX_STEP_DPS 25.0f  // igual que la calibracion; muestras mas alejadas del sesgo no cuentan como reposo
#define SIDAM_SOFT_SCORE_TRIGGER 4u

typedef enum { DET_OFF, DET_CAL, DET_READY, DET_IMPACT, DET_QUIET, DET_COOLDOWN, DET_GAP, DET_LIMIT } detector_stage_t;
/** Resumen del ultimo patron evaluado (disparara o no); se publica por BLE como F:... */
typedef struct {
 unsigned score;
 float peak_g, peak_dps, tilt_deg;
 unsigned sustained_samples;
 bool saturated, freefall, still, rotated, triggered, valid;
 unsigned reason; // 0 evaluado tras calma; 1 descartado sin giro ni impacto fuerte; 2 evaluado al cerrar la ventana sin calma
 bool calm;       // hubo 1.5 s de movimiento suave tras el impacto
} sidam_detector_features_t;
typedef struct {
 detector_stage_t stage;
 unsigned count;
 double sum[4], sumsq[4];
 float bias[3], previous_acc[3];
 uint64_t first_ms,last_ms,impact_ms,quiet_ms,cooldown_ms;
 bool soft_profile;
 bool have_sample,rotated,quiet_active,calibrated;
 // FW 10: senales adicionales
 float grav_ref[3], impact_ref[3], peak_g, peak_dps;
 bool grav_valid, impact_ref_valid, impact_saturated, freefall_before, freefall_active, post_still;
 uint64_t freefall_start_ms, freefall_end_ms, freefall_len_ms;
 unsigned over_count, post_n;
 double post_sum[3];
 float post_lp[3]; // promedio movil de la aceleracion despues del impacto
 sidam_detector_features_t features;
 bool bias_updated; // el sesgo se refino en un reposo casual; conviene guardarlo
} sidam_detector_t;
void sidam_detector_reset(sidam_detector_t *d);
void sidam_detector_reset_profile(sidam_detector_t *d,bool soft);
/** Arranca directamente en READY con un sesgo conocido (sin calibracion inicial). */
void sidam_detector_start_with_bias(sidam_detector_t *d,bool soft,const float bias[3]);
void sidam_detector_gap(sidam_detector_t *d);
bool sidam_detector_feed(sidam_detector_t *d,const float sample[6],uint64_t ms);
const char *sidam_detector_name(detector_stage_t stage);
/** Calcula el puntaje del patron con las senales acumuladas (expuesto para pruebas). */
unsigned sidam_detector_score(const sidam_detector_features_t *f,bool soft);
