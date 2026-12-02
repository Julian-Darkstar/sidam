#pragma once
#include <stdint.h>
/*
 * Desempaquetado de la lectura en rafaga del MPU6500 (registros 0x3B..0x48, 14 bytes):
 * AX AY AZ TEMP GX GY GZ, cada uno de 16 bits en orden big-endian (byte alto primero).
 * Escribe los 6 ejes (sin temperatura) como int16 en out[0..5] y devuelve
 * ax^2 + ay^2 + az^2 en cuentas crudas (cabe en 32 bits sin signo: 3 * 32768^2 < 2^32).
 * La suma permite descartar en una sola comparacion rafagas invalidas: un acelerometro
 * real nunca mide 0 g en los tres ejes a la vez (al menos la gravedad), asi que 0 indica
 * una lectura I2C fallida (bus en ceros).
 *
 * sidam_imu_unpack:     implementacion en ensamblador RISC-V (RV32IMC), sidam_imu_unpack.S
 * sidam_imu_unpack_ref: referencia en C para la autoprueba y las pruebas en PC.
 */
uint32_t sidam_imu_unpack(const uint8_t burst[14], int16_t out[6]);
uint32_t sidam_imu_unpack_ref(const uint8_t burst[14], int16_t out[6]);
