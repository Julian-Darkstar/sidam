#!/usr/bin/env python3
"""Convierte contenido_reporte.B en lotes de peticiones documents.batchUpdate.

Lote 0: borra el cuerpo actual, inserta todo el texto y aplica estilos (sin cambiar indices).
Lotes 1..n: imagenes y tablas en orden de indice descendente, de modo que cada lote no mueve
las posiciones de los lotes siguientes. Salida: lotes/lote_N.json (solo la lista de requests).
"""
import json
import os
import re
import sys

sys.path.insert(0, os.path.dirname(__file__))
import contenido_reporte as C

HERE = os.path.dirname(os.path.abspath(__file__))
IDS = json.load(open(os.path.join(HERE, 'drive_ids.json')))
OLD_END = int(sys.argv[1])  # endIndex del cuerpo actual
URL = 'https://lh3.googleusercontent.com/d/{}'
YELLOW = {'red': 254 / 255, 'green': 228 / 255, 'blue': 4 / 255}
GRAYTXT = {'red': 0.33, 'green': 0.35, 'blue': 0.39}
CODEBG = {'red': 0.95, 'green': 0.95, 'blue': 0.96}


def u16(s):
    return len(s.encode('utf-16-le')) // 2


def strip_bold(s):
    """Quita ** y devuelve (texto, [(ini, fin)] en unidades UTF-16 relativas)."""
    out, spans, pos, i = '', [], 0, 0
    parts = s.split('**')
    for k, part in enumerate(parts):
        if k % 2 == 1:
            spans.append((u16(out), u16(out) + u16(part)))
        out += part
    return out, spans


paras = []   # dict(text, kind, start, end, bold)
objects = []  # ('img', index, file, width) | ('table', anchor, rows, widths)
pending_break = False
idx = 1
for blk in C.B:
    kind = blk[0]
    if kind == 'pagebreak':
        pending_break = True
        continue
    if kind == 'table':
        anchor = paras[-1]['end'] - 1
        objects.append(('table', anchor, blk[1], blk[2]))
        continue
    if kind == 'img':
        texts = ['']
    elif kind in ('bullets', 'numbers'):
        texts = blk[1]
    elif kind == 'code':
        texts = blk[1].split('\n')
    elif kind == 'center':
        texts = blk[1].split('\n')
    else:
        texts = [blk[1]]
    for t in texts:
        t, spans = strip_bold(t)
        p = {'text': t, 'kind': kind, 'start': idx, 'end': idx + u16(t) + 1, 'bold': spans, 'break': pending_break}
        pending_break = False
        if kind == 'img':
            objects.append(('img', idx, blk[1], blk[2]))
        paras.append(p)
        idx = p['end']

text = '\n'.join(p['text'] for p in paras)
L = u16(text)
END = 1 + L + 1  # cuerpo nuevo: [1, END)


def rng(a, b):
    return {'startIndex': a, 'endIndex': b}


def pstyle(a, b, style, fields):
    return {'updateParagraphStyle': {'range': rng(a, b), 'paragraphStyle': style, 'fields': fields}}


def tstyle(a, b, style, fields):
    return {'updateTextStyle': {'range': rng(a, b), 'textStyle': style, 'fields': fields}}


R0 = [
    {'deleteContentRange': {'range': rng(1, OLD_END - 1)}},
    {'insertText': {'location': {'index': 1}, 'text': text}},
    {'deleteParagraphBullets': {'range': rng(1, END)}},
    pstyle(1, END, {'namedStyleType': 'NORMAL_TEXT', 'alignment': 'START', 'lineSpacing': 115,
                    'spaceAbove': {'magnitude': 0, 'unit': 'PT'}, 'spaceBelow': {'magnitude': 7, 'unit': 'PT'}},
           'namedStyleType,alignment,lineSpacing,spaceAbove,spaceBelow,indentStart,indentFirstLine,shading,pageBreakBefore,keepWithNext,borderBottom'),
    tstyle(1, END, {}, 'bold,italic,underline,strikethrough,smallCaps,backgroundColor,foregroundColor,fontSize,weightedFontFamily,baselineOffset,link'),
]
NAMED = {'title': 'TITLE', 'subtitle': 'SUBTITLE', 'h1': 'HEADING_1', 'h2': 'HEADING_2', 'h3': 'HEADING_3'}
# Agrupa parrafos consecutivos del mismo tipo para ahorrar peticiones.
groups = []
for p in paras:
    if groups and groups[-1][0] == p['kind'] and p['kind'] in ('center', 'code', 'ref', 'bullets', 'numbers') and not p['break']:
        groups[-1][2] = p['end']
    else:
        groups.append([p['kind'], p['start'], p['end'], p])
list_runs = []
for kind, a, b, p in groups:
    if kind in NAMED:
        st = {'namedStyleType': NAMED[kind]}
        f = 'namedStyleType'
        if kind in ('h1', 'h2', 'h3'):
            st['keepWithNext'] = True
            f += ',keepWithNext'
        if kind in ('title', 'subtitle'):
            st['alignment'] = 'CENTER'
            f += ',alignment'
        R0.append(pstyle(a, b, st, f))
    elif kind in ('center', 'img'):
        R0.append(pstyle(a, b, {'alignment': 'CENTER'}, 'alignment'))
    elif kind == 'caption':
        R0.append(pstyle(a, b, {'alignment': 'CENTER', 'spaceBelow': {'magnitude': 12, 'unit': 'PT'}}, 'alignment,spaceBelow'))
        R0.append(tstyle(a, b - 1, {'italic': True, 'fontSize': {'magnitude': 9.5, 'unit': 'PT'}, 'foregroundColor': {'color': {'rgbColor': GRAYTXT}}}, 'italic,fontSize,foregroundColor'))
    elif kind == 'code':
        R0.append(pstyle(a, b, {'lineSpacing': 100, 'spaceBelow': {'magnitude': 0, 'unit': 'PT'}, 'shading': {'backgroundColor': {'color': {'rgbColor': CODEBG}}}}, 'lineSpacing,spaceBelow,shading'))
        R0.append(tstyle(a, b - 1, {'weightedFontFamily': {'fontFamily': 'Courier New'}, 'fontSize': {'magnitude': 9, 'unit': 'PT'}}, 'weightedFontFamily,fontSize'))
    elif kind == 'ref':
        R0.append(pstyle(a, b, {'indentStart': {'magnitude': 36, 'unit': 'PT'}, 'indentFirstLine': {'magnitude': 0, 'unit': 'PT'}}, 'indentStart,indentFirstLine'))
    elif kind in ('bullets', 'numbers'):
        R0.append({'createParagraphBullets': {'range': rng(a, b), 'bulletPreset': 'BULLET_DISC_CIRCLE_SQUARE' if kind == 'bullets' else 'NUMBERED_DECIMAL_ALPHA_ROMAN'}})
        R0.append(pstyle(b - 1, b, {'spaceBelow': {'magnitude': 9, 'unit': 'PT'}}, 'spaceBelow'))
for p in paras:
    if p['break']:
        R0.append(pstyle(p['start'], p['end'], {'pageBreakBefore': True}, 'pageBreakBefore'))
    for s, e in p['bold']:
        R0.append(tstyle(p['start'] + s, p['start'] + e, {'bold': True}, 'bold'))
def table_requests(i, rows, widths):
    R, Cn = len(rows), max(len(r) for r in rows)
    rows = [r + [''] * (Cn - len(r)) for r in rows]
    start = i + 1
    stride = 2 * Cn + 1
    cellp = lambda r, c: start + 3 + r * stride + 2 * c
    tend = start + 2 + R * stride
    grid = any(str(x).startswith('img:') for x in rows[0])
    out = [{'insertTable': {'rows': R, 'columns': Cn, 'location': {'index': i}}},
           pstyle(tend, tend + 1, {'namedStyleType': 'NORMAL_TEXT', 'spaceBelow': {'magnitude': 4, 'unit': 'PT'}}, 'namedStyleType,spaceBelow'),
           pstyle(start, tend, {'namedStyleType': 'NORMAL_TEXT', 'lineSpacing': 100, 'spaceBelow': {'magnitude': 2, 'unit': 'PT'},
                                'alignment': 'CENTER' if grid else 'START', 'keepWithNext': False}, 'namedStyleType,lineSpacing,spaceBelow,alignment,keepWithNext')]
    cells = []  # (r, c, texto, spans, es_img, ancho)
    for r in range(R):
        for c in range(Cn):
            v = str(rows[r][c])
            if v.startswith('img:'):
                cells.append((r, c, v[4:], [], True))
            else:
                t, sp = strip_bold(v)
                cells.append((r, c, t, sp, False))
    img_w = 40 if not grid else 138
    for r, c, t, sp, isimg in reversed(cells):
        if isimg:
            out.append({'insertInlineImage': {'location': {'index': cellp(r, c)}, 'uri': URL.format(IDS[t]), 'objectSize': {'width': {'magnitude': img_w, 'unit': 'PT'}}}})
        elif t:
            out.append({'insertText': {'location': {'index': cellp(r, c)}, 'text': t}})
    shift, total = 0, 0
    pos = {}
    for r, c, t, sp, isimg in cells:
        n = 1 if isimg else u16(t)
        pos[(r, c)] = (cellp(r, c) + shift, n)
        shift += n
    tend2 = tend + shift
    out.append(tstyle(start, tend2, {'fontSize': {'magnitude': 9.5 if not grid else 9, 'unit': 'PT'}}, 'fontSize'))
    for r, c, t, sp, isimg in cells:
        s, n = pos[(r, c)]
        if not isimg and n and (r == 0 and not grid):
            out.append(tstyle(s, s + n, {'bold': True}, 'bold'))
        for a, b in sp:
            out.append(tstyle(s + a, s + b, {'bold': True}, 'bold'))
        if grid and r == 1 and n:
            out.append(tstyle(s, s + n, {'italic': True}, 'italic'))
    loc = {'index': start}
    if not grid:
        out.append({'updateTableCellStyle': {'tableRange': {'tableCellLocation': {'tableStartLocation': loc, 'rowIndex': 0, 'columnIndex': 0}, 'rowSpan': 1, 'columnSpan': Cn},
                                             'tableCellStyle': {'backgroundColor': {'color': {'rgbColor': YELLOW}}}, 'fields': 'backgroundColor'}})
    else:
        nb = {'width': {'magnitude': 0, 'unit': 'PT'}, 'dashStyle': 'SOLID', 'color': {'color': {'rgbColor': {'red': 1, 'green': 1, 'blue': 1}}}}
        out.append({'updateTableCellStyle': {'tableRange': {'tableCellLocation': {'tableStartLocation': loc, 'rowIndex': 0, 'columnIndex': 0}, 'rowSpan': R, 'columnSpan': Cn},
                                             'tableCellStyle': {'borderTop': nb, 'borderBottom': nb, 'borderLeft': nb, 'borderRight': nb}, 'fields': 'borderTop,borderBottom,borderLeft,borderRight'}})
    if widths:
        for c, w in enumerate(widths):
            out.append({'updateTableColumnProperties': {'tableStartLocation': loc, 'columnIndices': [c],
                                                        'tableColumnProperties': {'widthType': 'FIXED_WIDTH', 'width': {'magnitude': w, 'unit': 'PT'}}, 'fields': 'widthType,width'}})
    return out


objects.sort(key=lambda o: -o[1])
batches = [R0]
cur, cur_size = [], 0
for o in objects:
    if o[0] == 'img':
        reqs = [{'insertInlineImage': {'location': {'index': o[1]}, 'uri': URL.format(IDS[o[2]]), 'objectSize': {'width': {'magnitude': o[3], 'unit': 'PT'}}}}]
    else:
        reqs = table_requests(o[1], o[2], o[3])
    sz = len(json.dumps(reqs, ensure_ascii=False))
    if cur and cur_size + sz > 22000:
        batches.append(cur)
        cur, cur_size = [], 0
    cur += reqs
    cur_size += sz
if cur:
    batches.append(cur)

os.makedirs(os.path.join(HERE, 'lotes'), exist_ok=True)
for f in os.listdir(os.path.join(HERE, 'lotes')):
    os.remove(os.path.join(HERE, 'lotes', f))
for k, b in enumerate(batches):
    json.dump(b, open(os.path.join(HERE, 'lotes', f'lote_{k}.json'), 'w'), ensure_ascii=False, separators=(',', ':'))
    print(k, len(b), 'peticiones', len(json.dumps(b, ensure_ascii=False, separators=(',', ':'))), 'caracteres')
print('texto', L, 'parrafos', len(paras), 'objetos', len(objects), 'figuras', len(C.FIG))
