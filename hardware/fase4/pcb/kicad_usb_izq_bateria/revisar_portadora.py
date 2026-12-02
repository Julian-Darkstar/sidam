from pathlib import Path
import json,hashlib,math,sys
from cad import kicad_pcb
HERE=Path(__file__).resolve().parent
if __name__=='__main__':
 p=Path(sys.argv[1]).resolve() if len(sys.argv)>1 else HERE/'SIDAM_portadora_preliminar.kicad_pcb'
 b=kicad_pcb.read(p)
 spec=json.loads((HERE/'ESPECIFICACION_CIRCUITO.json').read_text())
 checked=[]
 for net,nodes in spec['nets'].items():
  for ref,pin in nodes:
   pad=b.part(ref).pad(pin)
   assert pad.net==net,(ref,pin,pad.net,net)
   checked.append({'reference':ref,'pin':pin,'net':net,'xy_mm':pad.at})
 assert b.part('J2').pad('8').at[0] < b.part('J2').pad('1').at[0], 'USB debe apuntar a la izquierda'
 assert b.part('J6').pad('2').net != b.part('J8').pad('2').net, 'No unir B- con OUT- en cobre'
 assert b.part('J5').pad('1').net in ('',None) and b.part('J5').pad('2').net in ('',None)
 # J4 conecta la tierra de la IMU con la del sistema y AD0 cuando se monta el alambre.
 assert b.part('J4').pad('1').net == b.part('J3').pad('2').net == 'GND_IMU_WIRE'
 assert b.part('J4').pad('2').net == b.part('J3').pad('7').net == b.part('J2').pad('7').net == 'GND'
 assert b.part('J4').pad('1').net != b.part('J4').pad('2').net
 assert all(t.layer=='B.Cu' for t in b.tracks)
 assert all(t.width>=.5-1e-6 for t in b.tracks)
 off=[]
 for t in b.tracks:
  for a,z in zip(t.points,t.points[1:]):
   angle=math.degrees(math.atan2(z[1]-a[1],z[0]-a[0]))%45
   if min(angle,45-angle)>.01:off.append([t.net,a,z])
 assert not off,off
 from dataclasses import asdict
 holes=[asdict(h) for h in b.holes]
 assert len(holes)==4,holes
 for h in holes:assert abs(h['diameter']-2.4)<1e-6,h
 outline=[pt for path in b.outline for pt in path]
 assert abs(max(pt[0] for pt in outline)-min(pt[0] for pt in outline)-56)<1e-5
 assert abs(max(pt[1] for pt in outline)-min(pt[1] for pt in outline)-32)<1e-5
 report={'pcb_sha256':hashlib.sha256(p.read_bytes()).hexdigest(),'verified_net_nodes':checked,'usb_direction':'left','B_minus_not_bridged_to_OUT_minus':True,'J4_wire_required':True,'power_stage':'unverified; keep J9/J10 external connections open','tracks_layer':'B.Cu','tracks_count':len(b.tracks),'min_track_mm':min(t.width for t in b.tracks),'off_45_degree_segments':off,'mounting_holes':holes,'limits':['Huellas y pinout fisico sin verificar','Reglas CNC sin confirmar','Sin esquema para ERC; especificacion explicita y netlist','Pulsador aislado; bateria/TP4056 por cable; etapa de alimentacion pendiente','Ninguna aprobacion de fabricacion']}
 (p.parent/'revision_conexiones.json').write_text(json.dumps(report,indent=2,ensure_ascii=False))
 print(json.dumps(report,ensure_ascii=False)[:1300])
