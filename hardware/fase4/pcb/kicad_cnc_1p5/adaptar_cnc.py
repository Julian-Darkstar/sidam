"""Revisión 3: CNC local 1.5/1.5 mm, cables a módulos existentes.

Editar con KiCad IPC sobre la copia inspeccionada de la revisión 2.
No se crean huellas de módulos ficticios ni una nueva alimentación validada.
"""
from pathlib import Path
import json
import helpers_pcb as base
from helpers_pcb import V, text, rect
from cad import kicad_pcb
from kicode import KiCad
from kicode.geometry import Angle
from kicode.board_types import Track
from kicode.proto.board.board_types_pb2 import BoardLayer as L
from kicode.proto.board.board_commands_pb2 import NetlistMatchMode
from kicode.util.units import from_mm

HERE = Path(__file__).resolve().parent
BOARD = HERE / 'SIDAM_portadora_preliminar.kicad_pcb'

# Número de pad = número de terminal usado en la revisión 2, NO orden físico
# de un header. Todos son ojales para cables, con diámetro de cobre 3 mm.
PADS = {
    'ESP_SCL': [('8', 0, 0)],
    'ESP_CABLES': [('6', 0, 0), ('7', 0, 5), ('5', 0, 15), ('8', 0, 20)],
    'IMU_CABLES': [('1', 0, 0), ('2', 0, 5), ('3', 0, 10), ('4', 0, 15), ('7', 5, 5)],
    'BOTON_RESERVA': [('1', 0, 0), ('2', 0, 5)],
    'PAR_VERTICAL': [('1', 0, 0), ('2', 0, 5)],
    'TP_OUT': [('1', 0, 0), ('2', 0, -5)],
    'ETAPA_IN': [('1', 0, 0), ('2', -5, -10)],
    'ETAPA_OUT': [('1', 0, 0), ('2', -10, -15)],
    'INTERRUPTOR': [('1', 0, 0), ('2', 5, 0), ('3', 5, -5), ('4', 5, -10)],
}
PARTS = {
    'J1': ('ESP_SCL', (9, 18), 0, 'CABLE ESP GPIO5'),
    'J2': ('ESP_CABLES', (9, 8), 0, 'CABLES ESP 3V3 GND GPIO4 VIN'),
    'J3': ('IMU_CABLES', (27, 8), 0, 'CABLES IMU VCC GND SCL SDA AD0'),
    'J5': ('BOTON_RESERVA', (4, 18), 0, 'RESERVA AISLADA BOTON'),
    'J6': ('PAR_VERTICAL', (37, 3), 0, 'BATERIA + -'),
    'J7': ('PAR_VERTICAL', (47, 3), 0, 'TP4056 B+ B-'),
    'J8': ('TP_OUT', (47, 18), 0, 'TP4056 OUT+ OUT-'),
    'J9': ('ETAPA_IN', (47, 23), 0, 'ETAPA OPCIONAL IN+ GND'),
    'J10': ('ETAPA_OUT', (47, 28), 0, 'ETAPA OPCIONAL OUT+ GND'),
    'J11': ('INTERRUPTOR', (32, 28), 0, 'CABLES INTERRUPTOR DOS POLOS'),
}
NETS = {
    '3V3': [('J2', '6'), ('J3', '1')],
    'GND': [('J2', '7'), ('J3', '2'), ('J3', '7'), ('J10', '2'), ('J9', '2'), ('J8', '2')],
    'SCL_GPIO5': [('J1', '8'), ('J3', '3')],
    'SDA_GPIO4': [('J2', '5'), ('J3', '4')],
    'BAT_RAW_PLUS': [('J6', '1'), ('J7', '1')],
    'BAT_RAW_MINUS': [('J6', '2'), ('J7', '2')],
    'PROTECTED_OUT_PLUS': [('J8', '1'), ('J11', '4')],
    'ETAPA_IN_CONMUTADA': [('J11', '3'), ('J9', '1')],
    'ETAPA_OUT_VIN': [('J10', '1'), ('J11', '2')],
    'ESP_VIN_CONMUTADO': [('J2', '8'), ('J11', '1')],
}
ROUTES = [
    ('3V3', 1.5, [(9, 8), (27, 8)]),
    ('GND', 1.5, [(9, 13), (27, 13), (32, 13), (37, 13), (42, 13), (47, 13)]),
    ('SCL_GPIO5', 1.5, [(9, 18), (27, 18)]),
    ('SDA_GPIO4', 1.5, [(9, 23), (27, 23)]),
    ('BAT_RAW_PLUS', 1.5, [(37, 3), (47, 3)]),
    ('BAT_RAW_MINUS', 1.5, [(37, 8), (47, 8)]),
    ('PROTECTED_OUT_PLUS', 1.5, [(37, 18), (47, 18)]),
    ('ETAPA_IN_CONMUTADA', 1.5, [(37, 23), (47, 23)]),
    ('ETAPA_OUT_VIN', 1.5, [(37, 28), (47, 28)]),
    ('ESP_VIN_CONMUTADO', 1.5, [(9, 28), (32, 28)]),
]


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
        'scope': 'REV3 CNC 1.5/1.5 mm; portadora por cables; alimentación sin validar; NO FABRICAR AUN',
        'fabrication_rules': {'source': 'Comunicación del fabricante local transmitida y aclarada por el usuario, 2026-11-20',
                              'min_track_mm': 1.5, 'min_clearance_mm': 1.5,
                              'copper_edge_mm': 1.5, 'pad_diameter_mm': 3,
                              'pad_drill_mm': 1, 'min_pad_pitch_mm': 5,
                              'tool_reported': 'Fresa V 45 grados, punta nominal 0.1 mm; no equivale al diámetro de los agujeros'},
        'pad_local_positions': PADS,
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
        b.remove_items([s for s in b.get_shapes() if s.layer != L.BL_Edge_Cuts])
        b.remove_items(b.get_text())
        graphics = []
        for label, x, y in [('3V3', 18, 6), ('GND / AD0', 18, 11),
                            ('SCL / GPIO5', 18, 16), ('SDA / GPIO4', 18, 21),
                            ('VIN / SW', 18, 26), ('BAT+', 42, 1), ('BAT-', 42, 6),
                            ('OUT+ / SW', 42, 16), ('SW / IN+', 42, 21), ('OUT / SW', 42, 26),
                            ('RES.', 4, 15.5), ('AD0', 32, 11)]:
            graphics.append(text(label, (x, y), .8))
        graphics += [text('REV3 CNC 1.5mm', (27, 30.6), .8),
                     text('ESP POR CABLE / USB <-', (13, -2), 1, L.BL_Dwgs_User),
                     text('BAT / TP4056 / SW', (42, -2), 1, L.BL_Dwgs_User)]
        # Solo referencia nominal de posición de los módulos, sin huella de montaje inventada.
        graphics += rect((0, 7), (22, 25), L.BL_Dwgs_User)
        graphics += rect((32, 8), (52, 24), L.BL_Dwgs_User)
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
        print('REV3 guardada:', len(b.get_footprints()), 'huellas;', len(b.get_tracks()), 'pistas')
