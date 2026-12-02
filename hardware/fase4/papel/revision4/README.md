# Plantillas de revisión 4 - imprimir al 100%

Elegir Carta o A4 según el papel cargado, sin ajustar ni ampliar. Ambos PDF mantienen las mismas dimensiones físicas y tienen tres hojas:

1. PCB de 62 x 38 mm, con nombres de componentes conectados y comparación dentro de la carcasa.
2. Carcasa exterior de 70 x 45 x 22 mm, tapa, soportes, perfiles y tarjetas nominales de batería, TP4056, ESP y sensor.
3. Maqueta para recortar y doblar, tapa suelta y tarjeta de PCB con cuatro agujeros.

Cada hoja incluye una barra de 100 mm. Medirla con regla antes de usar los recortes. La preferencia de impresión del PDF está configurada sin escalado, pero el diálogo de la impresora puede modificarla.

La PCB se dibuja directamente desde la geometría de la copia KiCad 10 de revisión 4, con SHA256 registrado en `verificacion_escala.json`. La longitud vectorial de cada barra se comprueba leyendo el PDF generado, junto con tamaño de hoja, número de páginas y presencia de nombres. También se revisan las páginas renderizadas de ambos formatos.

El contorno de PCB cambió respecto de las tarjetas de 56 x 32 mm anteriores. Los cuatro tornillos conservan el patrón de 48 x 26 mm. Las esquinas R14 permiten librar los postes de tapa en planta; esto no comprueba alturas ni tolerancias del conjunto completo.

Las medidas de módulos son aproximadas o nominales: comparar con los componentes reales. El dibujo del clip es una envolvente de volumen, no una pieza para imprimir ni un patrón verificado de base GoPro. La carcasa todavía requiere cerrar puertos, fijaciones de módulos y alimentación antes de fabricar. El papel no reproduce paredes de 2 mm ni resistencia mecánica.
