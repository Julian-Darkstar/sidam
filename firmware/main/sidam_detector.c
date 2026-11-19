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
static void recalibrate(sidam_detector_t *d) { sidam_detector_reset_profile(d,d->soft_profile); }
void sidam_detector_gap(sidam_detector_t *d) { recalibrate(d);d->stage=DET_GAP; }
bool sidam_detector_feed(sidam_detector_t *d,const float x[6],uint64_t ms) {
 for(int i=0;i<6;i++)if(!isfinite(x[i])){sidam_detector_gap(d);return false;}
 if(d->have_sample && (ms<=d->last_ms || ms-d->last_ms>50))sidam_detector_gap(d);
 if(d->stage==DET_GAP || d->stage==DET_LIMIT)d->stage=DET_CAL;
 bool previous=d->have_sample;
 d->last_ms=ms;d->have_sample=true;
 float a=norm3(x),gyro[3];
 if(!d->calibrated) {
  // Sesgo inicial: exige reposo y suficiente tiempo; no calibra aceleración.
  if(a<.85f || a>1.15f || norm3(x+3)>10.0f) {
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
  }
  memcpy(d->previous_acc,x,3*sizeof(float));return false;
 }
 for(int i=0;i<3;i++)gyro[i]=x[i+3]-d->bias[i];
 float w=norm3(gyro),delta[3];
 for(int i=0;i<3;i++)delta[i]=x[i]-d->previous_acc[i];
 bool quiet=previous && a>=.85f && a<=1.15f && w<8.0f && norm3(delta)<.06f;
 memcpy(d->previous_acc,x,3*sizeof(float));
 // Un rango saturado no entrega la amplitud real; nunca lo tratamos como pico calibrado.
 for(int i=0;i<3;i++)if(fabsf(x[i])>=7.9f || fabsf(x[i+3])>=990.0f) {
  recalibrate(d);d->stage=DET_LIMIT;return false;
 }
 if(d->stage==DET_COOLDOWN) {
  if(ms>=d->cooldown_ms)d->stage=DET_READY;
  return false;
 }
 if(d->stage==DET_READY) {
  if(a>=(d->soft_profile?SIDAM_SOFT_IMPACT_G:SIDAM_IMPACT_G)) {
   d->stage=DET_IMPACT;d->impact_ms=ms;d->rotated=w>=(d->soft_profile?SIDAM_SOFT_ROTATION_DPS:SIDAM_ROTATION_DPS);d->quiet_active=false;
  }
  return false;
 }
 if(ms-d->impact_ms>5000){d->stage=DET_READY;d->quiet_active=false;return false;}
 if(ms-d->impact_ms<=1500 && w>=(d->soft_profile?SIDAM_SOFT_ROTATION_DPS:SIDAM_ROTATION_DPS))d->rotated=true;
 if(!d->rotated && ms-d->impact_ms>1500){d->stage=DET_READY;return false;}
 if(d->rotated && quiet) {
  d->stage=DET_QUIET;
  if(!d->quiet_active){d->quiet_active=true;d->quiet_ms=ms;}
  if(ms-d->quiet_ms>=1500) {
   d->stage=DET_COOLDOWN;d->cooldown_ms=ms+10000;d->quiet_active=false;return true;
  }
 }else{d->stage=DET_IMPACT;d->quiet_active=false;}
 return false;
}
