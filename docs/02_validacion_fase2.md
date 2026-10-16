# Validación y entrega de fase 2

Estado actualizado al 16 de octubre de 2026: P01, P02, P03 y P05 cuentan con evidencia; P04, P06 y P07 siguen pendientes. Los criterios numéricos siguientes son propuestas internas del equipo para aceptación inicial, no resultados ni requisitos citados del anteproyecto.

## Secuencia de pruebas

| ID | Procedimiento | Criterio inicial | Evidencia |
|---|---|---|---|
| P01 | Arrancar con sensor conectado | Dirección 0x68/0x69, identidad admitida (0x68 para MPU6050 / 0x70 para MPU6500) y configuración verificada; sin error de inicio | Foto del cableado y captura de monitor |
| P02 | Dejar el módulo inmóvil sobre mesa 30 s | Datos continuos; mediana de magnitud de aceleración entre 0.85 y 1.15 g; media de cada giro con valor absoluto menor a 10 grados/s | CSV y gráfica |
| P03 | Orientar sucesivamente +X, -X, +Y, -Y, +Z, -Z hacia arriba; sostener 5 s cada posición | Cambia eje y signo de la componente dominante, aproximadamente ±1 g; registrar desviaciones | CSV y notas de orientación |
| P04 | Girar suavemente alrededor de cada eje, una prueba por eje | Giro correspondiente responde y cambia de signo al invertir movimiento | Tres CSV y gráficas |
| P05 | Comparar reposo antes/después de EMA | Desviación estándar filtrada menor que sin EMA por eje, descartando primer segundo; registrar valores, sin exigir porcentaje inventado | Tabla numérica y gráfica |
| P06 | Capturar 60 s sin movimiento | Mediana de intervalo entre filas cercana a 20 ms (propuesta 15–25 ms); registrar cantidad de huecos >40 ms y errores I2C; objetivo cero errores | CSV y salida serial |
| P07 | Arrancar sin sensor, cortando USB antes de quitar cables | Mensaje de inicialización fallida y ausencia de mediciones; restaurar conexión y reiniciar | Captura del diagnóstico |

Usar movimientos manuales suaves sobre mesa; esta fase no necesita golpes ni caídas. Sujetar el módulo para no confundir cables sueltos con ruido del sensor. No medir ruido mientras se mueve. Si falla un criterio, conservar la evidencia y explicar diagnóstico, ajuste y repetición.

## Cálculos para el informe

- Magnitud: `sqrt(ax_g² + ay_g² + az_g²)`. Incluye gravedad.
- Sesgo del giroscopio: media por eje durante reposo.
- Ruido: desviación estándar por eje durante el mismo tramo de reposo, sin primer segundo.
- Intervalo: diferencia entre timestamps consecutivos; reportar mediana y máximo.
- Atenuación: `100 * (1 - std_filtrada / std_sin_EMA)`; si std sin EMA es cero, no calcular porcentaje.

## Paquete de entrega

1. Código de firmware y configuración de destino.
2. Diagrama o tabla de conexiones y fotografía del montaje real.
3. Explicación de registros, conversiones y filtro (guía de puesta en marcha).
4. Al menos una captura de reposo y movimientos con CSV y gráficas comparativas.
5. Bitácora con resultados reales, responsables, fecha y limitaciones.

## Guion de demostración

Mostrar conexión y explicar SDA/SCL; arrancar y verificar identidad; mostrar reposo, inclinar y girar por ejes; comparar curvas sin EMA y filtradas; explicar gravedad y retardo del filtro; cerrar con qué está validado y qué pasa a fase 3.

## Cierre de fase 2

Para presentar la fase se debe adjuntar evidencia reproducible de adquisición I2C, seis canales, filtrado y visualización, indicando qué pruebas fueron ejecutadas y cuáles siguen pendientes. P03 (seis caras) es una caracterización adicional propuesta, no un requisito explícito del cronograma; si queda parcial, documentar las posiciones observadas sin afirmar calibración completa. El código compilado por sí solo no demuestra la adquisición física. La detección de accidentes y BLE quedan fuera de esta entrega.

Para obtener las métricas de una captura inmóvil:

```bash
python herramientas/analizar.py evidencias/reposo_02.csv
```

El análisis descarta el primer segundo para calcular ruido y sesgos. Los errores I2C deben revisarse también en el monitor, pues el CSV solo conserva mediciones válidas.
