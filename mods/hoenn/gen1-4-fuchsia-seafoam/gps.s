.syntax unified
.cpu arm7tdmi
.thumb

@ Continuação do GPS da 129. r0 = mapa, r1 = coluna, r2 = linha.
@ Manter a projeção anterior para todos os outros pontos.
    ldr r3, =0x2525
    cmp r0, r3
    beq route19
    adds r3, #1
    cmp r0, r3
    beq route20
    ldr r3, =0x4c2e
    cmp r0, r3
    beq port
    ldr r3, =0x5b0c
    cmp r0, r3
    beq junction
    ldr r3, =0x5f34
    cmp r0, r3
    beq junction
    ldr r3, =0x5b23
    cmp r0, r3
    beq junction
    ldr r3, =0x5b13
    cmp r0, r3
    beq inlet
    ldr r3, =0x0851fe51
    bx r3

@ O cais e a praia ficam na coluna 68. Só a saída leste, na
@ altura de Coast27, avança pela linha horizontal até a coluna 73.
route19:
    cmp r2, #39
    bhs south
    cmp r1, #2
    blo junction
    lsrs r2, r2, #3
    adds r2, #56
    lsls r0, r2, #8
    adds r0, #68
    bx lr
port:
    ldr r0, =0x3a44
    bx lr
south:
    cmp r1, #4
    blo west
    cmp r1, #15
    blo junction
    cmp r2, #47
    bhs junction
    subs r1, #14
    lsrs r1, r1, #1
    ldr r0, =0x3c44
    adds r0, r0, r1
    bx lr
west:
    ldr r0, =0x3d43
    bx lr
@ O pequeno braço que volta ao porto converge na mesma junção
@ da 34. A ilhota continua no primeiro pixel a leste dela.
inlet:
    cmp r1, #8
    blo junction
    cmp r1, #20
    bhs junction
    cmp r2, #16
    blo junction
    ldr r0, =0x3c45
    bx lr
junction:
    ldr r0, =0x3c44
    bx lr

@ Rota 20: acompanhar o canal de Cinnabar a Fuchsia. A aproximação
@ pelo sul da ilha fica em (50,61), a praia sob o ícone, em y=60.
route20:
    cmp r1, #56
    blo cinnabar
    cmp r1, #76
    bhs fuchsia
    subs r1, #56
    lsrs r1, r1, #3
    ldr r0, =0x3d32
    cmp r2, #12
    blo island
    cmp r1, #1
    blo add_x
    cmp r2, #17
    bhs add_x
island:
    ldr r0, =0x3c32
    b add_x
cinnabar:
    lsrs r1, r1, #2
    ldr r0, =0x3e24
    b add_x
fuchsia:
    subs r1, #76
    @ 44 colunas restantes ocupam os 15 pixels até x=67.
    movs r3, #11
    muls r1, r3
    lsrs r1, r1, #5
    ldr r0, =0x3d35
add_x:
    adds r0, r0, r1
    bx lr
.ltorg
