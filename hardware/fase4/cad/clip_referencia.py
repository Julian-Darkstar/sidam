"""Referencia MIT meowCarrier; ver ../referencias/meowCarrier/ORIGEN.json y LICENSE.
No implica especificacion oficial de GoPro ni compatibilidad con la base real.
"""
from pathlib import Path
import build123d as bd
from cad import model,step
HERE=Path(__file__).resolve().parent

@model
def referencia_gopro():
    s=step.read(HERE/'../referencias/meowCarrier/CASE_GoPro_referencia.step')
    return s

if __name__=='__main__':
    d=referencia_gopro()
    b=d.shape.bounding_box()
    print('BBOX',b.min,b.max,'solids',len(d.shape.solids()))
    for sol in d.shape.solids():
        print('SOLID',sol.label,sol.bounding_box().min,sol.bounding_box().max)

@model
def clip_adaptado():
    # Recortar solo la carcasa ajena. Conservar perfil de enganche sin escalar.
    original=referencia_gopro().shape
    region=bd.Pos(103.2,(23+58)/2,-1)*bd.Box(100,58-23,30,align=(bd.Align.CENTER,bd.Align.CENTER,bd.Align.MIN))
    clip=original & region
    clip=bd.Pos(-18.435815,0,0)*bd.Rot(0,0,-90)*bd.Pos(-103.2,-21.05,0)*clip
    # Suplemento superior propio: tornillos en zona fija, fuera de los brazos.
    pad=bd.Pos(-12,0,10)*bd.Box(13,26,3,align=(bd.Align.CENTER,bd.Align.CENTER,bd.Align.MIN))
    clip=clip+pad
    for x,y in ((-14,-8),(-14,8),(-8,0)):
        # Taladros ciegos solo en el suplemento: no perforar interfaz de la base.
        clip=clip-bd.Pos(x,y,10.5)*bd.Cylinder(.8,3,align=(bd.Align.CENTER,bd.Align.CENTER,bd.Align.MIN))
    clip=bd.Pos(0,0,-13)*clip
    b=clip.bounding_box()
    assert clip.is_valid and len(clip.solids())==1
    assert abs(b.size.Y-31.969155)<.02 and abs(b.size.Z-13)<.001
    clip.label='Clip_macho_derivado_meowCarrier_MIT_suplemento_3_tornillos'
    clip.color='#333d48'
    return clip
