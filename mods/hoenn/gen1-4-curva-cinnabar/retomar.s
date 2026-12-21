.syntax unified
.cpu arm7tdmi
.thumb
@ Primeiro aplicar o #330. Atualizar também a vista salva junto à curva.
.thumb_func
start:
    push {r4,lr}
    movs r4,r0
    ldr r3,=0x0954b801
    bl jump
    movs r0,r4
    ldr r1,=0x0954bd00
    ldr r3,=0x08477d95
    bl jump
    pop {r4,pc}
jump:
    bx r3
.ltorg
