# Propuesta de carcasa y clip desmontable — 20 de noviembre de 2026

Separamos la carcasa de la PCB para revisar cada propuesta. Conservamos el cuerpo de 70 × 45 × 22 mm, tapa desmontable, botón lateral y cuatro soportes independientes para atornillar la PCB. Las medidas y posiciones de botón y USB siguen siendo provisionales.

## Clip, no rieles

Los rieles hembra pertenecen a la base comercial del casco. En la carcasa colocamos un clip macho desmontable. Sustituimos el clip geométrico simplificado por una adaptación de la geometría de meowCarrier, publicada por Shine-Bright-Meow bajo licencia MIT. El STEP, la licencia y la revisión exacta están en `../referencias/meowCarrier/`.

Fuente: https://github.com/Shine-Bright-Meow/meowCarrier — archivo `Printables/STEP/CASE_meowCarrier_503759_GoPro.step`, revisión `56a87cc2177052fdc1f3a5aafefb5958ffb9a98c`.

El autor lo describe como variante para arnés normal con buckle y distingue otras variantes. No lo consideramos un plano oficial universal ni prueba de compatibilidad con nuestra base.

## Adaptación

Extraemos el clip retirando la carcasa del autor y el resto de pared posterior, conservando sus brazos y pestañas. No escalamos la geometría del enganche. Añadimos un suplemento propio de 13 × 26 × 3 mm en la zona fija superior para tres tornillos; los agujeros ciegos no atraviesan el perfil de deslizamiento. Posiciones propuestas respecto del centro nominal: (-14,-8), (-14,8), (-8,0) mm. Diámetro piloto 1.6 mm en el suplemento y paso de 2.4 mm en la caja: son decisiones de diseño, no un patrón oficial GoPro; falta definir tornillo y apriete.

El clip adaptado mide aproximadamente 36.94 × 31.97 × 13 mm, incluido el suplemento. Añade 13 mm a los 22 mm de caja: envolvente nominal de 35 mm sin contar la base adhesiva ni salientes. Es más alto que los 6 mm aproximados comunicados para el clip del usuario. Preferimos reutilizar el comercial si podemos adaptar su fijación sin brazo voluminoso: no asumimos que tenga estos mismos agujeros.

## Comprobaciones y límites

El conjunto separado no presenta volumen compartido entre sus siete piezas. No se ha comprobado con la base física del usuario, no se han simulado esfuerzos, flexión ni retención. La revisión genérica FDM con PLA elimina los errores de paredes delgadas del recorte posterior y del suplemento (pared mínima final 1.7 mm), pero conserva una advertencia por voladizo; debe definirse orientación y soporte antes de imprimir. Esto no recomienda PLA para el clip final ni valida su resistencia. La carcasa mantiene advertencias por vanos de botón de 14 mm y USB de 10 mm sobre el puente recomendado de 5 mm.

No encargamos impresiones de prueba. Antes de fabricar: comparar con el clip real, comprobar accesibilidad de pestañas de liberación con la carcasa encima, revisar tornillos, aislamiento de batería y posible entrada de agua por las fijaciones. Resolver material y tolerancias con el servicio.

Modelo: `propuestas_separadas.py`, función `carcasa_propuesta`. Imagen: `../render/carcasa_propuesta_final.png`. El clip se muestra a un lado para entender el desmontaje; en uso va debajo de la caja, hacia la base del casco.
