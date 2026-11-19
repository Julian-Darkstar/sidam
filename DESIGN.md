# Interfaz Android de prueba

Una pantalla de operación: encabezado SIDAM, estado de conexión, búsqueda y dispositivos encontrados, último evento y acciones de ensayo/audio. Español directo; nombres técnicos quedan en el registro desplegado al final. Usamos componentes Material y tipografía del sistema, superficies claras para el banco de pruebas con esquema oscuro según Android, botones de 48 dp mínimo y desplazamiento vertical para texto ampliado. El color de error identifica una interrupción, no afirma detección de accidentes.

La interfaz distingue «Solicitar evento de prueba», «Probar sonido» y «Detener sonido». Ningún control se denomina llamada ni cancelación de accidente hasta implementar esas funciones. El aviso de uso en primer plano debe verse sin abrir ajustes.

## Estado del detector en la pantalla
Conservamos el logo aprobado y la misma composición de la versión 0.2. Se añade un bloque de estado y dos controles explícitos de activación/desactivación junto a los ensayos. La prealerta y la cancelación permanecen antes de esos controles para que sigan visibles al aparecer. El texto diferencia simulación de patrón experimental del sensor, sin afirmar accidente confirmado.

## Prueba integrada sintética
El nuevo control indica que el detector procesa datos ficticios. El mensaje de prealerta conserva ese origen y no lo denomina lectura del sensor. Durante el procesamiento se permite detener la secuencia, sin mezclarlo con cancelación de una prealerta ya iniciada.

App 0.5: el control de activación se llama Activar ensayo físico suave; presenta parámetros reducidos y origen E en el estado y en los eventos. Conserva controles sintéticos y temporizador, sin cambios visuales de identidad.
