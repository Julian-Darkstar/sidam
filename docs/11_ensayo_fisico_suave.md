# Ensayo físico con umbrales reducidos

19 de noviembre de 2026. Firmware fase-3-ensayo-06 y app 0.5. Preparamos este modo para comprobar la ruta sensor real → detector → BLE → Android → cancelación con movimientos manuales suaves. No valida accidentes ni sustituye una caracterización del montaje.

## Parámetros y separación de evidencias

| Condición | Perfil original | Ensayo físico suave |
|---|---:|---:|
| Magnitud de aceleración, incluida gravedad | ≥3.0 g | ≥1.20 g |
| Magnitud de giro corregido por sesgo | ≥120 grados/s | ≥30 grados/s |
| Ventana de giro desde candidato | 1.5 s | 1.5 s |
| Reposo final continuo | 1.5 s | 1.5 s |
| Tiempo máximo de secuencia | 5 s | 5 s |
| Pausa entre reconocimientos | 10 s | 10 s |

Conservamos estimación de sesgo inicial, criterios de reposo (0.85–1.15 g, giro corregido menor de 8 grados/s y cambio entre vectores consecutivos menor de 0.06 g), controles de datos faltantes y saturación. Conservamos también rangos de adquisición ±8 g y ±1000 grados/s, 100 Hz nominales y prealerta de 15 segundos. Un pico puede abrir candidato, pero no basta para iniciar la prealerta.

Los umbrales menores son parámetros de ensayo propuestos, todavía sin ajuste experimental. No garantizan que cualquier movimiento suave active el detector. Inclinar despacio solamente cambia la dirección de la gravedad y no necesariamente aumenta su magnitud hasta 1.20 g. Si el ensayo no se completa, revisaremos datos antes de cambiar el procedimiento; no aumentaremos la fuerza del movimiento para buscar una alerta.

La app ofrece Activar ensayo físico suave y envía ARM_SOFT. La placa arranca con detector desactivado; ARM conserva el perfil original para pruebas técnicas y no es el botón de activación de esta versión. DISARM desactiva cualquiera. La generación de configuración evita aplicar resultados pendientes de otro perfil. Las recalibraciones por pérdida de datos, ruido o saturación conservan el perfil seleccionado.

El detector informa R:E_CAL, R:E_READY y los demás estados con E_ durante el ensayo. La prealerta usa E:id:PRE:segundos; conserva E al cancelar, vencer y consultar después de reconectar. Así no confundimos esta evidencia con D (sensor con perfil original), T (entradas sintéticas) o S (inicio directo de prealerta). La app muestra Prealerta de ensayo físico suave. El CSV serial conserva unidades físicas y lecturas reales, sin insertar entradas ficticias.

## Procedimiento

1. Instalar app 0.5 y conectar a SIDAM-F3 con firmware 06. Cerrar otras conexiones BLE y volver a vigilancia si había una alerta previa.
2. Apoyar el montaje y comprobar que los módulos y cables estén sujetos, con holgura en el USB. No añadir batería ni cambiar conexiones para este ensayo.
3. Iniciar registro de pantalla del teléfono. Pulsar Activar ensayo físico suave y dejar el montaje inmóvil hasta ver Ensayo físico suave junto a esperando una secuencia.
4. Sujetar la base completa y hacer un desplazamiento corto y suave acompañado de una inclinación moderada; después apoyarla suavemente y dejarla inmóvil al menos dos segundos. No golpear, dejar caer ni sacudir bruscamente. No utilizar el montaje sobre una persona o en circulación.
5. Si aparece Prealerta de ensayo físico suave, cancelar antes de cero y esperar Cancelación confirmada por la placa. Guardar el video. Si no aparece, detenerse y conservar lo observado para revisar lecturas; no asumir fallo ni realizar movimientos más fuertes.
6. Pulsar Desactivar detección al terminar. Repetir reposo e inclinación lenta como controles separados cuando revisemos el primer intento; no declarar tasas de precisión a partir de una prueba.

Para conservar datos físicos completos se puede usar la herramienta de captura continua existente con un nombre nuevo de CSV y PNG, sin otro monitor serial abierto. Registrar al mismo tiempo el perfil y la acción en el video; la herramienta conserva solo filas CSV válidas, por lo que los errores I2C requieren registro de consola separado. Los umbrales se aplican antes del filtro EMA: las columnas sin EMA son las relevantes, aunque existe filtrado interno del sensor.

## Verificación y límites

Las pruebas automatizadas usan entradas sintéticas y comprueban que una secuencia de 1.25 g y giro corregido de 40 grados/s activa únicamente el perfil suave, que giro aislado y aceleración sin giro no completan el patrón, que las recuperaciones conservan el perfil y que los mensajes E se distinguen de D/S/T y permiten cancelar. La ejecución física y las capturas del nuevo modo siguen pendientes hasta recibirlas.

La práctica independiente de Bluetooth y el documento compartido no se modifican. Este registro alimentará la entrega final de fase 3 cuando concluya la integración.

## Resultado del primer ensayo físico documentado

Recibimos el 19 de noviembre un video de 85.784 s donde se observa movimiento manual de la base y la app conectada con el perfil suave. Los estados visibles incluyen candidato de aceleración y comprobación de inmovilidad. En el fotograma de 63 s se observa Prealerta de ensayo físico suave; en el de 65 s, Cancelación confirmada por la placa; en el de 67 s, Vigilancia. Conservamos video y fotogramas en evidencias/fase3/ensayo_fisico_suave/.

El detector permanece activo tras cancelar y, después de nuevos movimientos, aparece otra prealerta al final (fotograma de 84 s). El video termina sin mostrar su resolución. Esta segunda activación no se presenta como un ensayo independiente con mediciones propias.

Comprobamos visualmente el recorrido positivo con sensor real y perfil reducido, incluyendo cancelación y retorno a vigilancia. No contamos con CSV sincronizado para verificar amplitudes o tiempos del algoritmo ni cuantificar precisión. Los umbrales son configuración conocida; no son mediciones del movimiento filmado. La revisión visual no verifica audio. El perfil original y la detección de accidentes siguen sin validación física. No se requieren movimientos de mayor fuerza para cerrar esta comprobación de integración.
