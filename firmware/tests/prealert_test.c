#include "sidam_prealert.h"
#include <assert.h>
#include <string.h>
#include <stdio.h>
int main(void) {
 sidam_prealert_t s={0}; char value[20];
 assert(sidam_prealert_format(&s,0,value,sizeof(value)) && !strcmp(value,"S:0:WATCH:0"));
 assert(!sidam_prealert_command(&s,"CANCEL:0",0));
 assert(!sidam_prealert_command(&s,"SIM\n",0));
 assert(sidam_prealert_command(&s,"SIM",100));
 assert(sidam_prealert_format(&s,100,value,sizeof(value)) && !strcmp(value,"S:1:PRE:15"));
 assert(!sidam_prealert_command(&s,"SIM",101));
 assert(!sidam_prealert_command(&s,"CANCEL:2",101));
 assert(!sidam_prealert_command(&s,"CANCEL:+1",101));
 assert(sidam_prealert_format(&s,1101,value,sizeof(value)) && !strcmp(value,"S:1:PRE:14"));
 assert(sidam_prealert_command(&s,"CANCEL:1",15099));
 assert(s.phase==SIDAM_CANCELLED);
 assert(sidam_prealert_command(&s,"CANCEL:1",15100));
 sidam_prealert_update(&s,17099);assert(s.phase==SIDAM_WATCH);
 assert(sidam_prealert_command(&s,"SIM",20000));
 // El estado avanza por reloj, independientemente de la presencia del teléfono.
 assert(!sidam_prealert_command(&s,"CANCEL:2",35000));assert(s.phase==SIDAM_ALERT);
 assert(!sidam_prealert_command(&s,"SIM",35001));
 assert(!sidam_prealert_command(&s,"RESET:1",35001));
 assert(sidam_prealert_command(&s,"RESET:2",35002));assert(s.phase==SIDAM_WATCH);
 assert(!sidam_prealert_format(&s,35003,value,3));
 s.id=999999; assert(sidam_prealert_command(&s,"SIM",40000));assert(s.id==1);
 sidam_prealert_t sensor={0};
 assert(sidam_prealert_trigger(&sensor,100));
 assert(sensor.detector_source);
 assert(sidam_prealert_format(&sensor,100,value,sizeof(value)) && !strcmp(value,"D:1:PRE:15"));
 assert(!sidam_prealert_trigger(&sensor,101));
 assert(sidam_prealert_command(&sensor,"CANCEL:1",200));
 sidam_prealert_update(&sensor,2200);
 assert(sidam_prealert_command(&sensor,"SIM",2300));assert(!sensor.detector_source);
 puts("Origen sensor y simulacion separados correctamente.");
 puts("Maquina de estados: inicio, plazo, cancelacion, reintento, ID obsoleto y reinicio correctos.");
}
