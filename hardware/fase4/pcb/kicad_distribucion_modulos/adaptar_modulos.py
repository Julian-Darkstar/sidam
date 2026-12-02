"""Revisión 3: CNC local 1.5/1.5 mm, cables a módulos existentes.

Editar con KiCad IPC sobre la copia inspeccionada de la revisión 2.
No se crean huellas de módulos ficticios ni una nueva alimentación validada.
"""
from pathlib import Path
import json
import helpers_pcb as base
from helpers_pcb import V, text, rect, segment
from cad import kicad_pcb
from kicode import KiCad
from kicode.geometry import Angle
from kicode.board_types import Track, BoardArc
from kicode.proto.board.board_types_pb2 import BoardLayer as L
from kicode.proto.board.board_commands_pb2 import NetlistMatchMode
from kicode.util.units import from_mm

HERE = Path(__file__).resolve().parent
BOARD = HERE / 'SIDAM_portadora_preliminar.kicad_pcb'

# Número de pad = número de terminal usado en la revisión 2, NO orden físico
# de un header. Todos son ojales para cables, con diámetro de cobre 3 mm.
PADS = {
 'R4_ESP_SCL':[('8',0,0)],
 'R4_ESP_CABLES':[('8',0,0),('7',14,6),('6',8,6),('5',2,6)],
 'R4_IMU_CABLES':[('1',12,0),('2',18,0),('3',0,0),('4',6,0),('7',24,0)],
 'R4_BOTON_RESERVA':[('1',0,0),('2',0,6)],
 'R4_PAR_HORIZONTAL':[('1',0,0),('2',6,0)],
 'R4_PAR_VERTICAL':[('1',0,0),('2',0,6)],
 'R4_INTERRUPTOR':[('1',0,0),('2',6,0),('3',12,0),('4',18,0)],
}
PARTS = {
 'J1':('R4_ESP_SCL',(8.5,10.5),0,'ESP GPIO5 SCL POR CABLE'),
 'J2':('R4_ESP_CABLES',(12,4),0,'ESP VIN GND 3V3 GPIO4 POR CABLE'),
 'J3':('R4_IMU_CABLES',(26,28),0,'IMU VCC GND SCL SDA AD0 POR CABLE'),
 'J5':('R4_BOTON_RESERVA',(5,16),0,'BOTON RESERVA AISLADA'),
 'J6':('R4_PAR_HORIZONTAL',(12,28),0,'BATERIA + -'),
 'J7':('R4_PAR_HORIZONTAL',(12,34),0,'TP4056 B+ B-'),
 'J8':('R4_PAR_VERTICAL',(58,14),0,'TP4056 OUT+ OUT-'),
 'J9':('R4_PAR_VERTICAL',(43,13),0,'ETAPA OPCIONAL IN+ GND'),
 'J10':('R4_PAR_VERTICAL',(37,13),0,'ETAPA OPCIONAL OUT+ GND'),
 'J11':('R4_INTERRUPTOR',(25,3),0,'INTERRUPTOR DOS POLOS'),
}
NETS = {
 '3V3':[('J2','6'),('J3','1')],
 'GND':[('J2','7'),('J3','2'),('J3','7'),('J8','2'),('J9','2'),('J10','2')],
 'SCL_GPIO5':[('J1','8'),('J3','3')],
 'SDA_GPIO4':[('J2','5'),('J3','4')],
 'BAT_RAW_PLUS':[('J6','1'),('J7','1')],
 'BAT_RAW_MINUS':[('J6','2'),('J7','2')],
 'PROTECTED_OUT_PLUS':[('J8','1'),('J11','4')],
 'ETAPA_IN_CONMUTADA':[('J11','3'),('J9','1')],
 'ETAPA_OUT_VIN':[('J10','1'),('J11','2')],
 'ESP_VIN_CONMUTADO':[('J11','1'),('J2','8')],
}
ROUTES = [
 ('SCL_GPIO5',1.5,[(8.5,10.5),(26,28)]),
 ('SDA_GPIO4',1.5,[(14,10),(32,28)]),
 ('3V3',1.5,[(20,10),(38,28)]),
 ('GND',1.5,[(26,10),(35,19),(44,28),(50,28)]),
 ('GND',1.5,[(35,19),(37,19),(43,19)]),
 ('GND',1.5,[(58,20),(50,28)]),
 ('BAT_RAW_PLUS',1.5,[(12,28),(12,34)]),
 ('BAT_RAW_MINUS',1.5,[(18,28),(18,34)]),
 ('ESP_VIN_CONMUTADO',1.5,[(12,4),(13,3),(25,3)]),
 ('ETAPA_OUT_VIN',1.5,[(31,3),(37,9),(37,13)]),
 ('ETAPA_IN_CONMUTADA',1.5,[(37,3),(43,9),(43,13)]),
 ('PROTECTED_OUT_PLUS',1.5,[(43,3),(51,11),(55,11),(58,14)]),
]


PADS = {name.replace('R4_', 'R4B_'): pads for name, pads in PADS.items()}
PARTS = {ref: (fp.replace('R4_', 'R4B_'), pos, ang, val) for ref,(fp,pos,ang,val) in PARTS.items()}

def write_library():
    for name, pads in PADS.items():
        lines = [f'(module {name} (layer F.Cu)',
                 ' (descr "SIDAM CNC: ojales para cables, cobre D3, taladro D1; NO header comercial")',
                 ' (attr through_hole)',
                 ' (fp_text reference REF** (at 0 -2) (layer F.SilkS) (effects (font (size 1 1)(thickness .15))))',
                 f' (fp_text value {name} (at 0 2) (layer F.Fab) (effects (font (size 1 1)(thickness .15))))']
        for num, x, y in pads:
            lines.append(f' (pad {num} thru_hole circle (at {x} {y})(size 3 3)(drill 1)(layers *.Cu *.Mask))')
        lines.append(')')
        (HERE / 'SIDAM_Draft.pretty' / f'{name}.kicad_mod').write_text('\n'.join(lines))


if __name__ == '__main__':
    write_library()
    base.HERE, base.BOARD = HERE, BOARD
    base.PARTS, base.NETS, base.ROUTES = PARTS, NETS, ROUTES
    base.netlist()
    spec = json.loads((HERE / 'ESPECIFICACION_CIRCUITO.json').read_text())
    spec.update({
        'scope': 'REV4 distribución por módulos con pistas CNC 1.5/1.5 mm; por cables; NO FABRICAR AUN',
        'fabrication_rules': {'source': 'Comunicación del fabricante local transmitida y aclarada por el usuario, 2026-11-20',
                              'min_track_mm': 1.5, 'min_clearance_mm': 1.5,
                              'copper_edge_mm': 1.5, 'pad_diameter_mm': 3,
                              'pad_drill_mm': 1, 'min_pad_pitch_mm': 5.5,
                              'tool_reported': 'Fresa V 45 grados, punta nominal 0.1 mm; no equivale al diámetro de los agujeros'},
        'pad_local_positions': PADS,
        'board_mm':[62,38,1.6],
        'corner_radius_mm':14,
        'case_reference':{'outer_mm':[70,45,22],'inner_xy_mm':[66,41],'lid_posts_case_centered_xy':[[-30,-17],[30,-17],[30,17],[-30,17]],'lid_post_radius_mm':3,'pcb_centered_mounts_xy':[[-24,-13],[24,-13],[24,13],[-24,13]]},
        'holes_mm':{'diameter':2.4,'centers':[[7,6],[55,6],[55,32],[7,32]]},
        'assumptions': ['Módulos por cables cortos; ya no se montan en filas de 2.54 mm',
                        'USB del ESP previsto hacia la izquierda; acceso y fijación del módulo pendientes de verificar',
                        'J5 aislado, sin GPIO asignado',
                        'AD0 de la IMU por cable al pad J3.7, unido directamente por cobre a GND',
                        'No hay puente J4 ni pistas en cara superior',
                        'J9/J10 abiertos externamente hasta identificar regulador y cerrar alimentación',
                        'No se ha decidido comprar ni montar elevador',
                        'B- separado de OUT- por cobre',
                        'Espesor de 1.6 mm nominal pendiente de material real',
                        'La portadora se atornilla; fijaciones de módulos, antena y cables todavía por verificar'],
        'external_functions': {
            'TP4056': 'J7 a B+/B-, J8 a OUT+/OUT-. Protección y corriente de carga pendientes de verificar.',
            'POWER_STAGE_PENDING': 'J9 entrada y J10 salida a VIN por interruptor; mantener sin cableado externo hasta validación.',
            'SW_RUN': [['J11.1', 'J11.2'], ['J11.3', 'J11.4']],
            'SW_OFF': [],
            'USB_OR_CHARGING': 'Interruptor OFF; conectar solo un USB a la vez. No hay conmutación automática ni uso durante carga validado.',
        },
    })
    (HERE / 'ESPECIFICACION_CIRCUITO.json').write_text(json.dumps(spec, indent=2, ensure_ascii=False))
    with kicad_pcb.edit(BOARD) as b:
        k = KiCad.from_client(b._kicad)
        k.load_all_libraries()
        k.wait_for_libraries()
        b.remove_items(b.get_tracks())
        # J4 no es necesario: GND y AD0 ahora se unen por una pista recta.
        for f in b.get_footprints():
            if f.reference_field.text.value == 'J4':
                b.remove_items([f])
        result = b.import_netlist(str(HERE / 'portadora.net'), match_mode=NetlistMatchMode.NMM_REFERENCE,
                                  delete_extra_footprints=False)
        (HERE / 'revision_importacion.txt').write_text(result.report)
        if result.error_count:
            raise ValueError(result.report)
        fs = {f.reference_field.text.value: f for f in b.get_footprints()}
        for ref, (_, pos, angle, _) in PARTS.items():
            f = fs[ref]
            f.position = V(pos)
            f.orientation = Angle.from_degrees(angle)
            f.reference_field.visible = False
            f.value_field.visible = False
            b.update_items([f])
        b.remove_items(b.get_shapes())
        b.remove_items(b.get_text())
        for ref,pos in [('H1',(7,6)),('H2',(55,6)),('H3',(55,32)),('H4',(7,32))]:
            f=fs[ref];f.position=V(pos);b.update_items([f])
        graphics=[]
        for a,z in [((14,0),(48,0)),((62,14),(62,24)),((48,38),(14,38)),((0,24),(0,14))]:
            graphics.append(segment(a,z,L.BL_Edge_Cuts,.05))
        import math
        q=14-14/math.sqrt(2)
        for a,m,z in [((48,0),(62-q,q),(62,14)),((62,24),(62-q,38-q),(48,38)),((14,38),(q,38-q),(0,24)),((0,14),(q,q),(14,0))]:
            arc=BoardArc();arc.start=V(a);arc.mid=V(m);arc.end=V(z);arc.layer=L.BL_Edge_Cuts;arc.attributes.width=from_mm(.05);graphics.append(arc)
        graphics += rect((3,10),(25,28),L.BL_Dwgs_User) + rect((35,11),(56,27),L.BL_Dwgs_User)
        for label,pos,size in [
            ('ESP32-C3',(15,16),1.1),('<- USB',(15,19),1),('POR CABLE',(15,21.5),.8),
            ('MPU6500 / GY-521',(44.5,23),.9),('5 CABLES',(45,25),.8),
            ('J11 INTERRUPTOR',(34,0.7),.8),('TP4056 OUT',(55.3,10.8),.8),
            ('BATERIA 400mAh',(15,25),.8),('TP4056 B',(15,36.2),.8),
            ('IN',(43,16),.8),('OUT',(37,16),.8),
            ('PULSADOR',(6,24.7),.8),('REV4 / CNC 1.5mm',(40,35.5),1),
            ('VIN',(12,6.5),.8),('SCL',(8.5,13),.8),('SDA',(14,7.5),.8),('3V3',(20,7.5),.8),('GND',(26,7.5),.8)]:
            graphics.append(text(label,pos,size))
        for label,x in [('SCL',26),('SDA',32),('VCC',38),('GND',44),('AD0',50)]:
            graphics.append(text(label,(x,30.8),.8))
        # Agrupación visible en el editor; NO taladros ni cobre ficticios a paso de 2.54 mm.
        graphics += rect((5.8,8),(28,12),L.BL_F_Fab) + rect((23.8,26),(52.2,30),L.BL_F_Fab)
        for a,z in [((23,1),(45,5)),((56,12),(60,22)),((35,11),(39,21)),((41,11),(45,21)),((10,26),(20,30)),((10,32),(20,36)),((3,14),(7,24))]:
            graphics += rect(a,z,L.BL_F_Fab)
        for label,pos in [('+',(12,30.5)),('-', (18,30.5)),('+',(55.6,14)),('GND',(54.5,20)),('+',(37,10.5)),('+',(43,10.5)),('GND',(37,21.5)),('GND',(43,21.5))]:
            graphics.append(text(label,pos,.8))
        graphics.append(text('ELEVADOR 5V OPCIONAL',(40,6.5),.8,L.BL_Dwgs_User))
        graphics.append(text('SuperMini',(15,18),.8,L.BL_Dwgs_User))
        graphics.append(text('RESERVA',(5,26.5),.7,L.BL_Dwgs_User))
        for number,x in enumerate([25,31,37,43],1):
            graphics.append(text(str(number),(x,5.5),.8))
        b.create_items(graphics)
        nets = {n.name: n for n in b.get_nets()}
        tracks = []
        for net, width, pts in ROUTES:
            for a, z in zip(pts, pts[1:]):
                t = Track()
                t.start, t.end = V(a), V(z)
                t.width, t.layer, t.net = from_mm(width), L.BL_B_Cu, nets[net]
                tracks.append(t)
        b.create_items(tracks)
        print('REV4 guardada:', len(b.get_footprints()), 'huellas;', len(b.get_tracks()), 'pistas')

    print('REV4 completa: 62x38, trazado manual 1.5 mm')
