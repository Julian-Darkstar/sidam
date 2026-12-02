#include "sidam_button.h"
#include <assert.h>
#include <stdio.h>
#include <string.h>
static unsigned feed(sidam_button_t *b, const char *levels) {
 unsigned presses=0; for(const char *c=levels;*c;c++) presses+=sidam_button_step(b,*c=='0'); return presses;
}
int main(void) {
 sidam_button_t b={0};
 assert(feed(&b,"1111")==0);
 assert(feed(&b,"0101010")==0);          // Rebote sin 30 ms estables.
 assert(feed(&b,"000")==1);              // Pulsacion confirmada.
 assert(feed(&b,"0000000000000000")==0); // Mantener no repite.
 assert(feed(&b,"10100")==0);            // Rebote al soltar no cuenta.
 assert(feed(&b,"111000")==1);           // Segunda pulsacion tras soltar.
 sidam_button_t stuck={0};
 assert(feed(&stuck,"000000000000")==0 && stuck.stuck_at_start); // Presionado al arrancar.
 assert(feed(&stuck,"111000")==1 && !stuck.stuck_at_start);
 sidam_prealert_t s={0};char v[20];
 assert(sidam_button_apply(&s,0)==SIDAM_BUTTON_NO_PREALERT && s.phase==SIDAM_WATCH);
 assert(sidam_prealert_trigger_soft(&s,1000));
 assert(sidam_button_apply(&s,5000)==SIDAM_BUTTON_CANCELLED);
 assert(sidam_prealert_format(&s,5000,v,sizeof v) && !strcmp(v,"E:1:CANCEL:0"));
 assert(sidam_button_apply(&s,5100)==SIDAM_BUTTON_ALREADY_CANCELLED);
 assert(sidam_prealert_command(&s,"CANCEL:1",5200)); // El telefono puede repetir CANCEL.
 sidam_prealert_update(&s,7100);assert(s.phase==SIDAM_WATCH);
 assert(sidam_prealert_trigger(&s,8000));
 // Pulsar al vencer el plazo ya no cancela: la alerta queda y una pulsacion la finaliza (RESET).
 assert(sidam_button_apply(&s,8000+SIDAM_CANCEL_WINDOW_MS)==SIDAM_BUTTON_RESET && s.phase==SIDAM_WATCH);
 assert(sidam_prealert_format(&s,24000,v,sizeof v) && !strcmp(v,"D:2:WATCH:0"));
 assert(sidam_prealert_command(&s,"SIM",24000));sidam_prealert_update(&s,24000+SIDAM_CANCEL_WINDOW_MS);
 assert(s.phase==SIDAM_ALERT);
 assert(sidam_button_apply(&s,40000)==SIDAM_BUTTON_RESET && s.phase==SIDAM_WATCH);
 assert(sidam_button_apply(&s,40100)==SIDAM_BUTTON_NO_PREALERT && s.phase==SIDAM_WATCH); // En vigilancia no hace nada.
 puts("Boton: antirrebote, una accion por pulsacion, arranque presionado ignorado; PRE->CANCEL:id y ALERT->RESET:id como la app.");
}
