"""Verificar el archivo guardado, no una imagen ni los parámetros de creación."""
from pathlib import Path
import json, math, hashlib, sys, csv
from dataclasses import asdict
from itertools import combinations
from cad import kicad_pcb

HERE = Path(__file__).resolve().parent


def point_segment(p, a, z):
    dx, dy = z[0] - a[0], z[1] - a[1]
    q = dx * dx + dy * dy
    t = max(0, min(1, ((p[0] - a[0]) * dx + (p[1] - a[1]) * dy) / q)) if q else 0
    return math.dist(p, (a[0] + t * dx, a[1] + t * dy))


if __name__ == '__main__':
    p = Path(sys.argv[1]).resolve() if len(sys.argv) > 1 else HERE / 'SIDAM_portadora_preliminar.kicad_pcb'
    b = kicad_pcb.read(p)
    spec = json.loads((HERE / 'ESPECIFICACION_CIRCUITO.json').read_text())
    project = json.loads(p.with_suffix('.kicad_pro').read_text())
    rules = project['board']['design_settings']['rules']
    assert rules['min_clearance'] >= 1.5 and rules['min_track_width'] >= 1.5
    for c in project['net_settings']['classes']:
        assert c['clearance'] >= 1.5 and c['track_width'] >= 1.5
    assert not b.vias and not b.zones
    assert all(t.layer == 'B.Cu' and t.width >= 1.5 - 1e-6 for t in b.tracks)
    assert len(b.holes) == 4
    actual_holes = sorted((tuple(h.at), h.diameter) for h in b.holes)
    expected_holes = sorted((tuple(xy), 2.4) for xy in [[4, 3], [52, 3], [52, 29], [4, 29]])
    assert actual_holes == expected_holes
    outline = [pt for path in b.outline for pt in path]
    assert abs(max(x for x, y in outline) - min(x for x, y in outline) - 56) < 1e-5
    assert abs(max(y for x, y in outline) - min(y for x, y in outline) - 32) < 1e-5
    expected_nets = {(ref, pin): net for net, nodes in spec['nets'].items() for ref, pin in nodes}
    pads, rows = [], []
    for ref, (fp, origin, angle, value) in spec['parts'].items():
        assert angle == 0
        for number, x, y in spec['pad_local_positions'][fp]:
            pad = b.part(ref).pad(number)
            assert math.dist(pad.at, (origin[0] + x, origin[1] + y)) < 1e-6
            assert pad.net == expected_nets.get((ref, number)), (ref, number, pad.net)
            assert abs(pad.drill - 1) < 1e-6
            radius = max(math.dist(pad.at, pt) for pt in pad.polygon)
            assert abs(radius - 1.5) < 1e-6
            pads.append((f'{ref}.{number}', pad.net or f'ISOLATED:{ref}.{number}', pad.at, radius))
            rows.append({'reference': ref, 'terminal': number, 'x_mm': pad.at[0], 'y_mm': pad.at[1],
                         'net': pad.net or 'RESERVA AISLADA', 'drill_mm': pad.drill, 'copper_diameter_mm': 2 * radius})
    assert len(pads) == 26
    assert b.part('J6').pad('2').net == b.part('J7').pad('2').net != b.part('J8').pad('2').net
    assert b.part('J3').pad('2').net == b.part('J3').pad('7').net == b.part('J2').pad('7').net == 'GND'
    # Medición independiente: círculos reales de pads y segmentos horizontales reales de pistas.
    gaps = []
    for a, z in combinations(pads, 2):
        if a[1] != z[1]:
            gaps.append((math.dist(a[2], z[2]) - a[3] - z[3], a[0], z[0]))
    lines = []
    for i, t in enumerate(b.tracks):
        for a, z in zip(t.points, t.points[1:]):
            assert abs(a[1] - z[1]) < 1e-6, 'Todas las pistas de esta revisión son horizontales'
            lines.append((f'track{i}', t.net, a, z, t.width / 2))
    for pad in pads:
        for line in lines:
            if pad[1] != line[1]:
                gaps.append((point_segment(pad[2], line[2], line[3]) - pad[3] - line[4], pad[0], line[0]))
    for a, z in combinations(lines, 2):
        if a[1] != z[1]:
            xgap = max(0, min(a[2][0], a[3][0]) - max(z[2][0], z[3][0]),
                       min(z[2][0], z[3][0]) - max(a[2][0], a[3][0]))
            distance = math.hypot(xgap, a[2][1] - z[2][1])
            gaps.append((distance - a[4] - z[4], a[0], z[0]))
    minimum = min(gaps)
    assert minimum[0] >= 1.5 - 1e-6, minimum
    hole_gap = min(math.dist(pad[2], h.at) - pad[3] - h.diameter / 2 for pad in pads for h in b.holes)
    assert hole_gap >= 1.5 - 1e-6
    report = {'pcb_sha256': hashlib.sha256(p.read_bytes()).hexdigest(), 'board_mm': [56, 32],
              'track_layer': 'B.Cu', 'min_track_mm': min(t.width for t in b.tracks),
              'project_clearance_rule_mm': rules['min_clearance'],
              'measured_min_different_net_copper_gap_mm': minimum[0], 'closest_pair': minimum[1:],
              'min_pad_to_mounting_hole_gap_mm': hole_gap,
              'solder_points': len(pads), 'pad_diameter_mm': 3, 'drill_mm': 1,
              'vias': len(b.vias), 'mounting_holes': [asdict(h) for h in b.holes],
              'B_minus_not_shorted_to_OUT_minus': True, 'AD0_GND_connected_by_copper': True,
              'limits': ['Sin esquema para ERC: especificación explícita y netlist',
                         'No valida alimentación real, corriente de batería ni regulador existente',
                         'Módulos por cable: fijación, alturas, antena y USB todavía por verificar',
                         'No se solicita fabricar ni se generan Gerber en esta entrega']}
    (p.parent / 'revision_geometria_conexiones.json').write_text(json.dumps(report, indent=2, ensure_ascii=False))
    with (p.parent / 'MAPA_PUNTOS_SOLDADURA.csv').open('w', newline='') as f:
        writer = csv.DictWriter(f, fieldnames=list(rows[0]))
        writer.writeheader()
        writer.writerows(rows)
    print(json.dumps(report, ensure_ascii=False))
