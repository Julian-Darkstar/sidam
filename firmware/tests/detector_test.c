#include "sidam_detector.h"
#include <assert.h>
#include <stdio.h>
#include <math.h>
static const float rest[]={1,0,0,.1f,1.9f,.3f};
static void calibrate(sidam_detector_t *d,uint64_t start) {
 sidam_detector_reset(d);
 for(unsigned i=0;i<200;i++)assert(!sidam_detector_feed(d,rest,start+i*10));
 assert(d->calibrated && d->stage==DET_READY);
}
int main(void) {
 sidam_detector_t d;calibrate(&d,0);
 assert(fabsf(d.bias[1]-1.9f)<.001f);
 for(unsigned i=200;i<6200;i++)assert(!sidam_detector_feed(&d,rest,i*10));
 assert(d.stage==DET_READY); // Un minuto sintético inmóvil, no sensor real.
 float peak[]={3.5f,0,0,.1f,150,0};
 calibrate(&d,0);assert(!sidam_detector_feed(&d,peak,2000));assert(d.stage==DET_IMPACT);
 unsigned triggers=0;
 for(unsigned t=2010;t<=4000;t+=10)triggers+=sidam_detector_feed(&d,rest,t);
 assert(triggers==1 && d.stage==DET_COOLDOWN);
 for(unsigned t=4010;t<=6000;t+=10)assert(!sidam_detector_feed(&d,peak,t));
 calibrate(&d,0);float no_rotation[]={3.5f,0,0,.1f,1.9f,.3f};
 assert(!sidam_detector_feed(&d,no_rotation,2000));
 for(unsigned t=2010;t<=7500;t+=10)assert(!sidam_detector_feed(&d,rest,t));
 assert(d.stage==DET_READY);
 calibrate(&d,0);assert(!sidam_detector_feed(&d,peak,2000));
 assert(!sidam_detector_feed(&d,rest,2100));assert(!d.calibrated); // Hueco de datos.
 calibrate(&d,0);float clipped[]={8,0,0,.1f,150,0};
 assert(!sidam_detector_feed(&d,clipped,2000));assert(d.stage==DET_LIMIT);
 calibrate(&d,0);float invalid[]={NAN,0,0,0,0,0};
 assert(!sidam_detector_feed(&d,invalid,2000));assert(d.stage==DET_GAP);
 calibrate(&d,0);assert(!sidam_detector_feed(&d,rest,1990));assert(!d.calibrated);
 calibrate(&d,0);float rotation_only[]={1,0,0,150,1.9f,.3f};
 for(unsigned t=2000;t<4000;t+=10)assert(!sidam_detector_feed(&d,rotation_only,t));
 assert(d.stage==DET_READY);
 calibrate(&d,0);
 for(unsigned t=2000;t<9000;t+=10)assert(!sidam_detector_feed(&d,peak,t));
 puts("Sin disparo con giro aislado ni movimiento sin reposo final.");
 puts("Detector: sesgo, reposo, secuencia positiva sintetica, enfriamiento, ausencia de giro, huecos, saturacion y NaN correctos.");
}
