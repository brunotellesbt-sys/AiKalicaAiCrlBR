.syntax unified
.cpu arm7tdmi
.thumb

@ A grade de Surf ocupa a mesma coluna do traço, inclusive no lado
@ oeste do canal. A partir da curva o traço contorna o ícone da cidade.
.global gps
gps:
    ldr r3, =0x5d47
    cmp r0, r3
    bne prior
    lsrs r3, r2, #3
    adds r3, #87
    lsls r0, r3, #8
    adds r0, #140
    cmp r2, #22
    blo done
    adds r0, #1
done:
    bx lr
prior:
    ldr r3, =0x0926a0a9
    bx r3
.ltorg

@ Manter a posição na bateria. Renovar apenas a janela salva perto
@ da antiga barreira, depois dos tratamentos de Continue anteriores.
.global resume
resume:
    push {r4, lr}
    movs r4, r0
    ldr r3, =0x09545e21
    bl invoke
    ldrh r0, [r4, #4]
    ldr r1, =0x475d
    cmp r0, r1
    bne coast
    ldrh r0, [r4, #2]
    cmp r0, #24
    blo exit
    b clear
coast:
    ldr r1, =0x045e
    cmp r0, r1
    beq clear
    ldr r1, =0x055e
    cmp r0, r1
    beq clear
    cmp r0, #8
    bne exit
    ldrh r0, [r4]
    cmp r0, #32
    blo exit
    ldrh r0, [r4, #2]
    cmp r0, #54
    blo exit
clear:
    adds r4, #0x34
    movs r1, #210
    movs r0, #0
loop:
    strh r0, [r4]
    adds r4, #2
    subs r1, #1
    bne loop
exit:
    pop {r4, pc}
invoke:
    bx r3
.ltorg

.section .camera, "ax"
.global camera
@ Somente em células indefinidas. Preservar grade, colisão e altura.
@ r4 e r6 incluem as sete casas de margem da câmera.
camera:
    push {r0-r3}
    ldr r0, =0x02001aa0
    ldr r0, [r0]
    @ Por cima da conexão leste da cidade fica o mesmo recife da 85.
    ldr r1, =0x092da4e4
    cmp r0, r1
    bne north
    cmp r6, #58
    blo fallback
    cmp r6, #68
    bhs fallback
    cmp r4, #47
    beq reef
    cmp r4, #54
    bne fallback
reef:
    ldr r0, =0x1f9
    b draw
north:
    ldr r1, =0x094c7044
    cmp r0, r1
    bne fallback
    subs r1, r4, #7
    subs r2, r6, #7
    cmp r2, #26
    blt fallback
    cmp r1, #28
    bge ocean
    cmp r2, #56
    blt fallback
    cmp r1, #19
    bge ocean
    @ O canto sudoeste da 85 vê Ever Grande através de Coast04.
    @ (19,56) da 85 = (0,0) de Coast04 = (40,61) da cidade.
    adds r1, #21
    adds r2, #5
    movs r3, #40
    muls r2, r3
    adds r1, r2
    lsls r1, #1
    ldr r0, =0x092d8be4
    ldrh r0, [r0, r1]
    b draw
ocean:
    ldr r0, =0x170
draw:
    add sp, #16
    ldr r3, =0x08151725
    bx r3
fallback:
    pop {r0-r3}
    ldr r3, =0x0846dc61
    bx r3
.ltorg
