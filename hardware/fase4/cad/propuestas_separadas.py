"""Dos propuestas de distribucion independientes. No son Gerber ni piezas listas para imprimir.
IMU con aspecto de la foto, medidas provisionales. Clip macho desmontable, ajuste no verificado.
Preferir reutilizar clip comercial para reducir costo y riesgo de encaje.
"""
import build123d as bd
from cad import model
from producto_visual import electronics,cuerpo_visual,tapa_visual,clip_visual,paint,box,PUNTOS_CLIP

@model
def pcb_propuesta():
    upper=[]
    for part in electronics():
        if part.label.startswith(('PCB','ESP','Antena','Pad_ESP','IMU','Pad_IMU','Tornillo_PCB')):
            upper.append(bd.Pos(0,0,-11.5)*part)
    assert all(p.is_valid for p in upper)
    return bd.Compound(children=upper,label='Propuesta_PCB_distribucion_56x32_NO_GERBER')

@model
def carcasa_propuesta():
    p=[cuerpo_visual().shape,bd.Pos(0,59,0)*tapa_visual().shape]
    p.append(box('Boton_lateral',8,-22.5,12,12,3,6,'#f4cd20'))
    # Mostrar el clip al lado, separado de la caja, para explicar el desmontaje.
    p.append(bd.Pos(64,0,13)*clip_visual().shape)
    for x,y in PUNTOS_CLIP:
        # Solo cabeza y cuerpo nominal: sin rosca ni apriete simulados.
        p.append(paint(bd.Pos(x,y,2)*bd.Cylinder(1.8,.7,align=(bd.Align.CENTER,bd.Align.CENTER,bd.Align.MIN)),f'Tornillo_union_clip_{x}_{y}','#9da6ae'))
    assert all(v.is_valid for v in p)
    return bd.Compound(children=p,label='Propuesta_carcasa_y_clip_macho_desmontable_NO_FABRICAR')

if __name__=='__main__':
    pcb_propuesta(); carcasa_propuesta(); clip_visual()
