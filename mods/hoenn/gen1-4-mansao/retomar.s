.syntax unified
.cpu arm7tdmi
.thumb
.thumb_func
retomar:
    push {r4,lr}
    ldr r3, =0x0954759d   @ Ever Grande, inclusive o warp pendente
    bl chamar
    cmp r0, #0
    bne fim
    ldr r4, =0x030052cc
    ldr r4, [r4]
    ldrh r1, [r4, #4]
    ldr r2, =0x0825
    cmp r1, r2
    beq rua
    ldr r2, =0x3560
    cmp r1, r2
    bne fim
    ldr r1, =0x1831       @ antigos objetos de Blaine (primeiro ou quinto)
    ldrb r2, [r4, r1]
    cmp r2, #0x34
    beq vizinho
    adds r1, #96
    ldrb r2, [r4, r1]
    cmp r2, #0x34
    bne fim
    ldrh r3, [r4]       @ sala da família conserva a posição
    ldrh r4, [r4, #2]
    b sala
vizinho:
    ldrh r3, [r4]
    ldrh r4, [r4, #2]
    cmp r3, #7
    bne sala
    cmp r4, #4
    bne sala
    adds r4, #1          @ novo morador ocupa (7,4)
sala:
    movs r0, #96
    movs r1, #53
    b entrar
rua:
    ldr r1, =0x186a       @ raio do Bill parado, 0x11 até #400
    ldrb r2, [r4, r1]
    cmp r2, #0x11
    bne fim
    ldrh r3, [r4]
    ldrh r4, [r4, #2]
    movs r0, #37
    movs r1, #8
    cmp r3, #16
    blo entrar
    cmp r3, #22
    bhi entrar
    cmp r4, #15
    blo predios
    cmp r4, #16
    bls calcada
    cmp r4, #17
    bne entrar
    cmp r3, #21
    bhi entrar
    b calcada
predios:
    cmp r3, #17
    blo entrar
    cmp r3, #21
    bhi entrar
    cmp r4, #14
    beq loja
    cmp r4, #8
    blo entrar
    cmp r4, #11
    bhi entrar
    b calcada
loja:
    cmp r3, #21
    beq entrar
calcada:
    movs r3, #14         @ calçada livre fora de telhados, paredes e aterro
    movs r4, #12
entrar:
    movs r2, #0
    subs r2, #1
    sub sp, #8
    str r4, [sp]
    ldr r4, =0x081a6b5d
    bl destino
    add sp, #8
    movs r0, #1
fim:
    pop {r4,pc}
destino:
    bx r4
chamar:
    bx r3
.ltorg
