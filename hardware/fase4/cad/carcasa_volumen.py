"""Maqueta de volumen SIDAM, FDM PLA para ajuste inicial, no montaje final.

Dimensiones de carcasa propuestas, bateria y envolvente de clip aproximadas.
No contiene un enganche GoPro funcional, huecos de USB/boton ni placa verificada.
Check: cad model dfm ID --process printing --technology fdm --material pla
Las paredes de 2 mm y los tornillos M2 son decisiones preliminares de diseño.
"""
import build123d as bd
from cad import model
from bd_materials import plastics

LARGO=70.0
ANCHO=45.0
ALTURA=22.0
PARED=2.0
RADIO=8.0
PUNTOS_TAPA=((-27,-14),(27,-14),(27,14),(-27,14))


def acabado(forma,nombre,color):
    forma.label=nombre
    forma.material=plastics.pla()
    forma.color=color
    return forma


def caja(largo,ancho,altura,pared,radio):
    exterior=bd.extrude(bd.RectangleRounded(largo,ancho,radio),amount=altura)
    hueco=bd.Pos(0,0,pared)*bd.extrude(bd.RectangleRounded(largo-2*pared,ancho-2*pared,radio-pared),amount=altura)
    cuerpo=exterior-hueco
    for x,y in PUNTOS_TAPA:
        poste=bd.Pos(x,y,pared)*bd.Cylinder(3,altura-pared,align=(bd.Align.CENTER,bd.Align.CENTER,bd.Align.MIN))
        cuerpo=cuerpo+poste
        piloto=bd.Pos(x,y,pared)*bd.Cylinder(.8,altura,align=(bd.Align.CENTER,bd.Align.CENTER,bd.Align.MIN))
        cuerpo=cuerpo-piloto
    return cuerpo


@model
def cuerpo_maqueta():
    cuerpo=caja(LARGO,ANCHO,ALTURA-PARED,PARED,RADIO)
    medida=cuerpo.bounding_box().size
    assert abs(medida.X-70)<1e-6 and abs(medida.Y-45)<1e-6 and abs(medida.Z-20)<1e-6
    assert len(cuerpo.solids())==1 and cuerpo.is_valid
    return acabado(cuerpo,'Cuerpo_maqueta_PLA_no_final','#273740')


@model
def tapa_maqueta():
    tapa=bd.extrude(bd.RectangleRounded(LARGO,ANCHO,RADIO),amount=PARED)
    for x,y in PUNTOS_TAPA:
        tapa=tapa-bd.Pos(x,y,0)*bd.Cylinder(1.2,4,align=(bd.Align.CENTER,bd.Align.CENTER,bd.Align.MIN))
    assert abs(tapa.bounding_box().size.Z-2)<1e-6
    assert len(tapa.solids())==1 and tapa.is_valid
    return acabado(tapa,'Tapa_maqueta_PLA_no_final','#e2e7e9')


@model
def vista_estudio():
    cuerpo=cuerpo_maqueta().shape
    tapa=bd.Pos(0,60,0)*tapa_maqueta().shape
    # Estos bloques son reservas geometricas y no modelos de piezas funcionales.
    bateria=bd.Pos(-10,0,2.5)*bd.Box(30,20,7,align=(bd.Align.CENTER,bd.Align.CENTER,bd.Align.MIN))
    bateria.label='RESERVA_bateria_30x20x7_aprox'
    bateria.color='#799cb9'
    clip=bd.Pos(0,0,-6)*bd.Box(45,30,6,align=(bd.Align.CENTER,bd.Align.CENTER,bd.Align.MIN))
    clip.label='RESERVA_clip_45x30x6_sin_brazo_NO_ENGANCHE'
    clip.color='#dfbd45'
    return bd.Compound(children=[cuerpo,tapa,bateria,clip],label='SIDAM_estudio_volumen_sin_encaje_verificado')


if __name__=='__main__':
    cuerpo_maqueta()
    tapa_maqueta()
    vista_estudio()
