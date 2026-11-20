# Visualizacion del producto — 20 de noviembre de 2026

Estas escenas comunican apariencia y distribucion; no son un diseño listo para fabricar. Se generan desde geometria CAD en milimetros y se renderizan en Blender. No son imagenes generativas que alteren las proporciones.

## Escala y supuestos

- Cuerpo cerrado: 70 x 45 x 22 mm, sin adaptador ni salientes. Dimension propuesta.
- PCB portadora: 60 x 34 x 1.6 mm, con recortes alrededor de los postes. Dimension propuesta, sin pistas ni circuito definido.
- Bateria: 30 x 20 x 7 mm aproximados, comunicados por el usuario.
- TP4056: 28 x 18 mm aproximados, comunicados por el usuario; altura/componentes y USB supuestos.
- ESP32-C3 SuperMini: envolvente 18 x 22 mm supuesta para visualizar, pendiente de medicion.
- IMU: envolvente 20 x 16 mm supuesta para visualizar, pendiente de medicion.
- Adaptador: envolvente 45 x 30 x 6 mm segun medida aproximada del usuario. Las guias dibujadas NO reproducen un encaje GoPro validado.
- Boton amarillo lateral y puerto de carga: posiciones ilustrativas. Programacion del ESP accesible abriendo la tapa en esta propuesta.

Distribucion: bateria y cargador debajo de la portadora; ESP y sensor encima. La vista por capas separa las piezas verticalmente para explicar el montaje; esa separacion no es altura del producto. La cubierta de bateria es amarilla y su cuerpo plateado; el boton amarillo esta en la pared lateral. No se dibujan cables ni regulacion de alimentacion pendiente para no aparentar un circuito terminado. El montaje real debe resolver fijaciones, aislamiento, holguras, salida de antena y alimentacion.

La comprobacion de interferencia del conjunto cerrado dio cero volumen compartido entre las 46 piezas representadas. Esto no verifica piezas reales, flexion, resistencia, tolerancias, estanqueidad, ajuste del clip o fabricabilidad de esta propuesta visual.

## Restriccion de presupuesto

El usuario no puede costear impresiones de prueba. Antes de contratar una impresion: medir cada modulo real, cerrar PCB y alimentacion, comparar con plantillas a escala 1:1 y/o maqueta de carton, revisar digitalmente holguras y consultar tolerancias con el servicio. Buscar reutilizar el clip comercial disponible para evitar fabricar un cierre flexible de ajuste desconocido; confirmar si puede fijarse sin el brazo voluminoso. No se ha aprobado imprimir piezas ni se garantiza un primer ajuste perfecto.

## Archivos

- `cerrado_final.png`: aspecto exterior.
- `abierto_final.png`: tapa retirada, componentes superiores.
- `capas_final.png`: distribucion por capas, muestra bateria y cargador.
- `*.glb`: escenas nominales para visualizar, no fabricacion.
- `render_producto.py`: iluminacion y camara reproducibles con `cad run`.
- `../cad/producto_visual.py`: fuente geometrica y supuestos de escala.
