.syntax unified
.cpu arm7tdmi
.thumb
@ Os acessos diretos calculam base + 1903*52*banco + 52*id.
@ Banco virtual para os IDs novos. Encaminhar os demais ao seletor da campanha.
.thumb_func
seletor:
    ldr r1,=1903
    subs r1,r0,r1
    cmp r1,#64
    bhs original
    movs r0,#140
    bx lr
original:
    ldr r3,=0x0851926d
    bx r3
.ltorg

.org 0x60
@ Retomar a cadeia do #335 e substituir só as células antigas da vista.
.thumb_func
refresh:
    push {r4,lr}
    movs r4,r0
    ldr r3,=0x0954bc01
    bl jump
    movs r0,r4
    ldr r1,=0x091dc000
    ldr r3,=0x08477d95
    bl jump
    pop {r4,pc}
jump:
    bx r3
.ltorg
