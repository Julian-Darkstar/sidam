"""Plantillas físicas en mm, a partir de la geometría PCB guardada y medidas CAD.
No se escala una captura de pantalla. Cada formato mantiene las mismas longitudes.
"""
from pathlib import Path
import json, math, re
from reportlab.pdfgen import canvas
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.lib.units import mm
from reportlab.lib.pagesizes import A4, letter
from reportlab.lib.colors import HexColor, white
from pypdf import PdfReader

HERE = Path(__file__).resolve().parent
GEOMETRY = HERE.parents[1] / 'pcb/kicad10_distribucion_modulos/geometria_impresion.json'
G = json.loads(GEOMETRY.read_text())
pdfmetrics.registerFont(TTFont('SIDAM', '/usr/share/fonts/liberation-sans-fonts/LiberationSans-Regular.ttf'))
pdfmetrics.registerFont(TTFont('SIDAMBold', '/usr/share/fonts/liberation-sans-fonts/LiberationSans-Bold.ttf'))
INK = HexColor('#202a34')
BLUE = HexColor('#426f9d')
GREY = HexColor('#989fa6')
RED = HexColor('#9b4343')


class Sheet:
    def __init__(self, path, size):
        self.c = canvas.Canvas(str(path), pagesize=size)
        self.c.setTitle('SIDAM - PCB y carcasa a escala 1:1 - revisión 4')
        self.c.setAuthor('Proyecto SIDAM')
        self.c.setViewerPreference('PrintScaling', 'None')
        self.w, self.h = size[0] / mm, size[1] / mm

    def text(self, x, y, value, size=8, bold=False, center=False, color=INK):
        c = self.c
        c.setFillColor(color)
        c.setFont('SIDAMBold' if bold else 'SIDAM', size)
        fn = c.drawCentredString if center else c.drawString
        fn(x * mm, (self.h - y) * mm, value)

    def line(self, x1, y1, x2, y2, width=.2, color=INK, dash=False):
        c = self.c
        c.setStrokeColor(color)
        c.setLineWidth(width * mm)
        c.setDash(1.5 * mm, 1 * mm) if dash else c.setDash()
        c.line(x1 * mm, (self.h - y1) * mm, x2 * mm, (self.h - y2) * mm)
        c.setDash()

    def rect(self, x, y, w, h, r=0, color=INK, dash=False, fill=None, width=.2):
        c = self.c
        c.setLineWidth(width * mm)
        c.setStrokeColor(color)
        c.setDash(1.5 * mm, 1 * mm) if dash else c.setDash()
        if fill:
            c.setFillColor(fill)
        if r:
            c.roundRect(x * mm, (self.h - y - h) * mm, w * mm, h * mm, r * mm, stroke=1, fill=bool(fill))
        else:
            c.rect(x * mm, (self.h - y - h) * mm, w * mm, h * mm, stroke=1, fill=bool(fill))
        c.setDash()

    def circle(self, x, y, r, color=INK, fill=None, width=.2, dash=False):
        c = self.c
        c.setLineWidth(width * mm)
        c.setStrokeColor(color)
        c.setDash(1 * mm, .7 * mm) if dash else c.setDash()
        if fill:
            c.setFillColor(fill)
        c.circle(x * mm, (self.h - y) * mm, r * mm, stroke=1, fill=bool(fill))
        c.setDash()

    def path(self, points, color=INK, width=.25, close=False):
        c = self.c
        p = c.beginPath()
        p.moveTo(points[0][0] * mm, (self.h - points[0][1]) * mm)
        for x, y in points[1:]:
            p.lineTo(x * mm, (self.h - y) * mm)
        if close:
            p.close()
        c.setLineWidth(width * mm)
        c.setStrokeColor(color)
        c.drawPath(p, stroke=1, fill=0)

    def dimension(self, x, y, length, label):
        self.line(x, y, x + length, y, .15)
        self.line(x, y - 1, x, y + 1, .15)
        self.line(x + length, y - 1, x + length, y + 1, .15)
        self.text(x + length / 2, y + 3.5, label, 7, center=True)

    def header(self, title, subtitle, page):
        self.text(15, 16, title, 15, bold=True)
        self.text(15, 23, subtitle, 9)
        self.text(15, 32, 'IMPRIMIR AL 100% / TAMANO REAL. Desactivar "ajustar a página".', 9, bold=True)
        self.text(15, 38, 'Antes de recortar, comprobar con regla que la barra inferior mida 100 mm.', 8)
        self.page = page

    def footer(self):
        y = self.h - 20
        self.line(25, y, 125, y, .25)
        self.line(25, y - 1.5, 25, y + 1.5)
        self.line(125, y - 1.5, 125, y + 1.5)
        self.text(75, y - 3, 'CONTROL DE ESCALA: 100 mm', 8, center=True, bold=True)
        self.text(15, self.h - 9, 'SIDAM - Revisión 4 - Plantillas de comprobación, no aprobación de fabricación.', 7)
        self.text(self.w - 18, self.h - 9, f'{self.page}/3', 7)
        self.c.showPage()

    def pcb(self, x, y, copper=True, labels=True):
        if copper:
            for track in G['tracks']:
                for a, z in zip(track['points'], track['points'][1:]):
                    self.line(x + a[0], y + a[1], x + z[0], y + z[1], track['width'], BLUE)
            for pad in G['pads']:
                xx, yy = x + pad['at'][0], y + pad['at'][1]
                self.circle(xx, yy, pad['radius'], BLUE, BLUE, .05)
                self.circle(xx, yy, pad['drill'] / 2, INK, white, .1)
        for poly in G['outline']:
            self.path([(x + a, y + b) for a, b in poly], color=INK, width=.2, close=True)
        for hole in G['holes']:
            self.circle(x + hole['at'][0], y + hole['at'][1], hole['diameter'] / 2)
        if copper and labels:
            for label in G['labels']:
                if label['layer'] == 'F.SilkS':
                    xx, yy = label['at']
                    self.text(x + xx, y + yy + .25, label['text'], 2.4, center=True)
        if not copper and labels:
            self.text(x + 31, y + 17, 'PCB SIDAM', 8, center=True, bold=True)
            self.text(x + 31, y + 22, '62 x 38 mm - esquinas R14', 6.8, center=True)

    def case_plan(self, x, y, pcb=False, cover=False):
        self.rect(x, y, 70, 45, 8)
        if cover:
            for xx in (5, 65):
                for yy in (5.5, 39.5):
                    self.circle(x + xx, y + yy, 1.2)
            return
        self.rect(x + 2, y + 2, 66, 41, 6, GREY, dash=True)
        for xx in (5, 65):
            for yy in (5.5, 39.5):
                self.circle(x + xx, y + yy, 3, RED, dash=True)
        for xx in (11, 59):
            for yy in (9.5, 35.5):
                self.circle(x + xx, y + yy, 2.3, GREY)
                self.circle(x + xx, y + yy, .8, GREY)
        if pcb:
            for poly in G['outline']:
                self.path([(x + 4 + a, y + 3.5 + b) for a, b in poly], BLUE, .25, close=True)
            for hole in G['holes']:
                self.circle(x + 4 + hole['at'][0], y + 3.5 + hole['at'][1], 1.2, BLUE)


def page_pcb(s):
    s.header('SIDAM | PCB y carcasa a escala 1:1', 'PCB: 62 x 38 mm. Carcasa exterior: 70 x 45 x 22 mm.', 1)
    s.text(15, 47, 'PCB vista desde arriba: cobre inferior representado sin espejar. No usar este PDF como Gerber.', 7.5)
    x, y = 74, 73
    s.pcb(x, y)
    # Nombres legibles fuera de la placa; las líneas finas son referencias, no pistas.
    s.text(15, 69, 'ESP32-C3 SuperMini', 8.5, bold=True)
    s.text(15, 74, 'USB previsto hacia la izquierda', 7)
    s.line(64, 75, x + 16, y + 16, .12, GREY)
    s.text(78, 59, 'Interruptor de alimentación', 8, bold=True)
    s.text(78, 64, 'Dos polos, por cable', 7)
    s.line(105, 66, x + 34, y + 3, .12, GREY)
    s.text(148, 67, 'Cargador TP4056', 8, bold=True)
    s.text(148, 72, 'B+/B- y OUT+/OUT-', 7)
    s.line(145, 74, x + 58, y + 14, .12, GREY)
    s.text(148, 84, 'Elevador a 5 V', 8, bold=True)
    s.text(148, 89, 'Opcional; modelo pendiente', 7)
    s.line(145, 88, x + 40, y + 13, .12, GREY)
    s.text(148, 104, 'Sensor MPU6500', 8, bold=True)
    s.text(148, 109, 'Módulo GY-521 / MPU6050', 7)
    s.line(145, 104, x + 46, y + 23, .12, GREY)
    s.text(15, 93, 'Pulsador de cancelación', 8, bold=True)
    s.text(15, 98, 'Reserva aislada; sin GPIO', 7)
    s.line(63, 96, x + 5, y + 22, .12, GREY)
    s.text(15, 115, 'Batería LiPo de 400 mAh', 8, bold=True)
    s.text(15, 120, '30 x 20 x 7 mm aproximados', 7)
    s.line(65, 114, x + 15, y + 28, .12, GREY)
    s.dimension(x, 118, 62, '62 mm')
    s.line(140, y, 140, y + 38, .15)
    s.line(139, y, 141, y, .15)
    s.line(139, y + 38, 141, y + 38, .15)
    s.text(142, 96, '38 mm', 7)
    s.text(15, 134, 'Conexiones por cables cortos: no insertar las filas de 2.54 mm de los módulos.', 8, bold=True)
    s.text(15, 140, 'Pistas: 1.5 mm. Separación entre conexiones distintas: al menos 1.99 mm. Una cara de cobre.', 8)
    s.text(15, 146, 'Taladros: 1 mm para cables y 2.4 mm para fijar la PCB. Patrón entre tornillos: 48 x 26 mm.', 8)
    s.text(15, 152, 'El pulsador y la alimentación siguen pendientes; no conectar batería ni puentear la etapa opcional.', 7.5)
    s.text(15, 170, 'Comprobación en planta dentro de la carcasa', 11, bold=True)
    s.case_plan(70, 183, pcb=True)
    s.dimension(70, 234, 70, '70 mm exteriores')
    s.text(15, 190, 'Azul: contorno de PCB.', 7)
    s.text(15, 196, 'Gris: interior y soportes.', 7)
    s.text(15, 202, 'Rojo discontinuo:', 7)
    s.text(15, 207, 'postes de tapa, radio 3 mm.', 7)
    s.text(148, 191, 'Holgura nominal en esquinas:', 7)
    s.text(148, 196, 'aprox. 0.69 mm a los postes.', 7)
    s.text(148, 203, 'Interior nominal: 66 x 41 mm.', 7)
    s.text(148, 210, 'Este dibujo comprueba la planta;', 7)
    s.text(148, 215, 'no valida alturas, cables ni USB.', 7)
    s.footer()


def page_case(s):
    s.header('SIDAM | Vistas de la carcasa 1:1', 'Medidas del estudio de carcasa existente; puertos y fijaciones de módulos por cerrar.', 2)
    s.text(25, 57, 'Tapa: 70 x 45 mm', 9, bold=True)
    s.case_plan(25, 65, cover=True)
    s.dimension(25, 115, 70, '70 mm')
    s.text(120, 57, 'Interior nominal: 66 x 41 mm', 9, bold=True)
    s.case_plan(120, 65)
    s.text(120, 115, 'Postes de tapa y de PCB independientes.', 7)
    s.text(25, 128, 'Perfil largo: 70 x 22 mm', 9, bold=True)
    s.rect(25, 135, 70, 22)
    s.line(25, 137, 95, 137, .15, GREY)
    s.text(60, 146, 'Cuerpo 20 mm + tapa 2 mm', 7, center=True)
    s.text(130, 128, 'Perfil corto: 45 x 22 mm', 9, bold=True)
    s.rect(130, 135, 45, 22)
    s.line(130, 137, 175, 137, .15, GREY)
    s.text(152.5, 146, '22 mm en total', 7, center=True)
    s.text(25, 172, 'Volumen con clip (referencia)', 9, bold=True)
    s.rect(25, 179, 70, 22)
    s.rect(42, 201, 37, 13, color=GREY, dash=True)
    s.text(60, 191, 'Carcasa', 8, center=True)
    s.text(60.5, 209, 'Clip: +13 mm', 7, center=True)
    s.text(25, 221, 'Total nominal: 35 mm, sin base adhesiva.', 7)
    s.text(25, 226, 'Envolvente del clip; no es una plantilla de enganche.', 6.5)
    # Tarjetas nominales para comparar con los módulos reales, no huellas de soldadura.
    cards = [(120, 179, 30, 20, 'Batería 400 mAh', '30 x 20 x 7 mm aprox.'),
             (162, 179, 28, 18, 'TP4056', '28 x 18 mm aprox.'),
             (120, 216, 22, 18, 'ESP32-C3 SuperMini', '22 x 18 mm nominales'),
             (162, 216, 20, 16, 'Sensor MPU6500', '20 x 16 mm nominales')]
    for x, y, w, h, name, measure in cards:
        s.rect(x, y, w, h, color=GREY)
        s.text(x, y + h + 4, name, 6.8, bold=True)
        s.text(x, y + h + 8, measure, 6.4)
    s.footer()


def page_fold(s):
    s.header('SIDAM | Maqueta de papel para doblar', 'Volumen exterior nominal: 70 x 45 x 22 mm. Sin clip ni espesor real de paredes.', 3)
    s.text(15, 46, 'Negro continuo: cortar. Discontinuo: doblar. Gris y azul: referencias, no cortar.', 8)
    s.text(15, 52, 'Doblar las paredes hacia arriba, pegar las pestañas por dentro y sujetar la tapa con cinta.', 8)
    # Desarrollo de la caja: fondo 70 x 45 y cuatro paredes de 22 mm.
    points = [(70, 68), (140, 68), (140, 80), (162, 80), (162, 145), (140, 145),
              (140, 157), (70, 157), (70, 145), (48, 145), (48, 80), (70, 80)]
    s.path(points, close=True)
    for x in (70, 140):
        for a, b in ((80, 90), (135, 145)):
            s.line(x, a, x, b)
    for a, b, z, w in [(70,90,140,90),(70,135,140,135),(70,90,70,135),(140,90,140,135),
                       (48,90,70,90),(48,135,70,135),(140,90,162,90),(140,135,162,135)]:
        s.line(a,b,z,w,dash=True)
    s.rect(72, 92, 66, 41, 6, GREY, dash=True)
    for poly in G['outline']:
        s.path([(74 + x, 93.5 + y) for x, y in poly], BLUE, .15, close=True)
    for hole in G['holes']:
        s.circle(74 + hole['at'][0], 93.5 + hole['at'][1], 1.2, GREY, width=.1)
    for xx in (75, 135):
        for yy in (95.5, 129.5):
            s.circle(xx, yy, 3, RED, width=.12, dash=True)
    s.text(105, 109, 'FONDO: 70 x 45 mm', 10, center=True, bold=True)
    s.text(105, 115, 'Interior nominal: 66 x 41 mm', 7.5, center=True)
    s.text(105, 121, 'Referencia PCB: 62 x 38 mm', 7, center=True, color=BLUE)
    s.text(105, 81, 'PARED - 22 mm', 8, center=True)
    s.text(105, 148, 'PARED - 22 mm', 8, center=True)
    for x in (59, 151):
        s.c.saveState()
        s.c.translate(x * mm, (s.h - 112.5) * mm)
        s.c.rotate(90)
        s.c.setFillColor(INK)
        s.c.setFont('SIDAM', 8)
        s.c.drawCentredString(0, 0, 'PARED - 22 mm')
        s.c.restoreState()
        for y in (86, 141):
            s.text(x, y, 'PEGAR', 6, center=True)
    s.text(25, 175, 'Tapa suelta: recortar', 9, bold=True)
    s.rect(25, 181, 70, 45)
    s.text(60, 202, 'TAPA: 70 x 45 mm', 9, center=True, bold=True)
    s.text(60, 208, 'Esquinas rectas solo para la maqueta', 6.8, center=True)
    s.text(120, 175, 'Tarjeta de PCB: recortar', 9, bold=True)
    s.pcb(120, 184, copper=False)
    s.text(15, 237, 'La maqueta comprueba volumen exterior. El papel no reproduce paredes de 2 mm ni resistencia.', 7.5)
    s.text(15, 243, 'Comparar los componentes reales y dejar espacio para cables y soldaduras antes de fabricar.', 7.5)
    s.footer()


def validate(path, size):
    r = PdfReader(path)
    assert len(r.pages) == 3
    assert r.trailer['/Root']['/ViewerPreferences']['/PrintScaling'] == '/None'
    pages = []
    for i, page in enumerate(r.pages):
        assert abs(float(page.mediabox.width) - size[0]) < .01
        assert abs(float(page.mediabox.height) - size[1]) < .01
        data = page.get_contents().get_data().decode('latin1')
        lines = re.findall(r'([\d.]+) ([\d.]+) m ([\d.]+) ([\d.]+) l', data)
        controls = [(float(a),float(b),float(c),float(d)) for a,b,c,d in lines
                    if abs(float(b)-float(d)) < 1e-4 and abs(abs(float(c)-float(a))/mm-100) < .001]
        assert len(controls) == 1, (i, controls)
        pages.append({'page': i+1, 'calibration_line_mm': abs(controls[0][2]-controls[0][0])/mm})
    text = r.pages[0].extract_text()
    for name in ['ESP32-C3 SuperMini', 'MPU6500', 'TP4056', 'Batería', 'Interruptor', 'Pulsador', 'Elevador']:
        assert name in text, name
    return {'file':path.name,'page_count':3,'page_points':list(size),'print_scaling':'None',
            'pcb_source_sha256':G['pcb_sha256'],'pcb_mm':[62,38],'case_outer_mm':[70,45,22],
            'pages':pages,'geometry_source':str(GEOMETRY.resolve())}


if __name__ == '__main__':
    reports = []
    for name, size in [('A4', A4), ('Carta', letter)]:
        out = HERE / f'SIDAM_PCB_carcasa_revision4_{name}_1a1.pdf'
        s = Sheet(out, size)
        page_pcb(s)
        page_case(s)
        page_fold(s)
        s.c.save()
        reports.append(validate(out, size))
        print(out)
    (HERE/'verificacion_escala.json').write_text(json.dumps(reports,indent=2,ensure_ascii=False))
