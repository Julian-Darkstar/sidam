"""Revision 2: USB a izquierda; TP4056 e interfaz de alimentacion opcional por cable.
Interruptor DPDT externo: OFF antes de USB del ESP o carga. No power-path automatico.
Huella de modulos y corriente de bateria pendientes: NO FABRICAR.
"""
from pathlib import Path
import json,math
import helpers_pcb as base
from helpers_pcb import V,segment,rect,text
from cad import kicad_pcb
from cad.kicad import route
from kicode import KiCad
from kicode.geometry import Angle
from kicode.board_types import Track,BoardCircle
from kicode.proto.board.board_types_pb2 import BoardLayer as L
from kicode.proto.board.board_commands_pb2 import NetlistMatchMode
from kicode.util.units import from_mm
HERE=Path(__file__).resolve().parent
BOARD=HERE/'SIDAM_portadora_preliminar.kicad_pcb'
PARTS={
 'J1':('Header_1x08',(19.89,23.62),270,'ESP fila GPIO5...21'),
 'J2':('Header_1x08',(19.89,8.38),270,'ESP fila 5V GND 3V3'),
 'J3':('Header_1x08',(33.11,22),90,'IMU 8 pines'),
 'J4':('Wire_Link_12p7',(35.65,25),0,'PUENTE GND-AD0'),
 'J5':('Header_1x02',(43,29),90,'BOTON RESERVA'),
 'J6':('Header_1x02',(10,28),90,'BATERIA +-'),
 'J7':('Header_1x02',(17,28),90,'TP4056 B+-'),
 'J8':('Header_1x02',(40,4.5),90,'TP4056 OUT+-'),
 'J9':('Header_1x02',(28,11),0,'ETAPA OPCIONAL IN+-'),
 'J10':('Header_1x02',(24,11),0,'ETAPA OPCIONAL OUT+-'),
 'J11':('Header_1x04',(27,4.5),90,'INTERRUPTOR DPDT EXTERNO'),
}
NETS={
 '3V3':[('J2','6'),('J3','1')],
 'GND':[('J2','7'),('J3','7'),('J4','2'),('J8','2'),('J9','2'),('J10','2')],
 'GND_IMU_WIRE':[('J3','2'),('J4','1')],
 'SCL_GPIO5':[('J1','8'),('J3','3')],
 'SDA_GPIO4':[('J2','5'),('J3','4')],
 'BAT_RAW_PLUS':[('J6','1'),('J7','1')],
 'BAT_RAW_MINUS':[('J6','2'),('J7','2')],
 'PROTECTED_OUT_PLUS':[('J8','1'),('J11','4')],
 'ETAPA_IN_CONMUTADA':[('J11','3'),('J9','1')],
 'ETAPA_OUT_VIN':[('J10','1'),('J11','2')],
 'ESP_VIN_CONMUTADO':[('J11','1'),('J2','8')],
}
HAND=[
 ('BAT_RAW_PLUS',.8,[(10,28),(10,26.8),(11.1,25.7),(14.7,25.7),(17,28)]),
 ('BAT_RAW_MINUS',.8,[(12.54,28),(12.54,30.2),(18.54,30.2),(19.54,29.2),(19.54,28)]),
 ('GND',.8,[(48.35,22),(48.35,25)]),
 ('PROTECTED_OUT_PLUS',.8,[(34.62,4.5),(40,4.5)]),
 ('GND',.8,[(24,13.54),(28,13.54)]),
 ('GND_IMU_WIRE',.8,[(35.65,22),(35.65,25)]),
]
if __name__=='__main__':
 base.HERE=HERE;base.BOARD=BOARD;base.PARTS=PARTS;base.NETS=NETS;base.ROUTES=HAND;base.netlist()
 spec=json.loads((HERE/'ESPECIFICACION_CIRCUITO.json').read_text())
 spec.update({'scope':'REV2 USB IZQUIERDA; interfaz TP4056 B/OUT y etapa opcional SIN seleccion definitiva; NO FABRICAR',
  'assumptions':['SuperMini alimentada por su pin 5V, confirmar regulador/pinout de placa real','TP4056 con B+/B- y OUT+/OUT- separados confirmado por usuario; verificar proteccion real','J9/J10 quedan sin conexion externa hasta verificar regulador real; elevador no comprado ni obligatorio','Si se usa elevador, ajustar y medir salida a 5V antes de conectar','Si se omite, solo autorizar puente externo tras verificar regulador, circuito USB y funcionamiento con bateria decreciente','OFF desconecta entrada y salida del elevador, no hay conmutacion USB automatica','Cargar y programar con interruptor OFF','Bateria400mAh: corriente de carga y descarga no verificada','Paso2.54 y filasESP15.24nominales, pendientes de medir','Modulos TP4056/elevador por cable, sin huella fisica inventada','J5 sigue sin GPIO, reserva aislada'],
  'external_functions':{'TP4056':'J7 a B+/B-, J8 a OUT+/OUT-, USB propio para cargar','POWER_STAGE_PENDING':'J9 entrada, J10 salida hacia pin 5V/VIN. Mantener abiertos hasta validar etapa o regulador existente. Los nombres ETAPA_* son identificadores provisionales, no una seleccion de compra.','SW_DPDT_RUN':[['J11.1','J11.2'],['J11.3','J11.4']],'WIRE_J4_REQUIRED':[['J4.1','J4.2']],'SW_DPDT_OFF':[],'SW_OFF_unused':'Throws OFF del interruptor sin cablear; el conector J11 solo usa cuatro conductores'},
  'usb_access':'Modulo desplazado4mm haciaizq; conector rebasa ligeramentePCB. Carcasa requiere ventana para el cuerpo del cable; no asumir USB a ras de pared.'})
 (HERE/'ESPECIFICACION_CIRCUITO.json').write_text(json.dumps(spec,indent=2,ensure_ascii=False))
 with kicad_pcb.edit(BOARD) as b:
  k=KiCad.from_client(b._kicad);k.load_all_libraries();k.wait_for_libraries()
  result=b.import_netlist(str(HERE/'portadora.net'),match_mode=NetlistMatchMode.NMM_REFERENCE,delete_extra_footprints=False)
  (HERE/'revision_importacion.txt').write_text(result.report)
  if result.error_count:raise ValueError(result.report)
  fs={f.reference_field.text.value:f for f in b.get_footprints()}
  for ref,(name,pos,ang,value) in PARTS.items():
   f=fs[ref];f.position=V(pos);f.orientation=Angle.from_degrees(ang);f.reference_field.visible=False;f.value_field.visible=False;b.update_items([f])
  # Rutas de la revision anterior no sirven tras girar el ESP.
  b.remove_items(b.get_tracks())
  b.remove_items([s for s in b.get_shapes() if s.layer!=L.BL_Edge_Cuts]);b.remove_items(b.get_text())
  graphics=rect((0,7),(22,25),L.BL_F_Fab)+rect((32,8),(52,24),L.BL_F_Fab)
  graphics += [text('ESP32-C3',(10.5,15),1),text('<- USB',(10.5,17.5),.9),text('IMU 8 PINES',(42,13),.85),text('REV2',(27,30.5),.8),text('USB/CARGA: SW OFF',(12,3.5),.8),text('J6 BAT',(11,31),.8),text('J7 B',(18,31),.8),text('J8 OUT',(41,1),.8),text('J5',(44,31),.8),text('J9 IN',(29,8),.8),text('J10 VIN',(23,6.4),.8),text('J11 DPDT',(30,1),.8),text('J4 GND+AD0',(42,26.5),.8)]
  for x,y in [(4,3),(52,3),(52,29),(4,29)]:
   c=BoardCircle();c.center=V((x,y));c.radius_point=V((x+1.2,y));c.layer=L.BL_Dwgs_User;c.attributes.width=from_mm(.1);graphics.append(c)
  # Antena nominal: dibujo para revision, no zonaRF certificada.
  graphics+=rect((18,12),(22,20),L.BL_Dwgs_User)
  b.create_items(graphics)
  nets={n.name:n for n in b.get_nets()}
  tracks=[]
  for net,width,pts in HAND:
   for a,z in zip(pts,pts[1:]):
    t=Track();t.start=V(a);t.end=V(z);t.width=from_mm(width);t.layer=L.BL_B_Cu;t.net=nets[net];tracks.append(t)
  b.create_items(tracks)
 print('Placed and hand-routed',flush=True)
 # En una segunda operacion, dirigir las conexiones especificas por una sola cara.
 with kicad_pcb.edit(BOARD) as b:
  plan=[{'net':n,'width':w,'layers':['B.Cu'],'vias':0} for n,w in [('3V3',.8),('SDA_GPIO4',.5),('SCL_GPIO5',.5),('ESP_VIN_CONMUTADO',.8),('ETAPA_OUT_VIN',.8),('ETAPA_IN_CONMUTADA',.8),('GND',.8)]]
  routed=route(b,plan,layers=['B.Cu'],vias=0)
  lines=list(routed.human_lines());print('\n'.join(lines),flush=True)
  (HERE/'revision_trazado.txt').write_text('\n'.join(lines))
