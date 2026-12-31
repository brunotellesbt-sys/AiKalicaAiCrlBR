@ Trechos locais de JourneyGalacticObjectVisible. Base 0x08175206.
@ Chega aqui apenas um objeto com script na sala 83.21.
.syntax unified
.cpu arm7tdmi
.thumb
normal:
.org 0x20
oculto:
.org 0x40
    mov r3, r8
    cmp r3, #6
    bhi oculto
    movs r1, #0x3c  @ Fases 2 a 6, ocultar os quatro comandantes
    cmp r3, #2
    bhs testar
    movs r1, #0xa4  @ Fase 1, ocultar 2, 5 e 7
    cmp r3, #1
    beq testar
    movs r1, #0xc0  @ Fase 0, ocultar 6 e 7
testar:
    ldrb r2, [r7]
    b filtrar
.org 0x94
filtrar:
    lsrs r1, r2
    lsls r1, r1, #31
    bmi oculto
    b normal
