# SIDAM - PCB preliminar editable en KiCad 10

Abrir `SIDAM_portadora_preliminar.kicad_pro` en KiCad 10 o posterior y su editor de PCB. El archivo `.kicad_pcb` contiene la placa real en 2D, no un render 3D. Las huellas van incluidas tanto en la placa como en `SIDAM_Draft.pretty`.

## Alcance y orientación

Propuesta de una sola cara de pistas (`B.Cu`), 56 x 32 mm y espesor nominal 1.6 mm. Cuatro agujeros sin metalizar de 2.4 mm en centros (4,3), (52,3), (52,29), (4,29) mm, origen en la esquina superior izquierda.

Visto desde los componentes (sin espejar):
- `J1` y `J2`: filas superior e inferior del ESP32-C3 SuperMini. USB hacia la derecha. Paso nominal 2.54 mm y separación entre filas 15.24 mm, pendientes de confirmar con la placa real.
- `J3`: fila de ocho terminales de la IMU, de izquierda a derecha VCC, GND, SCL, SDA, XDA, XCL, AD0 e INT. La representación del módulo completo va marcada como referencia de colocación, no como componente instalado.
- `J4`: puente de alambre entre GND y AD0, por encima de la placa, con separación nominal 12.7 mm entre extremos. No es una pista en otra capa.
- `J5`: reserva para el pulsador, todavía aislada eléctricamente; no es un botón funcional en esta versión.

Se conectan 3V3 y GND desde el ESP, GPIO5 a SCL y GPIO4 a SDA. Esta propuesta corresponde al prototipo alimentado por el USB del ESP. No incluye el circuito pendiente de batería, regulación, carga ni pulsador. El TP4056 no se considera una fuente regulada de 3.3 V.

## Revisión de esta entrega

KiCad DRC sin errores ni advertencias, con separación provisional de 0.25 mm, pistas de señal de 0.5 mm y alimentación/retorno de 0.8 mm; margen de cobre al borde de 0.5 mm en las reglas. Estos valores no sustituyen los límites del fabricante CNC. Las pistas de esta entrega son todas B.Cu; no hay vías ni pistas de la cara superior. KiCad representa los terminales pasantes en ambas caras por convención de su huella; esto no solicita una PCB de dos caras.

Se verificó cada conexión de la placa guardada contra `ESPECIFICACION_CIRCUITO.json` / `portadora.net`, los cuatro agujeros, dimensiones y trazados a 45 grados. Los informes registran la huella SHA256 de la placa revisada. La conversión desde KiCad de desarrollo a KiCad 10 no reportó pérdida ni aproximación de características.

No ejecutamos ERC porque todavía no hay esquema `.kicad_sch`; la fuente eléctrica explícita de este borrador es la especificación y la lista de conexiones incluidas. Falta confirmar huellas, pinout físico, altura de soldaduras, espacio para la antena, alimentación final y capacidades CNC. Por eso esta entrega NO es una aprobación de fabricación y no incluye Gerber.

Los rótulos y contornos son ayudas de montaje. Una PCB local fresada puede entregarse sin máscara ni serigrafía. La vista del cobre desde abajo aparece espejada respecto de la vista superior: no espejar manualmente estos archivos para fabricar sin acordarlo con el operario.

## Licencias

Las filas de terminales y el agujero mecánico provienen de las bibliotecas oficiales de KiCad; ver `LICENCIA_HUELLAS.txt` y `ORIGEN_HUELLAS.md`. El puente de alambre tiene huella geométrica propia. Los componentes ESP e IMU completos no se sustituyen por otros chips del catálogo.
