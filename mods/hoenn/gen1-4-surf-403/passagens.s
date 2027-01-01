.syntax unified
.cpu arm7tdmi
.thumb

@ O marcador da 129 percorre a faixa superior até a junção da 90.
.global gps
gps:
    cmp r0,#44
    bne previous
    lsrs r1,#3
    ldr r0,=0x6077
    adds r0,r1
    bx lr
previous:
    ldr r3,=0x084ebd01
    bx r3
.ltorg

@ Chamada original do Continue da Rota 90. A 91 conserva a recuperação
@ do #357. Nas passagens reabertas basta renovar a janela da câmera.
.global resume
resume:
    push {r4,lr}
    ldr r3,=0x0851fd41
    bl invoke
    ldr r4,=0x030052cc
    ldr r4,[r4]
    ldrh r0,[r4,#4]
    ldrh r1,[r4]
    ldrh r2,[r4,#2]
    ldr r3,=0x315e
    cmp r0,r3
    bne check
    ldr r3,=0x084ebda1
    bx r3
check:
    @ A última fileira da antiga curva foi deslocada 33 colunas.
    ldr r3,=0x3e5e
    cmp r0,r3
    bne scan
    cmp r2,#7
    bne scan
    cmp r1,#7
    bhi scan
    adds r1,#33
    ldr r3,=0x084ebdf3
    bx r3
scan:
    adr r3,refresh_maps
next:
    ldrh r2,[r3]
    cmp r2,#0
    beq done
    adds r3,#2
    cmp r2,r0
    bne next
    ldr r3,=0x084ebe0f
    bx r3
done:
    pop {r4,pc}
invoke:
    bx r3
.align 2
refresh_maps:
    .hword 0x195e,0x3e5e,0x3b5e,0x2c00,0x1b5e,0x4a5e,0x435e
    .hword 0
.ltorg

@ r4 aponta para SaveBlock1. Devolver y em r2 e o carry do limite
@ de recuperação de #308, preservando r0 e r1 do chamador.
.global pier
pier:
    ldrh r2,[r4,#2]
    cmp r2,#33
    blo back
    cmp r2,#38
    bhi back
    ldrh r3,[r4]
    cmp r3,#47
    bhi back
    push {r0,r1}
    movs r0,#48
    muls r0,r2
    adds r0,r3
    lsls r0,#1
    ldr r1,=0x0937cb98
    ldrh r0,[r1,r0]
    movs r1,#12
    lsls r1,#8
    ands r0,r1
    cmp r0,#1
    pop {r0,r1}
back:
    bx lr
.ltorg
