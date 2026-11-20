"""Visualizacion a escala nominal; NO planos de fabricacion ni circuito validado.
Carcasa 70x45x22 mm. Bateria y TP4056 aproximados segun usuario.
PCB 56x32x1.6 y modulos ESP18x22 / IMU20x16 mm son supuestos de distribucion.
La PCB no contiene pistas ni define conexiones. Clip solo representacion visual.
No fabricar ni inferir tolerancias, estanqueidad o resistencia de este modelo.
"""
import build123d as bd
from cad import model
from bd_materials import plastics
from clip_referencia import clip_adaptado

PUNTOS_PCB=((-24,-13),(24,-13),(24,13),(-24,13))
PUNTOS_TAPA=((-30,-17),(30,-17),(30,17),(-30,17))

def paint(s,n,c):
    s.label=n; s.color=c
    return s

def box(n,x,y,z,a,b,c,color):
    return paint(bd.Pos(x,y,z)*bd.Box(a,b,c,align=(bd.Align.CENTER,bd.Align.CENTER,bd.Align.MIN)),n,color)

def electronics():
    p=[]
    p.append(box('Bateria_30x20x7_aprox',-13,0,3,30,20,7,'#b8bdc3'))
    p.append(box('Cinta_bateria',-13,0,10,28,18,.15,'#ddb124'))
    p.append(box('TP4056_28x18_aprox',17.5,0,3,28,18,1.2,'#215eaf'))
    p.append(box('Cargador_chip',18,0,4.2,5,5,1,'#181c24'))
    p.append(box('USB_carga_metal',31.5,0,4.2,8,9,3.6,'#b1b7c0'))
    p.append(box('USB_carga_interior',35.6,0,4.7,.2,7.4,2.6,'#151923'))
    pcb=bd.Pos(0,0,11.5)*bd.extrude(bd.RectangleRounded(56,32,3),amount=1.6)
    for x,y in PUNTOS_PCB:
        pcb=pcb-bd.Pos(x,y,11)*bd.Cylinder(1.2,3,align=(bd.Align.CENTER,bd.Align.CENTER,bd.Align.MIN))
    assert abs(pcb.bounding_box().size.X-56)<1e-6
    p.append(paint(pcb,'PCB_portadora_56x32_4_agujeros_sin_ruteo','#167c59'))
    p.append(box('ESP32_C3_SuperMini_18x22_SUPUESTO',-15,0,13.5,18,22,1.2,'#202830'))
    chip=bd.Pos(-15,1,14.7)*bd.Rot(0,0,45)*bd.Box(7,7,1,align=(bd.Align.CENTER,bd.Align.CENTER,bd.Align.MIN))
    p.append(paint(chip,'ESP_chip','#11151c'))
    p.append(box('ESP_USB_programacion_interno',-15,-9,14.7,8,6,3,'#b1b7c0'))
    p.append(box('Antena_ESP',-15,9,14.7,6,3,1,'#a8463a'))
    for x in (-22.5,-7.5):
        for y in (-8,-5.5,-3,-.5,2,4.5,7,9.5):
            p.append(paint(bd.Pos(x,y,14.7)*bd.Cylinder(.65,.15,align=(bd.Align.CENTER,bd.Align.CENTER,bd.Align.MIN)),f'Pad_ESP_{x}_{y}','#d1ad52'))
    # Misma familia de modulo de la foto: 8 terminales en un borde y 2 agujeros.
    # Envolvente/paso/agujeros nominales para visualizar, pendientes de medir.
    imu=bd.Pos(17,1,13.5)*bd.Box(20,16,1.2,align=(bd.Align.CENTER,bd.Align.CENTER,bd.Align.MIN))
    for hx in (10,24):
        imu=imu-bd.Pos(hx,5.8,13)*bd.Cylinder(1.5,3,align=(bd.Align.CENTER,bd.Align.CENTER,bd.Align.MIN))
    for k in range(8):
        hx=17+(k-3.5)*2.54
        imu=imu-bd.Pos(hx,-5,13)*bd.Cylinder(.45,3,align=(bd.Align.CENTER,bd.Align.CENTER,bd.Align.MIN))
        pad=bd.Pos(hx,-5,14.7)*bd.extrude(bd.Circle(.8)-bd.Circle(.45),amount=.12)
        p.append(paint(pad,f'Pad_IMU_{k+1}_'+('VCC','GND','SCL','SDA','XDA','XCL','AD0','INT')[k],'#d1ad52'))
    p.append(paint(imu,'IMU_modulo_8_pines_2_agujeros_20x16_APROX','#265bb5'))
    p.append(box('IMU_sensor',17,.3,14.7,4,4,1,'#151a24'))
    p.append(box('IMU_capacitor',17,5,14.7,3.5,2,1.5,'#d7aa27'))
    p.append(box('IMU_regulador',10.2,-.5,14.7,2.5,3,1,'#151a24'))
    for k,(rx,ry) in enumerate(((12.8,1),(12.8,-1.8),(21,-1.8),(23,-1.8),(21,1),(23,1))):
        p.append(box(f'IMU_pasivo_{k}',rx,ry,14.7,1.1,2,.5,'#c3b39d'))
    for i,part in enumerate(p):
        if part.label.startswith(('ESP','Antena','Pad_ESP')):
            p[i]=bd.Pos(-13,0,0)*bd.Rot(0,0,90)*bd.Pos(15,0,0)*part
        elif part.label.startswith(('IMU','Pad_IMU')):
            p[i]=bd.Pos(-3,-1,0)*part
    for x,y in PUNTOS_PCB:
        p.append(paint(bd.Pos(x,y,13.1)*bd.Cylinder(1.8,.8,align=(bd.Align.CENTER,bd.Align.CENTER,bd.Align.MIN)),f'Tornillo_PCB_{x}_{y}','#777f89'))
    return p

@model
def cuerpo_visual():
    outer=bd.extrude(bd.RectangleRounded(70,45,8),amount=20)
    body=outer-bd.Pos(0,0,2)*bd.extrude(bd.RectangleRounded(66,41,6),amount=20)
    for points,radius,top in ((PUNTOS_TAPA,3,20),(PUNTOS_PCB,2.3,11.5)):
        for x,y in points:
            body=body+bd.Pos(x,y,2)*bd.Cylinder(radius,top-2,align=(bd.Align.CENTER,bd.Align.CENTER,bd.Align.MIN))
            body=body-bd.Pos(x,y,2)*bd.Cylinder(.8,top,align=(bd.Align.CENTER,bd.Align.CENTER,bd.Align.MIN))
    body=body-bd.Pos(34,0,6)*bd.Box(8,10,5)
    body=body-bd.Pos(8,-22,15)*bd.Box(14,6,7)
    for x,y in PUNTOS_CLIP:
        body=body-bd.Pos(x,y,-1)*bd.Cylinder(1.2,4,align=(bd.Align.CENTER,bd.Align.CENTER,bd.Align.MIN))
    assert len(body.solids())==1 and body.is_valid
    body.material=plastics.pla()
    return paint(body,'Carcasa_con_soportes_PCB_independientes','#252e38')

@model
def tapa_visual():
    s=bd.extrude(bd.RectangleRounded(70,45,8),amount=2)
    for x,y in PUNTOS_TAPA:
        s=s-bd.Pos(x,y,0)*bd.Cylinder(1.2,3,align=(bd.Align.CENTER,bd.Align.CENTER,bd.Align.MIN))
    assert s.is_valid and len(s.solids())==1
    s.material=plastics.pla()
    return paint(s,'Tapa_4_tornillos_independientes','#252e38')

def exterior_parts():
    p=[]
    # Puerto de carga y boton son posiciones propuestas, no huellas verificadas.
    body=cuerpo_visual().shape
    p.append(paint(body,'Carcasa_propuesta','#252e38'))
    p.append(box('Boton_cancelar_lateral_propuesto',8,-22.5,12,12,3,6,'#f4cd20'))
    p.append(clip_visual().shape)
    return p

# Interfaz macho derivada de STEP publico MIT; ver clip_referencia.py.
# No se ha verificado en la base del usuario. Tres tornillos en suplemento propio.
PUNTOS_CLIP=((-14,-8),(-14,8),(-8,0))

@model
def clip_visual():
    return clip_adaptado().shape

@model
def producto_cerrado():
    p=exterior_parts()+electronics()
    p.append(paint(bd.Pos(0,0,20)*tapa_visual().shape,'Tapa_cerrada','#252e38'))
    for x,y in PUNTOS_TAPA:
        p.append(paint(bd.Pos(x,y,22)*bd.Cylinder(1.6,.5,align=(bd.Align.CENTER,bd.Align.CENTER,bd.Align.MIN)),f'Tornillo_{x}_{y}','#777f89'))
    assert all(s.is_valid for s in p)
    return bd.Compound(children=p,label='SIDAM_visual_cerrado_NO_FABRICAR')

@model
def producto_abierto():
    p=exterior_parts()+electronics()
    p.append(paint(bd.Pos(0,58,0)*tapa_visual().shape,'Tapa_separada','#252e38'))
    assert all(s.is_valid for s in p)
    return bd.Compound(children=p,label='SIDAM_visual_abierto_NO_FABRICAR')

@model
def producto_capas():
    p=exterior_parts()
    for part in electronics():
        if part.label.startswith(('PCB','ESP','Antena','Pad_ESP','IMU','Pad_IMU','Tornillo_PCB')):
            part=bd.Pos(0,0,25)*part
        p.append(part)
    p.append(paint(bd.Pos(0,0,68)*tapa_visual().shape,'Tapa_separada_arriba','#252e38'))
    assert all(s.is_valid for s in p)
    return bd.Compound(children=p,label='SIDAM_visual_capas_NO_FABRICAR')

if __name__=='__main__':
    producto_cerrado(); producto_abierto(); producto_capas()
