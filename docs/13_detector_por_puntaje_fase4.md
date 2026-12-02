# Detector por puntaje (fase 4, firmware `fase-4-puntaje-10`)

Fecha: 1 de diciembre de 2026. Estado: compilado y validado con pruebas sintéticas en PC; pendiente de cargar y de pruebas físicas.

## Qué se investigó

Cardo Systems no publica el algoritmo de detección de choques del PACKTALK PRO. Lo público es:
- la unidad mide con sensores inerciales (acelerómetro y giroscopio);
- la app del teléfono compara los datos con umbrales de impacto, y la nube envía un SMS con la ubicación;
- hay una cuenta regresiva que se cancela con un botón o con la voz;
- el firmware 4.7 redujo las falsas alertas al ponerse y quitarse el casco.

Fuentes: soporte y blog de Cardo, reseñas de Bennetts e It's Better on the Road.

El algoritmo público más concreto que encontramos es la patente de Livall **US10897947B2**. Combina:
1. caída libre (|a| < 0,54 g durante 450 ms);
2. colisión (> 2 g durante 400 ms);
3. quietud posterior (11 s).

Otras referencias:
- Apple: acelerómetro de hasta 256 g, porque los choques superan los 100 g.
- La patente US10390579: valida el pulso de choque solo si dura 30 ms o más.
- Los umbrales de giro y de cambio de ángulo de Bourke et al.

## Qué cambió en SIDAM

| Aspecto | FW 08/09 | FW 10 |
|---|---|---|
| Rango del sensor | ±8 g, ±1000 °/s | **±16 g, ±2000 °/s** (menos saturación en impactos reales) |
| Decisión | Y rígido: brusco + giro + 1,5 s suave | **Puntaje**: varias señales suman y dispara al llegar al mínimo |
| Golpe directo sin giro | No disparaba | Dispara si el impacto es fuerte (≥ 8 g o satura) y hay suficiente evidencia |
| Bache o golpecito aislado (1 muestra) | Disparaba si seguía movimiento suave | Se descarta (puntaje 4 < 5) |
| Registro | Solo el estado | Cada patrón evaluado se publica como `F:` con su puntaje y sus señales |

**Ventana de evaluación (ajuste del 1-dic tras pruebas físicas):** antes se exigían 1,5 s seguidos de movimiento suave dentro de 5 s. Si el casco seguía rodando o alguien lo levantaba, el golpe se descartaba aunque fuera fuerte.

Ahora el patrón se evalúa en cuanto haya calma o, a más tardar, **6 s después del impacto**, y la calma solo suma un punto.

- Un golpe fuerte con giro dispara aunque no haya calma (6 ≥ 5).
- Un golpe moderado seguido de movimiento normal no dispara (3).

### Puntaje

| Señal | Puntos | Perfil original | Ensayo suave |
|---|---|---|---|
| Impacto sobre el umbral (base) | 2 | ≥ 3 g | ≥ 1,2 g |
| Impacto fuerte o saturado | +1 | ≥ 8 g | ≥ 2,5 g |
| Impacto sostenido (≥ 3 muestras, ≥ 30 ms) | +1 | | |
| Giro con el impacto (en 1,5 s) | +1 | ≥ 120 °/s | ≥ 30 °/s |
| Giro alto | +1 | ≥ 300 °/s | ≥ 90 °/s |
| Caída libre previa (\|a\| < 0,5 g ≥ 100 ms, en los 1,5 s antes) | +1 | | |
| Cambio de orientación respecto a la gravedad previa | +2 si ≥ 45°, +1 si ≥ 25° | | |
| Quietud en el tramo suave (\|a−1 g\| < 0,1 g y < 15 °/s) | +1 | | |
| Calma: 1,5 s de movimiento suave tras el impacto | +1 (ya no es requisito) | | |
| **Disparo** | | **≥ 5** | **≥ 4** |

Sin giro, el patrón solo continúa si el impacto es fuerte. Esto conserva el rechazo de aceleraciones moderadas sin giro.

### Mensaje `F:` en la característica del detector

Formato: `F:<puntaje>:<pico g×10>:<giro máx °/s>:<inclinación °>:<banderas hex>`. Las banderas son: 1 disparo, 2 saturación, 4 caída libre, 8 quietud, 16 giro, 32 descartado sin giro, 64 evaluado al cerrar la ventana sin calma. Ocupa 20 bytes o menos, así que cabe en el MTU por defecto. La app 0.8 lo muestra en Inicio y en el registro.

## Sin calibración al activar

Antes, al activar el detector había que dejar el casco quieto unos 2 s para estimar el sesgo del giroscopio. El equipo lo consideró poco práctico. Desde el FW 10 funciona así:

- El detector arranca **directo en vigilancia** con el sesgo guardado en la NVS de la placa (clave `sidam/gyro_bias`). Si no hay sesgo guardado, usa el medido tras resoldar el módulo: (−8,82; 0,05; −9,66) °/s.
- **Refinamiento automático:** cada vez que el casco queda quieto ~2 s por casualidad, el promedio de ese tramo reemplaza al sesgo. Para contar como quieto, la desviación por eje debe ser menor de 1,5 °/s y |a| debe estar entre 0,85 y 1,15 g. Sobre una mesa o al detenerse ocurre solo.
- El sesgo refinado se guarda solo si cambió más de 0,5 °/s, y como máximo una vez por minuto, para no desgastar la flash.

## Pruebas (sintéticas, `firmware/tests/detector_test.c`)

- Pico aislado de 3,5 g con giro y luego movimiento normal: **se descarta**, con puntaje 4.
- Casco que cae: 400 ms de caída libre, impacto que satura 16 g, 600 °/s, queda de lado y quieto. **Dispara**, con puntaje ≥ 10 y una inclinación mayor de 80°.
- Golpe directo de 9 g sin giro y el casco queda inclinado 53°: **dispara**.
- Impacto moderado sin giro (3,5 g): se descarta a los 1,5 s.
- Ensayo suave de 1,2 g con giro y movimiento suave: **sigue disparando**.
- Sesgo conocido: READY inmediato, el patrón dispara justo después de activar, una deriva de 3 °/s se corrige en un reposo casual y no se refina en movimiento.
- Se conservan todas las pruebas anteriores: sesgo, huecos, saturación, enfriamiento, REPLAY y botón.

## Pendiente (pruebas físicas)

- Grabar patrones etiquetados con el casco puesto: ponerse y quitarse el casco, cabeceos, vistazos, golpecitos, baches y casco que cae al suelo. Ajustar los umbrales con los valores `F:` registrados.
- Opcional, en la app: usar la velocidad del GPS del teléfono como contexto. Si el teléfono estaba quieto, un casco que cae no sería un choque. Así lo hacen Apple y Google, y es justo el caso que Cardo corrigió en el firmware 4.7.

## Calibración con la sesión física del 1-dic (dispositivo en la mano, sin casco)

| # | Movimiento | Pico | Giro máx. | Inclinación | FW 10 previo | Con el ajuste |
|---|---|---|---|---|---|---|
| 1 | Caída de ~1 m sobre cama | 21,0 g (sat.) + caída libre | 1650 °/s | 14° | dispara | dispara |
| 2 | Rodar sobre la cama | 6,9 g | 2169 °/s (sat.) | 165° | dispara | dispara |
| 3 | Giro rápido de muñeca | 4,2 g | 2129 °/s (sat.) | 36° | **dispara (falso)** | no dispara |
| 4 | Giro rápido de muñeca | 3,9 g | 474 °/s | 2° | **dispara (falso)** | no dispara |
| 5 | Golpecito | 5,8 g | 139 °/s | 7° | no dispara | no dispara |
| 6 | Asentar en la mesa | 3,4 g | 149 °/s | 17° | no dispara | no dispara |
| 7 | Caída de ~1 m (repetición) | 22,3 g (sat.) + caída libre | 1081 °/s | 86° | dispara | dispara |
| 8 | Giro rápido de muñeca (repetición) | 3,1 g | 1507 °/s | 3° | **dispara (falso)** | no dispara |
| 9 | Rodar (repetición) | 10,1 g | 1299 °/s | 111° | dispara | dispara |

Resultado: de 6/9 aciertos (3 falsos positivos) se pasa a 9/9.

**Ajustes:**
1. **Requisito de consecuencia** (perfil normal): además del puntaje ≥ 5 se exige golpe fuerte (≥ 8 g o acelerómetro saturado), caída libre previa o inclinación final ≥ 45°. Un giro rápido que regresa a la misma orientación no es un choque.
2. **La saturación del giroscopio ya no cuenta como "impacto fuerte"**: solo suma como giro alto. Antes un giro de muñeca de 2000 °/s ganaba el punto de "fuerte o saturado" sin golpe real.
3. La orientación de referencia se toma también del reposo inicial, para medir la inclinación aunque no haya habido reposo después de activar.

**Pendiente:** repetir la sesión con el dispositivo montado en el casco (más de 1 kg). Los picos serán menores; vigilar que las caídas reales sigan cumpliendo el requisito de consecuencia.

## Sesión con el dispositivo montado en el casco (1-dic, 21:28)

| # | Movimiento | Pico | Giro máx. | Inclinación | Regla previa | Regla final |
|---|---|---|---|---|---|---|
| 1 | Ponerse / quitarse el casco | 3,2 g | 125 °/s | 59° | **dispara (falso)** | no dispara |
| 2–3 | Movimientos de cabeza | 3,1 g | 448 °/s | 17° | no | no |
| 4 | Golpecito | 4,5 g | 95 °/s | 0° | no | no |
| 5 | Dejarlo de golpe en la mesa | 4,9 g | 387 °/s | 9° | no | no |
| 6 | Caída de ~1 m sobre la cama | 10,6 g + caída libre | 565 °/s | 117° | dispara | dispara |
| 7 | Rodar sobre la cama | 3,7 g | 806 °/s | 46° | dispara (margen de 1°) | dispara |

Montado, los picos bajan mucho: rodar da 3,7 g contra 10,1 g con el dispositivo suelto. Por eso la inclinación pesa más que el golpe.

**Ajuste final:** la inclinación cuenta como consecuencia solo si hubo **giro alto (≥ 300 °/s)**, y el umbral bajó de 45° a **40°**. Quitarse el casco inclina, pero gira despacio (125 °/s); una rodada gira rápido (806 °/s).

## Recorrido en moto (2-dic-2026, 08:59–09:25, FW fase-4-ota-11)

| Indicador | Resultado |
|---|---|
| Duración con el detector activo | 26 min (08:59:21–09:25:15) |
| Reportes de salud | 312 (cada 5 s), 0 % de lecturas perdidas, 0 reinicios del sensor |
| Desconexiones BLE durante el recorrido | 0 |
| Candidatos evaluados (topes, baches, frenadas) | 15 |
| Descartados correctamente | 14 |
| Falsos positivos | **1** (09:12:31) |
| Cancelación del falso positivo | botón del casco a los 8,7 s; voz por el intercomunicador |
| Pico máximo durante el recorrido | 6,9 g (sin disparo) |

**Causa del falso positivo** (`F:5:34:158:1:15`: golpe de 3,4 g, 158 °/s, inclinación 1°, **caída libre**): un tope dejó el casco un instante casi sin gravedad (≥ 100 ms por debajo de 0,5 g) y luego dio un golpe moderado. La caída libre sumó un punto y además contaba como consecuencia. A las 09:11:44 pasó lo mismo con 4,0 g, aunque ese no llegó al puntaje.

**Ajuste (FW `fase-4-moto-12`):** la caída libre cuenta como consecuencia solo si el golpe posterior es de al menos 6 g. Las caídas reales medidas dieron entre 10,6 y 22 g; en la moto, los topes con ingravidez dieron entre 3,4 y 4,0 g. Con la regla nueva, los 15 candidatos del recorrido se descartan y todos los disparos reales de las sesiones anteriores se mantienen.

### Contraste con la telemetría de la GoPro

La GoPro grabó su propio acelerómetro y giroscopio (200 Hz) y su GPS (18 Hz). Se extrajeron con `herramientas/gopro_telemetria.py` al archivo `docs/evidencias_fase4_2026-12-02_moto/gopro/telemetria_gopro.csv`. La hora UTC del GPS fija el inicio del video a las **08:58:07.8** (hora local) con una dispersión de 2 s, así que video y bitácora quedan sincronizados sin depender de la pantalla del teléfono.

| Hora SIDAM | Resultado SIDAM | Pico SIDAM | Pico GoPro (8 s previos) | Velocidad GPS |
|---|---|---|---|---|
| 09:03:09 | descartado | 5,9 g | 6,7 g | 38,6 km/h |
| 09:12:08 | descartado | 3,9 g | 7,0 g | 57,2 km/h |
| **09:12:31** | **dispara (falso)** | **3,4 g** | **3,5 g** | **39,8 km/h** |
| 09:15:42 | descartado | 3,6 g | 7,1 g | 60,1 km/h |
| 09:20:56 | descartado | 6,9 g | 5,9 g | 35,9 km/h |

En la falsa alarma, la GoPro mide un golpe moderado igual al de SIDAM (3,5 g contra 3,4 g) a 40 km/h, lo que confirma que fue un tope y no un error del sensor. En el resto del recorrido hubo golpes de hasta 7 g en la GoPro sin que SIDAM disparara. La GoPro va montada en otro punto, por eso sus picos no coinciden exactamente. Velocidad máxima: 60 km/h; promedio en movimiento: 26 km/h.

El video con el panel de telemetría (velocidad, aceleración y giro de la GoPro, gráfica de 12 s y eventos de SIDAM) se generó con `herramientas/overlay_sidam.py`. El panel no muestra coordenadas GPS.
