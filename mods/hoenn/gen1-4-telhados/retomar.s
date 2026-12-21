.syntax unified
.cpu arm7tdmi
.thumb
@ Aplicar primeiro a tabela do #312 e depois as colisões desta edição.
@ refresh troca só a palavra antiga na coordenada salva. O jogador não se move.
.thumb_func
start:
    push {r4,lr}
    movs r4,r0
    ldr r3,=0x08477d95
    bl jump
    movs r0,r4
    ldr r1,=0x0954b100
    ldr r3,=0x08477d95
    bl jump
    pop {r4,pc}
jump:
    bx r3
.ltorg
