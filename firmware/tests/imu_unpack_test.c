#include "sidam_imu_unpack.h"
#include <assert.h>
#include <stdio.h>
// Prueba en PC de la referencia en C; la rutina en ensamblador se compara contra esta en la placa.
int main(void) {
 int16_t o[6];
 const uint8_t one_g[14]={0x08,0x00,0,0,0,0,0x12,0x34,0x00,0x10,0xFF,0xF0,0,0};
 assert(sidam_imu_unpack_ref(one_g,o)==2048u*2048u && o[0]==2048 && o[3]==16 && o[4]==-16 && o[5]==0);
 const uint8_t ext[14]={0x7F,0xFF,0x80,0x00,0xFF,0xFF,0xAB,0xCD,0x7F,0xFF,0x80,0x00,0x00,0x01};
 assert(sidam_imu_unpack_ref(ext,o)==32767u*32767u+32768u*32768u+1u);
 assert(o[0]==32767 && o[1]==-32768 && o[2]==-1 && o[3]==32767 && o[4]==-32768 && o[5]==1);
 const uint8_t zero[14]={0};assert(sidam_imu_unpack_ref(zero,o)==0);
 puts("Desempaquetado MPU6500: big-endian con signo, temperatura omitida, suma de cuadrados y rafaga en ceros correctos.");
}
