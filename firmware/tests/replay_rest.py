"""Reproduce reposo real existente en el detector C; no es una prueba nueva de impacto."""
import csv,ctypes,hashlib,json,subprocess,tempfile
from pathlib import Path
ROOT=Path(__file__).resolve().parents[2]
with tempfile.TemporaryDirectory(prefix='sidam_replay_') as tmp:
 p=Path(tmp)
 (p/'wrapper.c').write_text('''#include "sidam_detector.h"
static sidam_detector_t d;
void replay_reset(void){sidam_detector_reset(&d);}
int replay_feed(const float *s,unsigned long long ms){return sidam_detector_feed(&d,s,ms);}
int replay_ready(void){return d.calibrated;}
float replay_bias(int i){return d.bias[i];}
''')
 subprocess.run(['cc','-std=c11','-Wall','-Wextra','-Werror','-fPIC','-shared','-I'+str(ROOT/'firmware/main'),str(ROOT/'firmware/main/sidam_detector.c'),str(p/'wrapper.c'),'-lm','-o',str(p/'detector.so')],check=True)
 lib=ctypes.CDLL(str(p/'detector.so'))
 lib.replay_feed.argtypes=[ctypes.POINTER(ctypes.c_float),ctypes.c_ulonglong]
 lib.replay_bias.argtypes=[ctypes.c_int];lib.replay_bias.restype=ctypes.c_float
 lib.replay_reset()
 source=ROOT/'evidencias/reposo_02.csv'
 with source.open() as f:rows=list(csv.DictReader(f))
 events=0
 for row in rows:
  values=[float(row[k]) for k in ['ax_g','ay_g','az_g','gx_dps','gy_dps','gz_dps']]
  events+=lib.replay_feed((ctypes.c_float*6)(*values),int(float(row['t_ms'])))
 assert events==0 and lib.replay_ready()
 result={'fuente':str(source.relative_to(ROOT)),'sha256':hashlib.sha256(source.read_bytes()).hexdigest(),'muestras':len(rows),'duracion_s':(float(rows[-1]['t_ms'])-float(rows[0]['t_ms']))/1000,'eventos':events,'sesgo_inicial_estimado_dps':[lib.replay_bias(i) for i in range(3)],'tipo':'Reproduccion offline de reposo real de fase 2; no valida deteccion de impactos ni equivale a nuevo ensayo fisico.'}
 print(json.dumps(result,indent=2))
