.syntax unified
.cpu arm7tdmi
.thumb
    mov r2, fp
    cmp r2, #96
    bne anterior
    cmp r4, #12
    bne anterior
    ldrh r3, [r7]
    subs r3, #7
    lsrs r3, #3
    movs r0, #65
    cmp r3, #8
    blo ponto
    movs r0, #64
ponto:
    adds r3, #40
    lsls r3, r3, #8
    orrs r0, r3
    ldr r3, =0x0817b053
    bx r3
anterior:
    ldr r3, =0x0846e001
    bx r3
.ltorg
