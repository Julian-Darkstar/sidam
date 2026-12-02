#include "sidam_detector.h"
#include "sidam_prealert.h"
#include <assert.h>
#include <string.h>
#include <stdio.h>
int main(void) {
 sidam_detector_t detector;sidam_prealert_t state={0};char snapshot[20];
 const float rest[]={1,0,0,0,2,0},peak[]={3.5f,0,0,0,350,0},fallen[]={0,1,0,0,2,0}; // queda de lado
 sidam_detector_reset(&detector);
 for(unsigned t=0;t<2000;t+=10)assert(!sidam_detector_feed(&detector,rest,t));
 assert(!sidam_detector_feed(&detector,peak,2000));
 unsigned count=0;
 for(unsigned t=2010;t<4010;t+=10) {
  if(sidam_detector_feed(&detector,fallen,t)){
   count++;assert(sidam_prealert_trigger(&state,t));
   assert(sidam_prealert_format(&state,t,snapshot,sizeof(snapshot)));
   assert(!strcmp(snapshot,"D:1:PRE:15"));
  }
 }
 assert(count==1);
 assert(sidam_prealert_command(&state,"CANCEL:1",5000));
 assert(sidam_prealert_format(&state,5000,snapshot,sizeof(snapshot)) && !strcmp(snapshot,"D:1:CANCEL:0"));
 puts("Integracion logica con entradas sinteticas: secuencia unica -> D:1:PRE:15 -> CANCEL:1 -> D:1:CANCEL:0.");
}
