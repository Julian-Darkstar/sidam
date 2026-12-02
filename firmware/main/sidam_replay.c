#include "sidam_replay.h"
#include <string.h>
void sidam_replay_sample(unsigned index,float out[6]) {
 // Datos ficticios en g y grados/s. Nunca se escriben como lecturas físicas.
 const float rest[6]={1,0,0,0,2,0};
 memcpy(out,rest,sizeof(rest));
 if(index==200){out[0]=3.5f;out[4]=350.0f;}
 // Tras el impacto queda de lado (gravedad en Y): la inclinacion es la consecuencia que exige el detector.
 if(index>200){out[0]=0;out[1]=1;}
}
void sidam_replay_start(sidam_replay_t *r) {
 memset(r,0,sizeof(*r));sidam_detector_reset(&r->detector);r->active=true;
}
void sidam_replay_stop(sidam_replay_t *r) { r->active=false; }
bool sidam_replay_advance(sidam_replay_t *r,unsigned target) {
 if(!r->active)return false;
 if(target>SIDAM_REPLAY_SAMPLES)target=SIDAM_REPLAY_SAMPLES;
 while(r->index<target) {
  float sample[6];sidam_replay_sample(r->index,sample);
  uint64_t virtual_ms=(uint64_t)r->index*SIDAM_REPLAY_PERIOD_MS;
  r->index++;
  if(sidam_detector_feed(&r->detector,sample,virtual_ms)) {
   r->active=false;r->completed=true;return true;
  }
 }
 if(r->index==SIDAM_REPLAY_SAMPLES){r->active=false;r->failed=true;}
 return false;
}
