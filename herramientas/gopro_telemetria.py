#!/usr/bin/env python3
"""Extrae la telemetria GPMF de videos GoPro (acelerometro, giroscopio, GPS) a CSV.

Uso: gopro_telemetria.py salida.csv capitulo1.MP4 [capitulo2.MP4 ...]

Los capitulos se encadenan en el orden dado: la columna t_video_s es el tiempo
en el video unido. Cada paquete GPMF cubre ~1 s; sus muestras se reparten
uniformemente en la duracion del paquete (criterio habitual de GPMF).
No requiere decodificar el video (solo ffprobe/ffmpeg con copia de flujo).
"""
import csv
import math
import struct
import subprocess
import sys

TYPES = {'b': 'b', 'B': 'B', 's': 'h', 'S': 'H', 'l': 'i', 'L': 'I', 'f': 'f', 'd': 'd', 'j': 'q', 'J': 'Q'}


def klv(buf, off, end):
    """Itera (clave, tipo, tamano, repeticiones, datos) en un bloque GPMF."""
    while off + 8 <= end:
        key = buf[off:off + 4].decode('latin-1')
        typ = chr(buf[off + 4]) if buf[off + 4] else '\0'
        size = buf[off + 5]
        rep = struct.unpack('>H', buf[off + 6:off + 8])[0]
        n = size * rep
        data = buf[off + 8:off + 8 + n]
        yield key, typ, size, rep, data
        off += 8 + ((n + 3) & ~3)


def values(typ, size, rep, data):
    if typ not in TYPES:
        return None
    w = struct.calcsize('>' + TYPES[typ])
    per = size // w
    fmt = '>' + TYPES[typ] * per
    return [struct.unpack(fmt, data[i * size:(i + 1) * size]) for i in range(rep)]


def parse_payload(p):
    """Devuelve {'ACCL': [...], 'GYRO': [...], 'GPS5': [...], 'GPSU': str} escalados."""
    out = {}
    for key, typ, size, rep, data in klv(p, 0, len(p)):
        if key != 'DEVC':
            continue
        for k2, t2, s2, r2, d2 in klv(data, 0, len(data)):
            if k2 != 'STRM':
                continue
            scal = None
            for k3, t3, s3, r3, d3 in klv(d2, 0, len(d2)):
                if k3 == 'SCAL':
                    v = values(t3, s3, r3, d3)
                    scal = [x[0] for x in v] if v and len(v) > 1 else (list(v[0]) if v else None)
                elif k3 == 'GPSU':
                    out['GPSU'] = d3.decode('latin-1').strip('\0')
                elif k3 in ('ACCL', 'GYRO', 'GPS5'):
                    v = values(t3, s3, r3, d3) or []
                    if scal:
                        sc = scal if len(scal) > 1 else scal * len(v[0])
                        v = [tuple(a / b for a, b in zip(row, sc)) for row in v]
                    out[k3] = v
    return out


def chapter(path):
    probe = subprocess.run(['ffprobe', '-v', 'error', '-select_streams', 'd', '-show_entries',
                            'stream=index,codec_tag_string', '-of', 'csv=p=0', path],
                           capture_output=True, text=True, check=True).stdout.split()
    idx = next(int(s.split(',')[0]) for s in probe if s.endswith('gpmd'))
    pk = subprocess.run(['ffprobe', '-v', 'error', '-select_streams', str(idx), '-show_entries',
                         'packet=pts_time,duration_time,size', '-of', 'csv=p=0', path],
                        capture_output=True, text=True, check=True).stdout.split()
    raw = subprocess.run(['ffmpeg', '-v', 'error', '-i', path, '-map', f'0:{idx}', '-c', 'copy',
                          '-f', 'data', '-'], capture_output=True, check=True).stdout
    dur = float(subprocess.run(['ffprobe', '-v', 'error', '-show_entries', 'format=duration', '-of',
                                'csv=p=0', path], capture_output=True, text=True).stdout)
    off, packets = 0, []
    for line in pk:
        f = line.split(',')
        pts, d, size = float(f[0]), float(f[1]) if f[1] not in ('', 'N/A') else 1.001, int(f[2])
        packets.append((pts, d, raw[off:off + size]))
        off += size
    return packets, dur


def main():
    if len(sys.argv) < 3:
        sys.exit(__doc__)
    rows, base = [], 0.0
    for path in sys.argv[2:]:
        packets, dur = chapter(path)
        for pts, d, payload in packets:
            p = parse_payload(payload)
            gps = p.get('GPS5', [])
            for name, conv in (('ACCL', 1 / 9.80665), ('GYRO', 180 / math.pi)):
                v = p.get(name, [])
                for i, s in enumerate(v):
                    t = base + pts + d * i / len(v)
                    row = {'t_video_s': round(t, 4), 'sensor': name,
                           'x': s[0] * conv, 'y': s[1] * conv, 'z': s[2] * conv,
                           'mag': math.sqrt(sum(c * c for c in s)) * conv}
                    rows.append(row)
            for i, s in enumerate(gps):
                t = base + pts + d * i / len(gps)
                rows.append({'t_video_s': round(t, 4), 'sensor': 'GPS5', 'x': s[0], 'y': s[1], 'z': s[2],
                             'mag': s[3] * 3.6, 'gpsu': p.get('GPSU', '')})
        base += dur
    rows.sort(key=lambda r: r['t_video_s'])
    with open(sys.argv[1], 'w', newline='') as f:
        w = csv.DictWriter(f, ['t_video_s', 'sensor', 'x', 'y', 'z', 'mag', 'gpsu'])
        w.writeheader()
        for r in rows:
            w.writerow({k: (f'{v:.5f}' if isinstance(v, float) else v) for k, v in r.items()})
    n = {s: sum(1 for r in rows if r['sensor'] == s) for s in ('ACCL', 'GYRO', 'GPS5')}
    print(f'{len(rows)} muestras; {n}; duracion {base:.2f} s')


if __name__ == '__main__':
    main()
