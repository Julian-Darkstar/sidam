# Visualizacion del producto — 20 de noviembre de 2026

Estas escenas comunican apariencia y distribucion; no son un diseño listo para fabricar. Se generan desde geometria CAD en milimetros y se renderizan en Blender. No son imagenes generativas que alteren las proporciones.

## Escala y supuestos

- Cuerpo cerrado: 70 x 45 x 22 mm, sin adaptador ni salientes. Dimension propuesta.
- PCB portadora: 56 x 32 x 1.6 mm, con cuatro agujeros cerrados para fijacion independiente. Dimension propuesta, sin pistas ni circuito definido.
- Bateria: 30 x 20 x 7 mm aproximados, comunicados por el usuario.
- TP4056: 28 x 18 mm aproximados, comunicados por el usuario; altura/componentes y USB supuestos.
- ESP32-C3 SuperMini: envolvente 18 x 22 mm supuesta para visualizar, pendiente de medicion.
- IMU: envolvente 20 x 16 mm supuesta para visualizar, pendiente de medicion.
- Adaptador: envolvente 45 x 30 x 6 mm segun medida aproximada del usuario. Las guias dibujadas NO reproducen un encaje GoPro validado.
- Boton amarillo lateral y puerto de carga: posiciones ilustrativas. Programacion del ESP accesible abriendo la tapa en esta propuesta.

Distribucion: bateria y cargador debajo de la portadora; ESP y sensor encima. La vista por capas separa las piezas verticalmente para explicar el montaje; esa separacion no es altura del producto. La cubierta de bateria es amarilla y su cuerpo plateado; el boton amarillo esta en la pared lateral. No se dibujan cables ni regulacion de alimentacion pendiente para no aparentar un circuito terminado. El montaje real debe resolver fijaciones, aislamiento, holguras, salida de antena y alimentacion.

La comprobacion de interferencia del conjunto cerrado dio cero volumen compartido entre las 50 piezas representadas. Esto no verifica piezas reales, flexion, resistencia, tolerancias, estanqueidad, ajuste del clip o fabricabilidad de esta propuesta visual.

## Restriccion de presupuesto

El usuario no puede costear impresiones de prueba. Antes de contratar una impresion: medir cada modulo real, cerrar PCB y alimentacion, comparar con plantillas a escala 1:1 y/o maqueta de carton, revisar digitalmente holguras y consultar tolerancias con el servicio. Buscar reutilizar el clip comercial disponible para evitar fabricar un cierre flexible de ajuste desconocido; confirmar si puede fijarse sin el brazo voluminoso. No se ha aprobado imprimir piezas ni se garantiza un primer ajuste perfecto.

## Archivos

- `cerrado_final.png`: aspecto exterior.
- `abierto_final.png`: tapa retirada, componentes superiores.
- `capas_final.png`: distribucion por capas, muestra bateria y cargador.
- `*.glb`: escenas nominales para visualizar, no fabricacion.
- `render_producto.py`: iluminacion y camara reproducibles con `cad run`.
- `../cad/producto_visual.py`: fuente geometrica y supuestos de escala.

## Revision: PCB atornillada

La PCB se fija a cuatro soportes integrados en el fondo, a z=11.5 mm, con agujeros pasantes propuestos de 2.4 mm y centros (±24, ±13) mm. Los postes de la tapa se desplazaron a (±30, ±17) mm y son independientes: retirar la tapa no libera la PCB. Se giro el ESP 90 grados y se ajusto el sensor para dejar acceso a los tornillos. Son decisiones de distribucion, pendientes de huellas reales y tornilleria. Se reservara cobre libre alrededor de cabezas y agujeros al diseñar el circuito. No se han definido roscas ni validado apriete o resistencia.

Revision FDM PLA con reglas generales: cuerpo valido, pared minima 1.5 mm, dos advertencias por los vanos ilustrativos de boton (14 mm) y USB (10 mm), mayores al puente recomendado de 5 mm. Antes de fabricar hay que resolver orientacion, soportes o geometria de esos vanos con el servicio. Tapa sin advertencias; posibles variaciones de diametro de los agujeros en las primeras capas. No se ha encargado ninguna impresion.

## Propuestas independientes vigentes: sensor y clip corregidos

Las imágenes `cerrado_final.png`, `abierto_final.png` y `capas_final.png` conservan la propuesta anterior como historial visual; su sensor y clip simplificados quedaron superados. Para revisar la propuesta actual usamos `pcb_propuesta_final.png` y `carcasa_propuesta_final.png`, con sus GLB del mismo nombre y `clip_propuesta.glb`. La IMU ahora representa los ocho terminales y dos agujeros de la foto real. La PCB sigue siendo distribución sin pistas. La carcasa tiene clip macho desmontable derivado de un STEP público MIT; la base del casco conserva los rieles hembra. El suplemento de tres tornillos es nuestro, no un patrón oficial del fabricante. El conjunto nominal caja + clip suma 35 mm sin base adhesiva. Ver `../cad/PROPUESTA_CARCASA.md` y `../pcb/PROPUESTA_PCB.md` para medidas, procedencia y límites. No se ha validado encaje ni resistencia del clip en la base real.
