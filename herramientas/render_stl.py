#!/usr/bin/env python3
"""Renderiza STL (binarios o ASCII) a PNG con sombreado simple, para el reporte."""
import struct, sys
import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from mpl_toolkits.mplot3d.art3d import Poly3DCollection

def load(path):
    data = open(path, 'rb').read()
    if data[:5] == b'solid' and b'facet' in data[:400]:
        v = [list(map(float, l.split()[1:4])) for l in data.decode(errors='ignore').splitlines() if l.strip().startswith('vertex')]
        return np.array(v).reshape(-1, 3, 3)
    n = struct.unpack('<I', data[80:84])[0]
    a = np.frombuffer(data[84:84 + n * 50], dtype=np.dtype([('n', '<3f4'), ('v', '<9f4'), ('a', '<u2')]))
    return a['v'].reshape(-1, 3, 3).astype(float)

def draw(ax, tris, color, offset=(0, 0, 0)):
    tris = tris + np.array(offset)
    nrm = np.cross(tris[:, 1] - tris[:, 0], tris[:, 2] - tris[:, 0])
    nrm /= np.linalg.norm(nrm, axis=1, keepdims=True) + 1e-9
    light = np.array([0.4, -0.5, 0.8]); light /= np.linalg.norm(light)
    k = 0.45 + 0.55 * np.clip(np.abs(nrm @ light), 0, 1)
    base = np.array(matplotlib.colors.to_rgb(color))
    fc = np.clip(base[None, :] * k[:, None] + 0.04, 0, 1)
    ax.add_collection3d(Poly3DCollection(tris, facecolors=fc, edgecolors='none', linewidths=0))
    return tris

def render(parts, out, elev=28, azim=-55, size=(8, 6)):
    fig = plt.figure(figsize=size, dpi=200); ax = fig.add_subplot(projection='3d')
    allp = []
    for path, color, off in parts:
        allp.append(draw(ax, load(path), color, off).reshape(-1, 3))
    p = np.vstack(allp); mn, mx = p.min(0), p.max(0); c = (mn + mx) / 2; r = (mx - mn).max() / 2
    ax.set_xlim(c[0] - r, c[0] + r); ax.set_ylim(c[1] - r, c[1] + r); ax.set_zlim(c[2] - r, c[2] + r)
    ax.set_box_aspect((1, 1, 1)); ax.view_init(elev=elev, azim=azim); ax.set_axis_off()
    fig.subplots_adjust(0, 0, 1, 1); fig.savefig(out, facecolor='#FBFBF8'); plt.close(fig)

if __name__ == '__main__':
    F = '/home/darkstar/LenguajesDeInterfaz/SIDAM_FISICO'
    O = sys.argv[1]
    base, tapa, cap = f'{F}/02_Carcasa/SIDAM_caja_v2_base.stl', f'{F}/02_Carcasa/SIDAM_tapa_v3_con_boton.stl', f'{F}/02_Carcasa/SIDAM_capuchon_v3.stl'
    for p in (base, tapa, cap):
        t = load(p); print(p.split('/')[-1], len(t), 'triángulos', np.round(t.reshape(-1, 3).min(0), 1), np.round(t.reshape(-1, 3).max(0), 1))
    render([(base, '#2F6FD6', (0, 0, 0))], f'{O}/stl_base.png')
    render([(tapa, '#2A2D33', (0, 0, 0))], f'{O}/stl_tapa.png', elev=35)
    render([(cap, '#2A2D33', (0, 0, 0))], f'{O}/stl_capuchon.png', elev=30)
