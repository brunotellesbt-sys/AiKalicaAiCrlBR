.syntax unified
.cpu arm7tdmi
.thumb

/* The #254 plank at (4,15) had two levels. Move the pedestrian one
 * step inland before #256 runs. A swimmer at this position stays put. */
    push {r4-r7}
    ldr r0, =0x030052cc
    ldr r0, [r0]
    ldrh r1, [r0, #4]
    ldr r2, =0x1e00
    cmp r1, r2
    beq ledges
    ldr r2, =0x2600
    cmp r1, r2
    beq ledges
    ldr r2, =0x0825
    cmp r1, r2
    bne resume
    ldrh r1, [r0]
    cmp r1, #4
    bne resume
    ldrh r1, [r0, #2]
    cmp r1, #15
    bne resume
    ldr r2, =0x34 + 2 * (7 * 15 + 7)
    ldrh r1, [r0, r2]
    ldr r3, =0xf3f8
    cmp r1, r3
    bne resume

    ldr r2, =0x02001590
    movs r6, #2
objects:
    movs r3, #16
actor:
    ldrb r7, [r2]
    lsrs r7, r7, #1
    bcc next
    ldrb r7, [r2, #8]
    cmp r7, #255
    bne next
    ldrb r7, [r2, #11]
    movs r4, #15
    ands r7, r4
    cmp r7, #1
    beq resume
    ldrh r7, [r2, #4]
    cmp r7, #0xf5
    beq resume
    cmp r7, #0xfd
    beq resume
    cmp r7, #2
    beq resume
    cmp r7, #0x5c
    beq resume
    /* Validate both object copies before changing either one. */
    cmp r6, #2
    bne shift
    movs r5, r2
    ldr r2, =0x15f0
    adds r2, r0
    subs r6, #1
    b objects
next:
    adds r2, #36
    subs r3, #1
    bne actor
    b resume
shift:
    movs r1, #5
    strh r1, [r0]
    adds r1, #7
    strh r1, [r2, #12]
    strh r1, [r2, #16]
    strh r1, [r2, #20]
    strh r1, [r5, #12]
    strh r1, [r5, #16]
    strh r1, [r5, #20]
    /* Invalidate the window centered on the old left edge. */
    adds r0, #0x34
    movs r1, #128
    movs r2, #0
clear:
    stmia r0!, {r2}
    subs r1, #1
    bne clear
    b resume
ledges:
    /* Refresh only matching ledges in the window, not scripts or other blocks. */
    ldrh r4, [r0]
    ldrh r5, [r0, #2]
    adds r0, #0x34
    adr r2, ledgeTable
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
    ldr r3, =0x084f3601
    bx r3
.ltorg

.balign 4
ledgeTable: @ populated by montar.py
