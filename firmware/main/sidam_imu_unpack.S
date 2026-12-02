/*
 * SIDAM - desempaquetado de la rafaga del MPU6500 en ensamblador RISC-V (ESP32-C3, RV32IMC).
 *
 * uint32_t sidam_imu_unpack(const uint8_t burst[14], int16_t out[6]);
 *   a0 = burst  (entrada: AX AY AZ TEMP GX GY GZ, big-endian, 2 bytes por eje)
 *   a1 = out    (salida: 6 int16 sin temperatura)
 *   regresa en a0: ax^2 + ay^2 + az^2 (cuentas crudas)
 *
 * Por que en ensamblador: se ejecuta 100 veces por segundo sobre cada lectura del sensor.
 * Hace en un solo recorrido sin llamadas lo que en C son dos ciclos (conversion de bytes y
 * suma de cuadrados): extiende el signo del byte alto con un desplazamiento aritmetico,
 * combina con el byte bajo y usa la instruccion MUL de la extension M para los cuadrados.
 * Solo usa registros temporales (t0-t6) y de argumento, asi que no guarda nada en la pila
 * (convencion de llamada RISC-V: t* y a* los preserva quien llama).
 */
    .section .text.sidam_imu_unpack, "ax", @progbits
    .global  sidam_imu_unpack
    .type    sidam_imu_unpack, @function
    .align   2
sidam_imu_unpack:
    li      t3, 0               # t3 = suma de cuadrados del acelerometro
    li      t4, 0               # t4 = eje actual (0..6)
    li      t5, 7               # t5 = numero de ejes en la rafaga
    li      t6, 3               # t6 = eje de temperatura (se omite) y limite del acelerometro
.Leje:
    beq     t4, t6, .Lsiguiente # eje 3 = temperatura: no se guarda
    lbu     t0, 0(a0)           # byte alto (sin signo)
    lbu     t1, 1(a0)           # byte bajo (sin signo)
    slli    t0, t0, 24          # alto al bit 31 ...
    srai    t0, t0, 16          # ... y de regreso con signo: (int8)alto << 8
    or      t0, t0, t1          # valor int16 con signo extendido a 32 bits
    sh      t0, 0(a1)           # out[k] = valor
    addi    a1, a1, 2           # k++
    bge     t4, t6, .Lsiguiente # giroscopio (ejes 4..6): no suma cuadrados
    mul     t2, t0, t0          # cuadrado (extension M)
    add     t3, t3, t2          # acumula ax^2 + ay^2 + az^2
.Lsiguiente:
    addi    a0, a0, 2           # siguiente par de bytes
    addi    t4, t4, 1           # siguiente eje
    blt     t4, t5, .Leje
    mv      a0, t3              # valor de retorno
    ret
    .size   sidam_imu_unpack, .-sidam_imu_unpack
