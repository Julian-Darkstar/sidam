# Maqueta paramétrica de volumen SIDAM

Modelo construido con text-to-cad 0.11.12 y build123d. Ejecutar `cad server start` y `cad run hardware/fase4/cad/carcasa_volumen.py` desde la raíz del proyecto con el ejecutor instalado. El visor se abre en la URL local que devuelve la ejecución; esa URL contiene un acceso temporal y no se conserva en el repositorio.

## Estado

Modelo de volumen, no carcasa terminada para uso en casco. El cuerpo mide 70 × 45 × 20 mm y la tapa 70 × 45 × 2 mm; juntos proponen 22 mm sin enganche. Elegimos paredes y piso de 2 mm, radio exterior de 8 mm y cuatro postes con taladros piloto de 1.6 mm y agujeros de tapa de 2.4 mm como configuración preliminar para tornillos M2. Debemos probar tornillos, rosca y tolerancias reales antes de montaje. La tapa de la vista de estudio está separada a un lado, no instalada.

El bloque azul reserva 30 × 20 × 7 mm de batería aproximadamente. El bloque amarillo reserva 45 × 30 × 6 mm bajo el cuerpo: NO es un patín GoPro ni contiene pestañas, guías o fijaciones. Ninguna reserva es un componente funcional verificado. No se han agregado huellas y apoyos de PCB, aberturas USB, tecla, junta, retención de batería ni interfaz real de clip. No se generó STL/STEP ni un archivo para pedir fabricación en este incremento.

## Comprobaciones

La geometría mide las envolventes mediante aserciones en el cuerpo del modelo y comprueba un sólido válido por pieza. Revisamos vista isométrica de estudio. Las comprobaciones genéricas de fabricación FDM con material PLA devolvieron `ok` en cuerpo y tapa, con mínimo de pared medido de 2 mm y sin voladizos inferiores a 45 grados detectados. Son reglas generales, no límites de un servicio de impresión ni prueba de resistencia mecánica. En la tapa se informa posible cierre parcial de agujeros por expansión de primeras capas; se ajustará con el servicio o mediante alivio al preparar la pieza final.

El chequeo del ensamblaje de estudio encontró cero solapamientos en su única pose. Esto solo comprende cuerpo, tapa separada y los dos bloques de reserva; no comprueba electrónica ausente, ajuste GoPro ni movimiento de montaje. El espacio de maquinaria, tolerancias, material definitivo, encaje, calor, agua y esfuerzos quedan pendientes. Resultados íntegros en `verificacion/`.

Material supuesto para revisar esta maqueta: PLA genérico, tecnología FDM. Para uso exterior preguntaremos por PETG/ASA; TPU o PLA flexible no se tratarán como equivalentes sin conocer el material y dureza disponibles. La impresión se encargará a un servicio externo. Para manufactura se enviará el archivo exportado de la revisión final, con sus comprobaciones repetidas y parámetros acordados.
