.syntax unified
.cpu arm7tdmi
.thumb
    push {r4-r7}
    ldr r0, =0x030052cc
    ldr r0, [r0]
    ldrh r1, [r0, #4]
    ldr r2, =0x435f
    cmp r1, r2
    bne river
    @ A antiga grade de 8 colunas guardava 03ff na primeira casa externa.
    ldrh r2, [r0]
    cmp r2, #1
    blo resume
    cmp r2, #6
    bhi resume
    movs r3, #120
    subs r3, r2
    lsls r3, #1
    adds r3, #0x34
    ldrh r4, [r0,r3]
    ldr r3, =0x03ff
    cmp r4, r3
    bne recifes
    adds r0, #0x34
    movs r3, #128
    movs r2, #0
clear:
    stmia r0!, {r2}
    subs r3, #1
    bne clear
    b resume
river:
    ldr r2, =0x1d00
    cmp r1, r2
    bne resume
recifes:
    /* Atualizar apenas as cinco pedras antigas na janela. */
    ldrh r4, [r0]
    ldrh r5, [r0, #2]
    adds r0, #0x34
    adr r2, blocos
scan:
    ldrh r3, [r2]
    cmp r3, #0
    beq resume
    cmp r3, r1
    bne advance
    ldrb r6, [r2, #2]
    subs r6, r4
    cmp r6, #15
    bhs advance
    ldrb r7, [r2, #3]
    subs r7, r5
    cmp r7, #14
    bhs advance
    lsls r3, r7, #4
    subs r3, r7
    adds r3, r6
    lsls r3, r3, #1
    ldrh r6, [r0, r3]
    ldrh r7, [r2, #4]
    cmp r6, r7
    bne advance
    ldrh r6, [r2, #6]
    strh r6, [r0, r3]
advance:
    adds r2, #8
    b scan
resume:
    pop {r4-r7}
    ldr r3, =0x084f3701
    bx r3
.ltorg

.balign 4
blocos:
.byte 95,67,14,24
.hword 0x15f9,0x1170
.byte 95,67,14,25
.hword 0x15f9,0x1170
.byte 95,67,14,26
.hword 0x15f9,0x1170
.byte 0,29,7,24
.hword 0x15f9,0x1170
.byte 0,29,7,25
.hword 0x15f9,0x1170
.hword 0
.org 0x100
gps:
    ldrh r3, [r5]
    subs r3, #7
    cmp r4, #67
    bne normal
    mov r2, fp
    cmp r2, #95
    bne normal
    ldrh r2, [r7]
    subs r2, #24
    cmp r2, #2
    bhi normal
    cmp r3, #7
    blo normal
    cmp r3, #70
    bhi normal
    subs r3, #7
    lsls r2, r3, #2
    adds r0, r2, #0
    @ O rio nativo aponta x=17 na faixa superior e x=16 nas duas inferiores.
    ldrh r1, [r7]
    cmp r1, #24
    beq upper
    subs r0, r3
upper:
    adds r0, #32
    lsrs r0, #6
    adds r0, #13
    lsls r3, #1
    adds r2, r3
    adds r2, #32
    lsrs r2, #6
    adds r2, #70
    lsls r2, #8
    orrs r0, r2
    ldr r3, =0x0817b053
    bx r3
normal:
    bx lr
.ltorg
