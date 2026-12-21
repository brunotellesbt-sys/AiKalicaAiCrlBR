.syntax unified
.cpu arm7tdmi
.thumb
.text
@ O eixo norte/sul liga as Rotas 127 e 129. O braço leste alcança
@ Ever Grande. Cada casa da posição corresponde a 2x2 pixels no zoom.
position:
    cmp r0,#43
    beq route
    ldr r3,=0x0851ed01
    bx r3
route:
    cmp r1,#80
    blo vertical
    cmp r2,#7
    blo north
    cmp r2,#33
    blo east
    cmp r1,#103
    bhs east
    ldr r0,=0x5f80
    bx lr
north:
    ldr r0,=0x5e80
    bx lr
vertical:
    lsrs r2,r2,#3
    lsls r2,r2,#8
    ldr r0,=0x5d80
    adds r0,r2
    bx lr
east:
    lsrs r1,r1,#3
    ldr r0,=0x6076
    adds r0,r1
    bx lr
.ltorg
