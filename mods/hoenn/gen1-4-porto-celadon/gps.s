.syntax unified
.cpu arm7tdmi
.thumb
    mov r2, fp
    cmp r2, #96
    bne normal
    cmp r4, #9
    bne normal
    ldrh r3, [r7]
    subs r3, #7
    ldrh r2, [r5]
    subs r2, #7
    movs r0, #65
    movs r1, #29
    cmp r3, #50
    blo south
    cmp r2, #22
    blo south
    movs r1, #39
    subs r2, #18
    lsrs r2, r2, #2
    adds r0, r2
    cmp r0, #73
    bls show
    movs r0, #73
    b show
south:
    cmp r3, #5
    blt show
    subs r3, #5
    adds r1, #1
    cmp r1, #39
    blo south
show:
    lsls r1, r1, #8
    orrs r0, r1
    ldr r3, =0x0817b053
    bx r3
normal:
    ldr r3, =0x084f3b01
    bx r3
.ltorg
