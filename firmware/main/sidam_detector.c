#include "sidam_detector.h"
#include <string.h>
#include <math.h>
static float norm3(const float *v) { return sqrtf(v[0]*v[0]+v[1]*v[1]+v[2]*v[2]); }
const char *sidam_detector_name(detector_stage_t s) {
 static const char *names[]={"OFF","CAL","READY","IMPACT","QUIET","COOLDOWN","GAP","LIMIT"};
 return (unsigned)s<sizeof(names)/sizeof(names[0])?names[s]:"GAP";
}
void sidam_detector_reset_profile(sidam_detector_t *d,bool soft) { memset(d,0,sizeof(*d));d->soft_profile=soft;d->stage=DET_CAL; }
void sidam_detector_reset(sidam_detector_t *d) { sidam_detector_reset_profile(d,false); }
void sidam_detector_start_with_bias(sidam_detector_t *d,bool soft,const float bias[3]) {
 sidam_detector_reset_profile(d,soft);
 memcpy(d->bias,bias,sizeof(d->bias));d->calibrated=true;d->stage=DET_READY;
}
// Refinamiento del sesgo durante el uso: si el casco queda quieto ~2 s por casualidad
// (mismos criterios que la calibracion inicial), el promedio reemplaza al sesgo.
static void refine_bias(sidam_detector_t *d,const float *x,float a,uint64_t ms) {
 bool candidate=a>.85f && a<1.15f;
 for(int i=0;i<3 && candidate;i++)candidate=fabsf(x[i+3]-d->bias[i])<SIDAM_REFINE_MAX_STEP_DPS;
 if(!candidate){d->count=0;return;}
 if(d->count==0){d->first_ms=ms;memset(d->sum,0,sizeof(d->sum));memset(d->sumsq,0,sizeof(d->sumsq));}
 for(int i=0;i<3;i++){d->sum[i]+=x[i+3];d->sumsq[i]+=(double)x[i+3]*x[i+3];}
 d->count++;
 if(d->count<SIDAM_CALIBRATION_SAMPLES || ms-d->first_ms<1900)return;
 float mean[3];bool still=true;
 for(int i=0;i<3;i++){
  double m=d->sum[i]/d->count,var=fmax(0,d->sumsq[i]/d->count-m*m);
  mean[i]=(float)m;if(sqrt(var)>1.5)still=false;
 }
 if(still){memcpy(d->bias,mean,sizeof(mean));d->bias_updated=true;}
 d->count=0;
}
static void recalibrate(sidam_detector_t *d) { sidam_detector_reset_profile(d,d->soft_profile); }
// Un hueco descarta la secuencia en curso, pero conserva el sesgo ya estimado:
// el sesgo depende del sensor, no de la secuencia, y volver a exigir reposo es irreal en uso.
void sidam_detector_gap(sidam_detector_t *d) {
 if(!d->calibrated){recalibrate(d);d->stage=DET_GAP;return;}
 d->stage=DET_GAP;d->quiet_active=false;d->rotated=false;d->have_sample=false;
 d->freefall_active=false;d->freefall_len_ms=0;
}
unsigned sidam_detector_score(const sidam_detector_features_t *f,bool soft) {
 const float strong=soft?SIDAM_SOFT_STRONG_G:SIDAM_STRONG_G;
 const float high=soft?SIDAM_SOFT_HIGH_DPS:SIDAM_HIGH_DPS;
 unsigned score=2;                                    // impacto sobre el umbral
 if(f->saturated || f->peak_g>=strong)score++;        // impacto fuerte o fuera de rango
 if(f->sustained_samples>=SIDAM_SUSTAINED_SAMPLES)score++; // >=30 ms: no es un golpecito ni un bache
 if(f->rotated)score++;                               // giro con el impacto
 if(f->peak_dps>=high)score++;                        // giro alto (caida, volcadura)
 if(f->freefall)score++;                              // caida libre justo antes
 if(f->tilt_deg>=SIDAM_TILT_DEG)score+=2;             // el casco quedo en otra orientacion
 else if(f->tilt_deg>=SIDAM_TILT_SMALL_DEG)score++;
 if(f->still)score++;                                 // quietud tras el impacto
 if(f->calm)score++;                                  // 1.5 s de movimiento suave (ya no es requisito)
 return score;
}
// Resumen de un candidato descartado antes de la evaluacion (para calibrar en campo).
static void report_drop(sidam_detector_t *d,unsigned reason) {
 sidam_detector_features_t *f=&d->features;
 memset(f,0,sizeof(*f));
 f->valid=true;f->reason=reason;f->peak_g=d->peak_g;f->peak_dps=d->peak_dps;f->sustained_samples=d->over_count;
 f->saturated=d->impact_saturated;f->freefall=d->freefall_before;f->rotated=d->rotated;
 f->score=sidam_detector_score(f,d->soft_profile);
}
static float angle_deg(const float *a,const double *b);
// Evalua el candidato: con calma usa el promedio del tramo suave para la inclinacion; sin calma,
// el promedio movil del final de la ventana.
static bool evaluate(sidam_detector_t *d,bool calm) {
 sidam_detector_features_t *f=&d->features;
 memset(f,0,sizeof(*f));
 f->valid=true;f->calm=calm;f->reason=calm?0:2;
 f->peak_g=d->peak_g;f->peak_dps=d->peak_dps;f->sustained_samples=d->over_count;
 f->saturated=d->impact_saturated;f->freefall=d->freefall_before;f->still=calm && d->post_still;f->rotated=d->rotated;
 double mean[3];
 if(calm && d->post_n){for(int i=0;i<3;i++)mean[i]=d->post_sum[i]/d->post_n;}
 else for(int i=0;i<3;i++)mean[i]=d->post_lp[i];
 f->tilt_deg=d->impact_ref_valid?angle_deg(d->impact_ref,mean):0;
 f->score=sidam_detector_score(f,d->soft_profile);
 // Requisito de consecuencia (perfil normal, calibrado el 1-dic con giros de muneca): girar rapido
 // y volver a la misma orientacion no es un choque. Hace falta golpe fuerte, caida libre o inclinacion.
 // Inclinacion solo con giro alto: quitarse el casco lo inclina 59 grados pero gira 125 grados/s; rodar, 806 (casco, 1-dic).
 // Caida libre solo con golpe >=6 g: en la moto, los topes dan instantes de ingravidez seguidos de 3-4 g.
 bool consequence=f->saturated || f->peak_g>=SIDAM_STRONG_G || (f->freefall && f->peak_g>=SIDAM_FREEFALL_IMPACT_G) ||
  (f->tilt_deg>=SIDAM_CONSEQ_TILT_DEG && f->peak_dps>=SIDAM_HIGH_DPS);
 f->triggered=f->score>=(d->soft_profile?SIDAM_SOFT_SCORE_TRIGGER:SIDAM_SCORE_TRIGGER) && (d->soft_profile || consequence);
 d->quiet_active=false;
 if(f->triggered){d->stage=DET_COOLDOWN;d->cooldown_ms=d->last_ms+10000;return true;}
 d->stage=DET_READY;return false;
}
static float angle_deg(const float *a,const double *b) {
 double na=sqrt((double)a[0]*a[0]+(double)a[1]*a[1]+(double)a[2]*a[2]);
 double nb=sqrt(b[0]*b[0]+b[1]*b[1]+b[2]*b[2]);
 if(na<.2 || nb<.2)return 0;
 double c=(a[0]*b[0]+a[1]*b[1]+a[2]*b[2])/(na*nb);
 c=fmax(-1.0,fmin(1.0,c));
 return (float)(acos(c)*57.29577951308232);
}
bool sidam_detector_feed(sidam_detector_t *d,const float x[6],uint64_t ms) {
 for(int i=0;i<6;i++)if(!isfinite(x[i])){sidam_detector_gap(d);return false;}
 if(d->have_sample && (ms<=d->last_ms || ms-d->last_ms>50))sidam_detector_gap(d);
 if(d->stage==DET_GAP || d->stage==DET_LIMIT)
  d->stage=!d->calibrated?DET_CAL:ms<d->cooldown_ms?DET_COOLDOWN:DET_READY;
 d->last_ms=ms;d->have_sample=true;
 float a=norm3(x),gyro[3];
 if(!d->calibrated) {
  // Sesgo inicial: exige reposo y suficiente tiempo; no calibra aceleración.
  // El límite absoluto admite el sesgo medido tras resoldar (~13 grados/s, 26-nov);
  // la inmovilidad la garantiza la desviación por eje (<1.5 grados/s) más abajo.
  if(a<.85f || a>1.15f || norm3(x+3)>SIDAM_CALIBRATION_MAX_DPS) {
   recalibrate(d);return false;
  }
  if(d->count==0)d->first_ms=ms;
  double values[]={x[3],x[4],x[5],a};
  for(int i=0;i<4;i++){d->sum[i]+=values[i];d->sumsq[i]+=values[i]*values[i];}
  d->count++;
  if(d->count>=SIDAM_CALIBRATION_SAMPLES && ms-d->first_ms>=1900) {
   for(int i=0;i<4;i++) {
    double mean=d->sum[i]/d->count;
    double variance=fmax(0,d->sumsq[i]/d->count-mean*mean);
    double limit=i<3?1.5:.03;
    if(sqrt(variance)>limit){recalibrate(d);return false;}
    if(i<3)d->bias[i]=(float)mean;
   }
   d->calibrated=true;d->stage=DET_READY;
   memcpy(d->grav_ref,x,3*sizeof(float));d->grav_valid=true; // orientacion de referencia: el reposo de la calibracion
  }
  memcpy(d->previous_acc,x,3*sizeof(float));return false;
 }
 for(int i=0;i<3;i++)gyro[i]=x[i+3]-d->bias[i];
 float w=norm3(gyro);
 const bool soft=d->soft_profile;
 const float impact_g=soft?SIDAM_SOFT_IMPACT_G:SIDAM_IMPACT_G;
 const float rotation_dps=soft?SIDAM_SOFT_ROTATION_DPS:SIDAM_ROTATION_DPS;
 // Una lectura saturada es un movimiento brusco cuya amplitud real desconocemos:
 // cuenta como candidato (y como giro si satura el giroscopio) sin perder el sesgo.
 bool acc_saturated=false,gyro_saturated=false;
 for(int i=0;i<3;i++){acc_saturated|=fabsf(x[i])>=SIDAM_ACC_SAT_G;gyro_saturated|=fabsf(x[i+3])>=SIDAM_GYRO_SAT_DPS;}
 bool rough=acc_saturated || gyro_saturated || a>=impact_g;
 bool rotating=gyro_saturated || w>=rotation_dps;
 bool gentle=!acc_saturated && !gyro_saturated &&
  a>=(soft?SIDAM_SOFT_GENTLE_MIN_G:SIDAM_GENTLE_MIN_G) &&
  a<=(soft?SIDAM_SOFT_GENTLE_MAX_G:SIDAM_GENTLE_MAX_G) &&
  w<(soft?SIDAM_SOFT_GENTLE_DPS:SIDAM_GENTLE_DPS);
 memcpy(d->previous_acc,x,3*sizeof(float));
 // Caida libre: |a| casi cero (el casco cae sin apoyo). Se recuerda el ultimo tramo.
 if(a<SIDAM_FREEFALL_G){ if(!d->freefall_active){d->freefall_active=true;d->freefall_start_ms=ms;} }
 else if(d->freefall_active){d->freefall_active=false;d->freefall_end_ms=ms;d->freefall_len_ms=ms-d->freefall_start_ms;}
 // Gravedad de referencia: orientacion del casco mientras esta estable antes del impacto.
 if((d->stage==DET_READY || d->stage==DET_COOLDOWN) && a>.85f && a<1.15f && w<30.0f) {
  if(!d->grav_valid){memcpy(d->grav_ref,x,3*sizeof(float));d->grav_valid=true;}
  else for(int i=0;i<3;i++)d->grav_ref[i]+=.05f*(x[i]-d->grav_ref[i]);
 }
 if(d->stage==DET_READY || d->stage==DET_COOLDOWN)refine_bias(d,x,a,ms);else d->count=0;
 if(d->stage==DET_COOLDOWN) {
  if(ms>=d->cooldown_ms)d->stage=DET_READY;
  return false;
 }
 if(d->stage==DET_READY) {
  if(rough){
   d->stage=DET_IMPACT;d->impact_ms=ms;d->rotated=rotating;d->quiet_active=false;
   d->peak_g=a;d->peak_dps=gyro_saturated && w<SIDAM_GYRO_SAT_DPS?SIDAM_GYRO_SAT_DPS:w;d->over_count=a>=impact_g?1:0;
   d->impact_saturated=acc_saturated; // el giro saturado cuenta como giro alto, no como golpe fuerte
   memcpy(d->impact_ref,d->grav_ref,sizeof(d->impact_ref));d->impact_ref_valid=d->grav_valid;
   d->freefall_before=d->freefall_len_ms>=SIDAM_FREEFALL_MS && ms-d->freefall_end_ms<=SIDAM_FREEFALL_WINDOW_MS;
   memcpy(d->post_lp,x,sizeof(d->post_lp));
  }
  return false;
 }
 for(int i=0;i<3;i++)d->post_lp[i]+=.02f*(x[i]-d->post_lp[i]);
 bool strong_now=d->impact_saturated || d->peak_g>=(soft?SIDAM_SOFT_STRONG_G:SIDAM_STRONG_G);
 if(ms-d->impact_ms>=SIDAM_EVAL_WINDOW_MS && (d->rotated || strong_now))return evaluate(d,false);
 if(ms-d->impact_ms>=SIDAM_EVAL_WINDOW_MS){d->stage=DET_READY;d->quiet_active=false;return false;}
 if(ms-d->impact_ms<=1500) {
  if(rotating)d->rotated=true;
  if(a>d->peak_g)d->peak_g=a;
  if(w>d->peak_dps)d->peak_dps=w;
  if(a>=impact_g && !d->quiet_active)d->over_count++;
  d->impact_saturated|=acc_saturated;
 }
 // Sin giro solo sigue un impacto fuerte (golpe directo): lo demas suele ser un bache o un golpecito.
 bool strong=d->impact_saturated || d->peak_g>=(soft?SIDAM_SOFT_STRONG_G:SIDAM_STRONG_G);
 if(!d->rotated && !strong && ms-d->impact_ms>1500){report_drop(d,1);d->stage=DET_READY;return false;}
 if((d->rotated || strong) && gentle) {
  d->stage=DET_QUIET; // Movimiento suave tras el brusco (no se exige inmovilidad).
  if(!d->quiet_active){
   d->quiet_active=true;d->quiet_ms=ms;d->post_n=0;d->post_still=true;
   d->post_sum[0]=d->post_sum[1]=d->post_sum[2]=0;
  }
  for(int i=0;i<3;i++)d->post_sum[i]+=x[i];
  d->post_n++;
  if(fabsf(a-1.0f)>SIDAM_STILL_G || w>SIDAM_STILL_DPS)d->post_still=false;
  if(ms-d->quiet_ms>=SIDAM_GENTLE_MS)return evaluate(d,true);
 }else{d->stage=DET_IMPACT;d->quiet_active=false;}
 return false;
}
