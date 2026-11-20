"""Correccion de la revision preliminar propia; conserva contorno, huellas y conexiones."""
from crear_portadora import *
from kicode.board_types import BoardCircle
if __name__=='__main__':
 with kicad_pcb.edit(BOARD) as b:
  fs=b.get_footprints()
  for f in fs:f.reference_field.visible=False;f.value_field.visible=False
  b.update_items(fs)
  # Solo estos dibujos propios del borrador; no se alteran las huellas de biblioteca.
  b.remove_items([s for s in b.get_shapes() if s.layer!=L.BL_Edge_Cuts])
  b.remove_items(b.get_text())
  graphics=rect((4,7),(26,25),L.BL_F_Fab)+rect((32,8),(52,24),L.BL_F_Fab)
  graphics += [text('ESP32-C3',(15,15),1.1),text('USB ->',(15,17.5),.8),text('IMU 8 PINES',(42,13),.9),text('SIDAM - BORRADOR',(28,3.5),1),text('SIN BATERIA / NO FABRICAR',(28,30.5),.8),text('J5 BOTON PEND.',(45,3.5),.8),text('J1 ESP SUP.',(15,5.5),.8),text('J2 ESP INF.',(12,26.5),.8),text('J3',(42,18.5),.8),text('J4 PUENTE',(42,26.8),.8)]
  for x,y in [(4,3),(52,3),(52,29),(4,29)]:
   circ=BoardCircle();circ.center=V((x,y));circ.radius_point=V((x+1.2,y));circ.layer=L.BL_Dwgs_User;circ.attributes.width=from_mm(.1);graphics.append(circ)
  # Indicacion de antena: marca mecanica; no certifica el comportamiento RF.
  graphics+=rect((4,7),(9,25),L.BL_Dwgs_User)
  b.create_items(graphics)
  old=[t for t in b.get_tracks() if t.net.name=='GND'];b.remove_items(old)
  nets={n.name:n for n in b.get_nets()}
  for name,width,points in ROUTES:
   if name!='GND':continue
   new=[]
   for a,bb in zip(points,points[1:]):
    t=Track();t.start=V(a);t.end=V(bb);t.width=from_mm(width);t.layer=L.BL_B_Cu;t.net=nets[name];new.append(t)
   b.create_items(new)
