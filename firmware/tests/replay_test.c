#include "sidam_replay.h"
#include "sidam_prealert.h"
#include <assert.h>
#include <stdio.h>
#include <string.h>
int main(int argc,char **argv) {
 if(argc==2) {
  FILE *f=fopen(argv[1],"w");assert(f);
  fprintf(f,"t_virtual_ms,ax_g,ay_g,az_g,gx_dps,gy_dps,gz_dps\n");
  for(unsigned i=0;i<SIDAM_REPLAY_SAMPLES;i++){
   float x[6];sidam_replay_sample(i,x);
   fprintf(f,"%u,%.3f,%.3f,%.3f,%.3f,%.3f,%.3f\n",i*10,x[0],x[1],x[2],x[3],x[4],x[5]);
  }
  fclose(f);
 }
 sidam_replay_t r;sidam_prealert_t state={0};char value[20];
 sidam_replay_start(&r);
 assert(!sidam_replay_advance(&r,200));assert(r.detector.calibrated);
 assert(!sidam_replay_advance(&r,201));assert(r.detector.stage==DET_IMPACT);
 assert(!sidam_replay_advance(&r,351));
 assert(sidam_replay_advance(&r,352));assert(r.completed && !r.active && !r.failed);
 assert(!sidam_replay_advance(&r,401)); // No repetir el evento.
 assert(sidam_prealert_trigger_synthetic(&state,10000));
 assert(!state.detector_source && state.synthetic_source);
 assert(sidam_prealert_format(&state,10000,value,sizeof(value)) && !strcmp(value,"T:1:PRE:15"));
 assert(sidam_prealert_command(&state,"CANCEL:1",11000));
 assert(sidam_prealert_format(&state,11000,value,sizeof(value)) && !strcmp(value,"T:1:CANCEL:0"));
 sidam_prealert_update(&state,13000);
 assert(sidam_prealert_command(&state,"SIM",14000));
 assert(!state.detector_source && !state.synthetic_source);
 sidam_replay_start(&r);sidam_replay_stop(&r);
 assert(!sidam_replay_advance(&r,401) && !r.completed);
 puts("REPLAY: patron reconocido por sidam_detector_feed al procesar muestra 352, tiempo virtual 3510 ms (FW 10: impacto con giro y el casco queda de lado); origen T, cancelacion, no repeticion y detencion correctos.");
}
