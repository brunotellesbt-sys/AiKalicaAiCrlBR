@ Cartão local. Byte 14 = página nos dois bits baixos, seleção 0..8 acima.
.syntax unified
.cpu arm7tdmi
.thumb
.text
@ r3 = teclas novas. Preserva r2 e r3 para o caminho original de A/B.
poll:
    ldrb r0, [r6, #14]
    movs r1, #193
    lsls r1, #2
    tst r3, r1
    beq arrows
    movs r1, #3
    ands r0, r1
    lsls r1, r3, #22
    lsrs r1, #31
    adds r0, r1
    adds r0, #1
    cmp r0, #3
    blo store
    subs r0, #3
    b store
arrows:
    movs r1, #48
    ands r1, r3
    cmp r1, #16
    beq right
    cmp r1, #32
    bne ignore
    cmp r0, #4
    blo wrap
    subs r0, #4
    cmp r0, #4
    bhs store
wrap:
    adds r0, #32
    b store
right:
    adds r0, #4
    cmp r0, #36
    blo store
    subs r0, #32
store:
    strb r0, [r6, #14]
    movs r0, #1
    bx lr
ignore:
    movs r0, #0
    bx lr

.org 0x4a
page:
    ldrb r6, [r0, #14]
    movs r3, #3
    ands r6, r3
    adds r0, #17
    bx lr

.org 0x54
@ Mesmo buffer de janela e mesmas cores da contagem da página.
detail:
    push {r4-r7, lr}
    sub sp, #12
    movs r0, #192
    str r0, [sp]
    movs r0, #8
    str r0, [sp, #4]
    movs r0, #1
    movs r1, #17
    movs r2, #16
    movs r3, #128
    ldr r4, =0x0824d5a5
    bl call
    ldr r0, =0x0203b9d0
    ldr r0, [r0]
    ldrb r1, [r0, #14]
    lsrs r1, #2
    ldr r5, =0x084f3c70
    movs r2, #64
    cmp r1, #0
    beq draw
    cmp r1, #8
    bhi draw
    lsls r3, r6, #3
    adds r1, r3
    adds r0, #16
    ldrb r0, [r0, r1]
    movs r3, #26
    muls r1, r3
    adds r5, r1
    movs r1, r5
    movs r2, #24
    ldr r5, =0x084f3efa
    cmp r0, #0
    beq missing
    adds r5, #6
missing:
    bl print
    movs r2, #166
draw:
    movs r1, r5
    bl print
    movs r1, #2
    movs r0, #1
    add sp, #12
    pop {r4-r7, pc}
print:
    str r1, [sp, #8]
    str r7, [sp]
    movs r3, #1
    negs r3, r3
    str r3, [sp, #4]
    movs r3, #124
    movs r1, #0
    movs r0, #1
    ldr r4, =0x081950c5
call:
    bx r4
.ltorg
.org 0xe0
