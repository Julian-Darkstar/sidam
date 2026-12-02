"""PCB 2D preliminar: USB existente, I2C y AD0 a GND por puente.
Usar cad run. Proyecto propio de estudio, NO archivos de fabricacion.
Huella de filas nominal; confirmar separacion, pines y capacidades CNC.
"""
from pathlib import Path
import json,xml.etree.ElementTree as ET,uuid,math
from cad import kicad_pcb
from kicode import KiCad
from kicode.geometry import Vector2,Angle
from kicode.board_types import Track,BoardSegment,BoardArc,BoardText
from kicode.proto.board.board_types_pb2 import BoardLayer as L
from kicode.proto.board.board_commands_pb2 import NetlistMatchMode
from kicode.util.units import from_mm
HERE=Path(__file__).resolve().parent
BOARD=HERE/'SIDAM_portadora_preliminar.kicad_pcb'
PARTS={
 'J1':('Header_1x08',(6.11,8.38),90,'ESP fila superior'),
 'J2':('Header_1x08',(6.11,23.62),90,'ESP fila inferior'),
 'J3':('Header_1x08',(33.11,22),90,'IMU 8 pines'),
 'J4':('Wire_Link_12p7',(35.65,25),0,'PUENTE GND-AD0'),
 'J5':('Header_1x02',(44,6),90,'BOTON RESERVA'),
}
NETS={
 '3V3':[('J2','6'),('J3','1')],
 'GND':[('J2','7'),('J3','2'),('J4','1')],
 'SCL_GPIO5':[('J1','8'),('J3','3')],
 'SDA_GPIO4':[('J2','5'),('J3','4')],
 'AD0_GND_JUMPER':[('J3','7'),('J4','2')],
}
ROUTES=[
 ('3V3',.8,[(18.81,23.62),(18.81,26),(29.11,26),(33.11,22)]),
 ('SDA_GPIO4',.5,[(16.27,23.62),(16.27,28.2),(39,28.2),(40.73,26.47),(40.73,22)]),
 ('SCL_GPIO5',.5,[(23.89,8.38),(26,10.49),(26,16),(32.19,16),(38.19,22)]),
 ('GND',.8,[(21.35,23.62),(21.35,21),(23.85,18.5),(33.15,18.5),(35.65,21),(35.65,25)]),
 ('AD0_GND_JUMPER',.5,[(48.35,22),(48.35,25)]),
]
def V(p):return Vector2.from_xy_mm(*p)
def netlist():
 root=ET.Element('export',version='E');design=ET.SubElement(root,'design')
 ET.SubElement(design,'source').text='ESPECIFICACION_CIRCUITO.json'
 ET.SubElement(design,'tool').text='SIDAM - especificacion preliminar explicita'
 comps=ET.SubElement(root,'components')
 for ref,(fp,pos,ang,value) in PARTS.items():
  c=ET.SubElement(comps,'comp',ref=ref);ET.SubElement(c,'value').text=value
  ET.SubElement(c,'footprint').text='SIDAM_Draft:'+fp
  ET.SubElement(c,'libsource',lib='Connector_Generic',part='Conn_01x08' if fp=='Header_1x08' else 'Conn_01x02',description='Huellas nominales de estudio')
  ET.SubElement(c,'sheetpath',names='/',tstamps='/')
  ET.SubElement(c,'tstamps').text=str(uuid.uuid5(uuid.NAMESPACE_URL,'sidam-draft-'+ref))
 nets=ET.SubElement(root,'nets')
 for i,(name,nodes) in enumerate(NETS.items(),1):
  net=ET.SubElement(nets,'net',code=str(i),name=name)
  for ref,pin in nodes:ET.SubElement(net,'node',ref=ref,pin=pin)
 ET.ElementTree(root).write(HERE/'portadora.xml',encoding='utf-8',xml_declaration=True)
 q=json.dumps
 content='(export (version "E") (design (source "ESPECIFICACION_CIRCUITO.json") (date "2026-11-20") (tool "SIDAM")) (components '
 for ref,(fp,pos,ang,value) in PARTS.items():
  content += '(comp (ref '+q(ref)+')(value '+q(value)+')(footprint '+q('SIDAM_Draft:'+fp)+')(sheetpath(names "/")(tstamps "/"))(tstamps '+q(str(uuid.uuid5(uuid.NAMESPACE_URL,'sidam-draft-'+ref)))+'))'
 content+=') (nets '
 for i,(name,nodes) in enumerate(NETS.items(),1):
  content+='(net (code '+q(str(i))+')(name '+q(name)+')'
  for ref,pin in nodes: content+='(node(ref '+q(ref)+')(pin '+q(pin)+')(pintype "passive"))'
  content+=')'
 content+='))'
 (HERE/'portadora.net').write_text(content)

 (HERE/'ESPECIFICACION_CIRCUITO.json').write_text(json.dumps({'scope':'BORRADOR USB + I2C; NO FABRICAR; bateria y boton no definidos','parts':PARTS,'nets':NETS,'routes':ROUTES,'copper_tracks_layer':'B.Cu','board_mm':[56,32,1.6],'holes_mm':{'diameter':2.4,'centers':[[4,3],[52,3],[52,29],[4,29]]},'assumptions':['Paso 2.54 mm','Separacion filas ESP15.24 mm','Pinout de la imagen del usuario; verificar continuidad real','Sin huella definitiva de TP4056 ni regulador','J5 aislado, reserva sin GPIO asignado','J4 se monta con alambre en la cara de componentes']},indent=2))
def segment(a,b,layer=L.BL_F_SilkS,width=.15):
 s=BoardSegment();s.start=V(a);s.end=V(b);s.layer=layer;s.attributes.width=from_mm(width);return s
def rect(a,b,layer=L.BL_F_SilkS):
 x,y=a;xx,yy=b
 return [segment(u,v,layer) for u,v in [((x,y),(xx,y)),((xx,y),(xx,yy)),((xx,yy),(x,yy)),((x,yy),(x,y))]]
def text(value,pos,size=.8,layer=L.BL_F_SilkS):
 t=BoardText();t.value=value;t.position=V(pos);t.layer=layer;t.attributes.size=V((size,size));t.attributes.stroke_width=from_mm(.12);return t
