#include "sidam_detector.h"
#include <assert.h>
#include <stdio.h>
#include <math.h>
static const float rest[]={1,0,0,.1f,1.9f,.3f};
// Tras una caida el casco queda en otra orientacion (gravedad en Y en vez de X): consecuencia.
static const float fallen[]={0,1,0,.1f,1.9f,.3f};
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
 float peak[]={3.5f,0,0,.1f,350,0};
 calibrate(&d,0);assert(!sidam_detector_feed(&d,peak,2000));assert(d.stage==DET_IMPACT);
 unsigned triggers=0;
 for(unsigned t=2010;t<=4000;t+=10)triggers+=sidam_detector_feed(&d,fallen,t);
 assert(triggers==1 && d.stage==DET_COOLDOWN);
 for(unsigned t=4010;t<=6000;t+=10)assert(!sidam_detector_feed(&d,peak,t));
 calibrate(&d,0);float no_rotation[]={3.5f,0,0,.1f,1.9f,.3f};
 assert(!sidam_detector_feed(&d,no_rotation,2000));
 for(unsigned t=2010;t<=7500;t+=10)assert(!sidam_detector_feed(&d,rest,t));
 assert(d.stage==DET_READY);
 calibrate(&d,0);assert(!sidam_detector_feed(&d,peak,2000));
 assert(!sidam_detector_feed(&d,rest,2100));assert(d.calibrated && d.stage==DET_READY); // Hueco: descarta secuencia, conserva sesgo.
 calibrate(&d,0);float clipped[]={8,0,0,.1f,150,0};
 assert(!sidam_detector_feed(&d,clipped,2000));assert(d.stage==DET_IMPACT && d.calibrated); // Saturacion = brusco.
 calibrate(&d,0);float invalid[]={NAN,0,0,0,0,0};
 assert(!sidam_detector_feed(&d,invalid,2000));assert(d.stage==DET_GAP && d.calibrated);
 assert(!sidam_detector_feed(&d,rest,2010));assert(d.stage==DET_READY);
 calibrate(&d,0);assert(!sidam_detector_feed(&d,rest,1990));assert(d.calibrated && d.stage==DET_READY);
 calibrate(&d,0);float rotation_only[]={1,0,0,150,1.9f,.3f};
 for(unsigned t=2000;t<4000;t+=10)assert(!sidam_detector_feed(&d,rotation_only,t));
 assert(d.stage==DET_READY);
 calibrate(&d,0);
 for(unsigned t=2000;t<9000;t+=10)assert(!sidam_detector_feed(&d,peak,t));
 // Sesgo real medido tras resoldar el modulo (26-nov): debe calibrar y disparar.
 static const float biased[]={.23f,-.20f,1.01f,-8.82f,.05f,-9.66f};
 sidam_detector_reset(&d);
 for(unsigned i=0;i<200;i++)assert(!sidam_detector_feed(&d,biased,i*10));
 assert(d.calibrated && d.stage==DET_READY && fabsf(d.bias[2]+9.66f)<.001f);
 for(unsigned t=2000;t<4000;t+=10)assert(!sidam_detector_feed(&d,biased,t));
 assert(d.stage==DET_READY); // El sesgo no se confunde con giro.
 float biased_peak[]={3.5f,0,0,-8.82f,350,-9.66f};
 static const float biased_fallen[]={1.01f,-.20f,.23f,-8.82f,.05f,-9.66f}; // quedo de lado
 assert(!sidam_detector_feed(&d,biased_peak,4000));assert(d.stage==DET_IMPACT);
 triggers=0;for(unsigned t=4010;t<=6000;t+=10)triggers+=sidam_detector_feed(&d,biased_fallen,t);
 assert(triggers==1);
 // Movimiento con sesgo: la desviacion por eje impide calibrar.
 sidam_detector_reset(&d);
 for(unsigned i=0;i<400;i++){float m[]={.23f,-.20f,1.01f,-8.82f+((i%2)?6:-6),.05f,-9.66f};sidam_detector_feed(&d,m,i*10);}
 assert(!d.calibrated);
 // Por encima del limite absoluto sigue sin calibrar.
 sidam_detector_reset(&d);float fast[]={1,0,0,30,0,0};
 for(unsigned i=0;i<400;i++)sidam_detector_feed(&d,fast,i*10);
 assert(!d.calibrated);
 // Movimiento suave (no inmovil) tras el brusco: completa el patron.
 // FW 10: el impacto dura >=30 ms (3 muestras); un pico aislado con movimiento posterior no basta.
 calibrate(&d,0);for(unsigned t=2000;t<2030;t+=10)assert(!sidam_detector_feed(&d,peak,t));
 triggers=0;
 for(unsigned t=2030;t<=4000;t+=10){float g[]={.2f,(t/10)%2?1.2f:.85f,0,.1f+40*((t/10)%3==0),1.9f+35,.3f};triggers+=sidam_detector_feed(&d,g,t);}
 assert(triggers==1 && d.stage==DET_COOLDOWN);
 // Saturacion en la sacudida seguida de movimiento suave: dispara sin recalibrar.
 calibrate(&d,0);float shake[]={16,-3,2,1995,-400,200};
 for(unsigned t=2000;t<2300;t+=10)assert(!sidam_detector_feed(&d,shake,t));
 assert(d.calibrated && d.stage==DET_IMPACT);
 triggers=0;for(unsigned t=2300;t<=4000;t+=10){float g[]={1.1f,.1f,0,.1f,1.9f+30,.3f};triggers+=sidam_detector_feed(&d,g,t);}
 assert(triggers==1);
 // Movimiento sostenido por encima de lo suave (giro 90 grados/s): no dispara.
 calibrate(&d,0);assert(!sidam_detector_feed(&d,peak,2000));
 for(unsigned t=2010;t<=9000;t+=10){float m[]={1,0,0,.1f,1.9f+90,.3f};assert(!sidam_detector_feed(&d,m,t));}
 // Hueco durante el enfriamiento: no lo acorta.
 calibrate(&d,0);assert(!sidam_detector_feed(&d,peak,2000));
 for(unsigned t=2010;t<=4000;t+=10)sidam_detector_feed(&d,fallen,t);
 assert(d.stage==DET_COOLDOWN);assert(!sidam_detector_feed(&d,fallen,5000));assert(d.stage==DET_COOLDOWN);
 // ---- FW 10: evaluacion por puntaje ----
 // Bache o golpecito: pico de 3.5 g con giro alto y luego movimiento normal -> puntaje 5 pero sin consecuencia, sin disparo.
 calibrate(&d,0);assert(!sidam_detector_feed(&d,peak,2000));
 for(unsigned t=2010;t<=6000;t+=10){float g[]={(t/10)%2?1.2f:.85f,.2f,0,.1f+40*((t/10)%3==0),1.9f+35,.3f};assert(!sidam_detector_feed(&d,g,t));}
 assert(d.features.valid && !d.features.triggered && d.features.score==5);
 // Casco que cae: caida libre 400 ms, impacto que satura, giro alto, queda de lado y quieto.
 calibrate(&d,0);
 for(unsigned t=2000;t<3000;t+=10)assert(!sidam_detector_feed(&d,rest,t)); // referencia de gravedad en +X
 for(unsigned t=3000;t<3400;t+=10){float ff[]={.05f,0,0,.1f,1.9f+20,.3f};assert(!sidam_detector_feed(&d,ff,t));}
 float hit[]={16,4,-3,600,1.9f,.3f};
 for(unsigned t=3400;t<3440;t+=10)assert(!sidam_detector_feed(&d,hit,t));
 triggers=0;
 for(unsigned t=3440;t<=5500;t+=10){float side[]={0,1,0,.1f,1.9f,.3f};triggers+=sidam_detector_feed(&d,side,t);}
 assert(triggers==1);
 assert(d.features.freefall && d.features.saturated && d.features.still && d.features.tilt_deg>80);
 assert(d.features.score>=10);
 // Golpe directo fuerte sin giro y el casco queda inclinado: dispara aunque no haya giro.
 calibrate(&d,0);for(unsigned t=2000;t<3000;t+=10)sidam_detector_feed(&d,rest,t);
 float direct[]={9,0,0,.1f,1.9f,.3f};
 for(unsigned t=3000;t<3040;t+=10)assert(!sidam_detector_feed(&d,direct,t));
 triggers=0;
 for(unsigned t=3040;t<=5000;t+=10){float tilt[]={.6f,.8f,0,.1f,1.9f+30,.3f};triggers+=sidam_detector_feed(&d,tilt,t);}
 assert(triggers==1 && !d.features.rotated && d.features.tilt_deg>45);
 // Impacto moderado sin giro (3.5 g, no fuerte): se descarta a los 1.5 s.
 calibrate(&d,0);
 for(unsigned t=2000;t<2040;t+=10)assert(!sidam_detector_feed(&d,no_rotation,t));
 for(unsigned t=2040;t<=6000;t+=10)assert(!sidam_detector_feed(&d,rest,t));
 assert(d.stage==DET_READY);
 // Perfil de ensayo suave: sacudida de 1.2 g con giro y movimiento suave sigue disparando (puntaje 4).
 sidam_detector_reset_profile(&d,true);
 for(unsigned i=0;i<200;i++)sidam_detector_feed(&d,rest,i*10);
 float soft_peak[]={1.3f,0,0,.1f,1.9f+40,.3f};
 assert(!sidam_detector_feed(&d,soft_peak,2000));
 triggers=0;for(unsigned t=2010;t<=4000;t+=10){float g[]={(t/10)%2?1.05f:.95f,.1f,0,.1f,1.9f+18,.3f};triggers+=sidam_detector_feed(&d,g,t);}
 assert(triggers==1 && d.features.score>=4);
 // ---- FW 10: sin calibracion al activar ----
 {
  const float known[3]={-8.82f,.05f,-9.66f};
  sidam_detector_start_with_bias(&d,false,known);
  assert(d.stage==DET_READY && d.calibrated); // listo de inmediato, sin pedir reposo
  for(unsigned t=0;t<500;t+=10)assert(!sidam_detector_feed(&d,biased,t));
  assert(d.stage==DET_READY);
  // Patron real justo despues de activar: dispara sin haber calibrado.
  for(unsigned t=500;t<530;t+=10)assert(!sidam_detector_feed(&d,biased_peak,t));
  triggers=0;for(unsigned t=530;t<=2500;t+=10)triggers+=sidam_detector_feed(&d,biased_fallen,t);
  assert(triggers==1);
  // Refinamiento: el sesgo real cambio 3 grados/s; un reposo casual de 2 s lo corrige solo.
  const float drifted[]={.23f,-.20f,1.01f,-5.82f,.05f,-9.66f};
  sidam_detector_start_with_bias(&d,false,known);d.bias_updated=false;
  for(unsigned t=0;t<2200;t+=10)assert(!sidam_detector_feed(&d,drifted,t));
  assert(d.bias_updated && fabsf(d.bias[0]+5.82f)<.01f && d.stage==DET_READY);
  // Movimiento continuo: no refina.
  sidam_detector_start_with_bias(&d,false,known);d.bias_updated=false;
  for(unsigned i=0;i<400;i++){float m[]={1,0,0,-8.82f+((i%2)?6:-6),.05f,-9.66f};sidam_detector_feed(&d,m,i*10);}
  assert(!d.bias_updated && fabsf(d.bias[0]+8.82f)<.001f);
 }
 // ---- Ventana de evaluacion: la calma ya no es requisito ----
 // Golpe fuerte con giro y el casco sigue moviendose (rueda, lo levantan): dispara al cerrar la ventana.
 calibrate(&d,0);for(unsigned t=2000;t<3000;t+=10)sidam_detector_feed(&d,rest,t);
 {float crash[]={12,3,-2,450,1.9f,.3f};
  for(unsigned t=3000;t<3040;t+=10)assert(!sidam_detector_feed(&d,crash,t));}
 triggers=0;
 for(unsigned t=3040;t<=9500;t+=10){float roll[]={(t/10)%4?1.8f:.4f,.6f,.3f,.1f+((t/10)%3?90:-90),1.9f,.3f};triggers+=sidam_detector_feed(&d,roll,t);}
 assert(triggers==1 && !d.features.calm && d.features.reason==2 && d.features.score>=5);
 // Golpe moderado con giro y movimiento continuo: se evalua a los 6 s y no dispara (puntaje 3).
 calibrate(&d,0);assert(!sidam_detector_feed(&d,peak,2000));
 for(unsigned t=2010;t<=9000;t+=10){float roll[]={(t/10)%4?1.8f:.4f,.6f,.3f,.1f+((t/10)%3?90:-90),1.9f,.3f};assert(!sidam_detector_feed(&d,roll,t));}
 assert(d.features.valid && !d.features.triggered && d.features.reason==2);
 // ---- Giros de muneca medidos en la sesion fisica del 1-dic (F:8:42:2129:36, F:5:39:474:2, F:5:31:1507:3) ----
 // Giro muy rapido con aceleracion moderada y el dispositivo vuelve casi a la misma orientacion: no dispara.
 {
  const float wrist[][3]={{4.2f,2000,36},{3.9f,474,2},{3.1f,1507,3}}; // pico g, giro max, inclinacion final
  for(int k=0;k<3;k++){
   calibrate(&d,0);for(unsigned t=2000;t<2500;t+=10)sidam_detector_feed(&d,rest,t);
   float flick[]={wrist[k][0],0,0,wrist[k][1],1.9f,.3f};
   for(unsigned t=2500;t<2530;t+=10)assert(!sidam_detector_feed(&d,flick,t));
   float rad=wrist[k][2]*3.14159265f/180;
   triggers=0;for(unsigned t=2530;t<=9000;t+=10){float end[]={cosf(rad),sinf(rad),0,.1f,1.9f,.3f};triggers+=sidam_detector_feed(&d,end,t);}
   assert(triggers==0 && d.features.valid && !d.features.triggered);
  }
 }
 puts("Giros de muneca de la sesion fisica (3 casos medidos): descartados por falta de consecuencia (sin golpe fuerte, caida libre ni inclinacion >=45 grados).");
 // ---- Casco montado (sesion del 1-dic): quitarse el casco frente a rodar ----
 {
  const float mounted[][4]={{3.2f,125,59,0},{3.7f,806,46,1}}; // pico g, giro, inclinacion, debe disparar
  for(int k=0;k<2;k++){
   calibrate(&d,0);for(unsigned t=2000;t<2500;t+=10)sidam_detector_feed(&d,rest,t);
   float hit[]={mounted[k][0],0,0,mounted[k][1],1.9f,.3f};
   for(unsigned t=2500;t<2530;t+=10)assert(!sidam_detector_feed(&d,hit,t));
   float rad=mounted[k][2]*3.14159265f/180;
   triggers=0;for(unsigned t=2530;t<=9000;t+=10){float end[]={cosf(rad),sinf(rad),0,.1f,1.9f,.3f};triggers+=sidam_detector_feed(&d,end,t);}
   assert(triggers==(unsigned)mounted[k][3]);
  }
 }
 puts("Casco montado: quitarse el casco (59 grados, 125 grados/s) no dispara; rodar (46 grados, 806 grados/s) dispara.");
 // ---- Recorrido en moto (2-dic): tope con ingravidez breve y golpe de 3.4 g (F:5:34:158:1:15) ----
 calibrate(&d,0);
 for(unsigned t=2000;t<2500;t+=10)sidam_detector_feed(&d,rest,t);
 {float lowg[]={.2f,0,0,.1f,1.9f,.3f};for(unsigned t=2500;t<2650;t+=10)sidam_detector_feed(&d,lowg,t);} // 150 ms casi sin gravedad
 {float bump[]={3.4f,0,0,158,1.9f,.3f};for(unsigned t=2650;t<2680;t+=10)assert(!sidam_detector_feed(&d,bump,t));}
 triggers=0;for(unsigned t=2680;t<=9000;t+=10)triggers+=sidam_detector_feed(&d,rest,t);
 assert(triggers==0 && d.features.valid && d.features.freefall && !d.features.triggered);
 puts("Moto: tope con ingravidez breve y golpe de 3.4 g no dispara (la caida libre exige golpe >=6 g).");
 puts("Ventana de 6 s: golpe fuerte con giro dispara aunque no haya calma; golpe moderado con movimiento continuo no.");
 puts("Sin calibracion al activar: READY inmediato con sesgo conocido; refinamiento en reposo casual, no en movimiento.");
 puts("Puntaje FW 10: bache aislado descartado; caida con caida libre, saturacion, giro, inclinacion y quietud; golpe directo sin giro; ensayo suave conservado.");
 puts("Fase suave: movimiento suave y saturacion completan el patron; giro sostenido no; huecos conservan sesgo y enfriamiento.");
 puts("Sesgo de giro de 13 grados/s: calibra, no dispara en reposo y detecta la secuencia.");
 puts("Sin disparo con giro aislado ni movimiento sin reposo final.");
 puts("Detector: sesgo, reposo, secuencia positiva sintetica, enfriamiento, ausencia de giro, huecos, saturacion y NaN correctos.");
}
