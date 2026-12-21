.syntax unified
.cpu arm7tdmi
.thumb
@ A vista do #343 já aplica as trocas do #336. Cada banco regional
@ tem seu próprio dicionário de pares de 8 bits.
.thumb_func
vista:
    push {r4,lr}
    movs r4,r0
    ldr r3,=0x084ec3d9
    bl chamar
    movs r0,r4
    ldr r1,=0x091da000
    ldr r3,=0x08477d95
    bl chamar
    movs r0,r4
    ldr r1,=0x091db480
    ldr r3,=0x08477d95
    bl chamar
    pop {r4,pc}
chamar:
    bx r3
.ltorg
