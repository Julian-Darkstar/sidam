"""Plantilla vectorial A4, unidades fisicas en mm; maqueta exterior, no pieza mecanica."""
from pathlib import Path
import hashlib
import json
import sys
from reportlab.pdfgen import canvas
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
pdfmetrics.registerFont(TTFont("SIDAMSans","/usr/share/fonts/liberation-sans-fonts/LiberationSans-Regular.ttf"))
from reportlab.lib.units import mm
from reportlab.lib.pagesizes import A4,letter
from reportlab.lib.colors import HexColor, white
from pypdf import PdfReader
HERE=Path(__file__).resolve().parent
carta='--carta' in sys.argv
revision = 7 if '--rev7' in sys.argv else 6 if '--rev6' in sys.argv else None
paper=letter if carta else A4
format_name = 'Carta' if carta else 'A4'
if revision:
 OUT = HERE / f'revision{revision}' / f'SIDAM_maqueta_papel_REV{revision}_{format_name}_1a1.pdf'
 OUT.parent.mkdir(exist_ok=True)
else:
 OUT = HERE / f'SIDAM_maqueta_papel_{format_name}_1a1.pdf'
c=canvas.Canvas(str(OUT),pagesize=paper)
c.setViewerPreference('PrintScaling', 'None')
if carta:c.translate(0,-12*mm)
c.setTitle('SIDAM - Maqueta de papel a escala 1:1')
def text(x,y,s,size=9,center=False):
 if carta and y<=29:y+=4
 c.setFont('SIDAMSans',size)
 (c.drawCentredString if center else c.drawString)(x*mm,y*mm,s)
def line(x1,y1,x2,y2,fold=False):
 c.setDash(3,2) if fold else c.setDash()
 c.setLineWidth(.6 if fold else .8)
 c.line(x1*mm,y1*mm,x2*mm,y2*mm)

def draw_pcb(x, y, revision):
 directory = HERE.parent / 'pcb' / f'kicad10_rev{revision}'
 geometry = json.loads((directory / 'geometria_impresion.json').read_text())
 board_name = 'SIDAM_portadora_preliminar.kicad_pcb' if revision == 6 else 'SIDAM_REV7.kicad_pcb'
 pcb_hash = hashlib.sha256((directory / board_name).read_bytes()).hexdigest()
 if pcb_hash != geometry['pcb_sha256']:
  raise ValueError('La geometría de impresión corresponde a otra revisión de la PCB.')
 width, height = geometry['board_mm']
 def location(point):
  return ((x + point[0]) * mm, (y + height - point[1]) * mm)
 c.saveState()
 c.setLineCap(1)
 c.setStrokeColor(HexColor('#4676a9'))
 for track in geometry['tracks']:
  c.setLineWidth(track['width'] * mm)
  for start, end in zip(track['points'], track['points'][1:]):
   c.line(*location(start), *location(end))
 for pad in geometry['pads']:
  center = location(pad['at'])
  c.setFillColor(HexColor('#4676a9'))
  c.circle(*center, pad['radius'] * mm, stroke=0, fill=1)
  c.setFillColor(white)
  c.circle(*center, pad['drill'] / 2 * mm, stroke=0, fill=1)
 c.setStrokeColor(HexColor('#74808a'))
 c.setLineWidth(.1 * mm)
 for left, top, right, bottom in geometry.get('assembly_guide_rectangles', []):
  c.rect(*location((left, bottom)), (right-left)*mm, (bottom-top)*mm)
 if bridge := geometry.get('insulated_wire_j4_mm'):
  c.setDash(.8 * mm, .6 * mm)
  c.line(*location(bridge[0]), *location(bridge[1]))
  c.setDash()
 c.setStrokeColor(HexColor('#1a2630'))
 c.setLineWidth(.2 * mm)
 for outline in geometry['outline']:
  edge = c.beginPath()
  edge.moveTo(*location(outline[0]))
  for point in outline[1:]:
   edge.lineTo(*location(point))
  edge.close()
  c.drawPath(edge)
 for hole in geometry['holes']:
  c.circle(*location(hole['at']), hole['diameter'] / 2 * mm)
 c.setFillColor(HexColor('#202a34'))
 for label in geometry['labels']:
  lx, ly = label['at']
  text(x + lx, y + height - ly - .3, label['text'], 2.1, True)
 c.restoreState()
 center = x + width / 2
 text(center, y + height + 4, f'PCB PROPUESTA · REV{revision}', 8, True)
 line(x, y - 4, x + width, y - 4)
 for lx in (x, x + width):
  line(lx, y - 5, lx, y - 3)
 text(center, y - 8, f'{width} mm', 7, True)
 lx = x + width + 4
 line(lx, y, lx, y + height)
 for ly in (y, y + height):
  line(lx - 1, ly, lx + 1, ly)
 c.saveState()
 c.translate((lx + 3) * mm, (y + height / 2) * mm)
 c.rotate(90)
 c.setFont('SIDAMSans', 7)
 c.drawCentredString(0, 0, f'{height} mm')
 c.restoreState()
c.setFillColorRGB(.10,.15,.19)
text(15,280,'SIDAM | Maqueta de papel 1:1',17)
text(15,271,'Caja exterior nominal: 70 x 45 x 22 mm. Hoja '+('Carta.' if carta else 'A4.'),10)
text(15,259,'1. Imprime al 100% / tamaño real. Desactiva "ajustar a página".',9)
text(15,253,'2. Verifica la barra de 100 mm con tu regla antes de cortar.',9)
text(15,247,'3. Corta las líneas continuas; marca y dobla las discontinuas.',9)
text(15,241,'4. Dobla las cuatro paredes hacia arriba; pega las pestañas por dentro.',9)
text(15,235,'5. Coloca la tapa suelta y sujétala con cinta para probar el volumen.',9)
c.setStrokeColorRGB(.1,.15,.19)
# Contorno de la cruz con pestañas rectangulares para los extremos de los laterales.
pts=[(70,128),(140,128),(140,140),(162,140),(162,205),(140,205),(140,217),(70,217),(70,205),(48,205),(48,140),(70,140),(70,128)]
p=c.beginPath();p.moveTo(pts[0][0]*mm,pts[0][1]*mm)
for x,y in pts[1:]:p.lineTo(x*mm,y*mm)
c.drawPath(p)
# Separar las pestañas de las paredes adyacentes.
for x in (70,140):
 for ya,yb in ((140,150),(195,205)):line(x,ya,x,yb)
# Pliegues del fondo y de las cuatro pestañas.
for coords in [(70,150,140,150),(70,195,140,195),(70,150,70,195),(140,150,140,195),
 (48,150,70,150),(48,195,70,195),(140,150,162,150),(140,195,162,195)]:line(*coords,fold=True)
c.setDash()
text(105,177,'FONDO',12,True);text(105,171,'70 x 45 mm',9,True)
text(105,163,'Interior real previsto: 66 x 41 mm',7,True)
text(105,158,'El papel no reproduce paredes de 2 mm.',6.6,True)
text(105,205,'PARED - 22 mm',8,True);text(105,137,'PARED - 22 mm',8,True)
for x in (59,151):
 c.saveState();c.translate(x*mm,172.5*mm);c.rotate(90);c.setFont('SIDAMSans',8);c.drawCentredString(0,0,'PARED - 22 mm');c.restoreState()
 for y in (145,200):text(x,y,'PEGAR',5.5,True)
# Vista interior limitada, no inventar pared real de carton.
c.setStrokeColorRGB(.65,.65,.65);c.setDash(1,2)
c.roundRect(72*mm,152*mm,66*mm,41*mm,6*mm,stroke=1,fill=0)
c.setDash();c.setStrokeColorRGB(.1,.15,.19)
line(70,224,140,224);line(70,222,70,226);line(140,222,140,226);text(105,226,'70 mm',8,True)
# Tapa suelta y tarjeta de referencia de PCB para colocar piezas reales encima.
c.rect(25*mm,70*mm,70*mm,45*mm,stroke=1,fill=0)
text(60,94,'TAPA SUELTA',10,True);text(60,87,'70 x 45 mm',8,True)
if revision:
 draw_pcb(116, 75, revision)
 text(25,61,'PCB de 62 × 38 mm. Patrón de tornillos de 48 × 26 mm. Vista desde componentes a escala 1:1.',8)
 if revision == 6:
  text(25,55,'J4: puente aislado. Para programar por el USB izquierdo se extrae la portadora.',8)
 else:
  text(25,55,'AU-1013 y BTS-09 por cable. Para programar, abrir JP1 y extraer la portadora.',8)
else:
 c.roundRect(120*mm,77*mm,56*mm,32*mm,3*mm,stroke=1,fill=0)
 for x in (124,172):
  for y in (80,106):c.circle(x*mm,y*mm,1.2*mm,stroke=1,fill=0)
 text(148,95,'PCB PROPUESTA',8,True);text(148,89,'56 x 32 mm',8,True)
 text(25,61,'La tarjeta de PCB es solo una referencia de tamaño, no un circuito.',8)
# Control de escala exacto: 100 mm (283.4645669 puntos PDF).
line(20,41,120,41);line(20,38,20,44);line(120,38,120,44)
text(70,46,'CONTROL: esta línea debe medir 100 mm',8,True)
text(15,29,'Caja sin clip: 22 mm. El clip propuesto añade 13 mm: total 35 mm, sin base adhesiva.',8)
text(15,23,'Maqueta rectangular: no reproduce esquinas redondeadas, tolerancias ni resistencia.',8)
text(15,17,'Las pestañas sirven para pegar; no forman parte de las dimensiones de la caja.',8)
c.showPage();c.save()
r=PdfReader(OUT);assert len(r.pages)==1
w,h=map(float,[r.pages[0].mediabox.width,r.pages[0].mediabox.height])
assert abs(w-paper[0])<.01 and abs(h-paper[1])<.01
stream=r.pages[0].get_contents().get_data().decode('latin1')
assert '283.4646' in stream or '340.1575' in stream
print(OUT)
