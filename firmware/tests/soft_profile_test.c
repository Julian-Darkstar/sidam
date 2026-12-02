#include "sidam_detector.h"
#include "sidam_prealert.h"
#include <assert.h>
#include <string.h>
#include <stdio.h>
static void calibrate(sidam_detector_t *d,unsigned start) {
 float rest[6]={1,0,0,0,2,0};
 for(unsigned i=0;i<200;i++)assert(!sidam_detector_feed(d,rest,start+i*10));
 assert(d->stage==DET_READY);
}
int main(void) {
 sidam_detector_t soft,normal;
 sidam_detector_reset_profile(&soft,true);sidam_detector_reset(&normal);
 calibrate(&soft,0);calibrate(&normal,0);
 float rest[6]={1,0,0,0,2,0},move[6]={1.25f,0,0,0,42,0};
 assert(!sidam_detector_feed(&soft,move,2000));
 assert(!sidam_detector_feed(&normal,move,2000));
 assert(soft.stage==DET_IMPACT && normal.stage==DET_READY);
 unsigned positives=0;
 for(unsigned i=201;i<=400;i++){
  positives+=sidam_detector_feed(&soft,rest,i*10);
  assert(!sidam_detector_feed(&normal,rest,i*10));
 }
 assert(positives==1);
 sidam_detector_gap(&soft);assert(soft.soft_profile);
 calibrate(&soft,14000); // Tras el enfriamiento de 10 s, que un hueco ya no acorta.
 float saturation[6]={16,0,0,0,0,0};
 assert(!sidam_detector_feed(&soft,saturation,16000));assert(soft.soft_profile && soft.stage==DET_IMPACT && soft.calibrated);
 // FW 10: golpe que satura (fuerte) y reposo posterior completa el patron aun sin giro.
 positives=0;for(unsigned t=16010;t<=18000;t+=10)positives+=sidam_detector_feed(&soft,rest,t);
 assert(positives==1 && soft.soft_profile && soft.features.saturated && !soft.features.rotated);
 sidam_detector_reset_profile(&soft,true);calibrate(&soft,0);
 float tilt[6]={0,0,1,0,42,0};
 assert(!sidam_detector_feed(&soft,tilt,2000));assert(soft.stage==DET_READY);
 // Superar aceleracion sin giro tampoco completa el patron.
 float acceleration[6]={1.25f,0,0,0,2,0};
 assert(!sidam_detector_feed(&soft,acceleration,2010));
 for(unsigned i=202;i<=700;i++)assert(!sidam_detector_feed(&soft,rest,i*10));
 sidam_prealert_t s={0};char message[20];
 assert(sidam_prealert_trigger_soft(&s,0));
 assert(sidam_prealert_format(&s,0,message,sizeof message));assert(!strcmp(message,"E:1:PRE:15"));
 assert(sidam_prealert_command(&s,"CANCEL:1",100));
 assert(sidam_prealert_format(&s,100,message,sizeof message));assert(!strcmp(message,"E:1:CANCEL:0"));
 sidam_prealert_update(&s,2200);assert(sidam_prealert_trigger_synthetic(&s,2200));assert(!s.soft_source && s.synthetic_source);
 assert(sidam_prealert_command(&s,"CANCEL:2",2300));sidam_prealert_update(&s,4400);
 assert(sidam_prealert_command(&s,"SIM",4400));assert(!s.soft_source && !s.synthetic_source && !s.detector_source);
 puts("Ensayo suave: umbrales separados, reposo/giro aislado/aceleracion sin giro sin disparo; recuperacion conserva perfil; origen E y cancelacion correctos. Entradas de estas pruebas son sinteticas.");
}
