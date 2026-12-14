.syntax unified
.cpu arm7tdmi
.thumb
/* InitMapFromSavedGame. In non-gym maps leave the previous hook in charge.
 * The static guide moved one tile. Its saved x is our per-room discriminator.
 * New saves keep their object positions and cached view untouched. */
    ldr r0, =0x030052cc
    ldr r0, [r0]
    ldrb r1, [r0, #4]
    cmp r1, #87
    bne resume
    ldrb r2, [r0, #5]
    cmp r2, #7
    bhi resume
    lsls r2, r2, #3
    adr r1, rooms
    adds r1, r2
    ldr r2, =0x1830
    adds r2, r0
    ldrh r3, [r2, #28]
    ldrb r0, [r1, #4]
    cmp r0, r3
    beq resume
    push {r4-r7}
    ldr r4, =0x030052cc
    ldr r4, [r4]
    ldr r3, [r1]
    movs r5, #36
templates:
    ldmia r3!, {r6}
    stmia r2!, {r6}
    subs r5, #1
    bne templates
    /* Old corridors may be walls now. Use the open landing between
     * the double door and the first trainer. Never change a story flag. */
    ldrb r0, [r1, #5]
    ldrb r2, [r1, #6]
    strh r0, [r4]
    strh r2, [r4, #2]
    adds r0, #7
    adds r2, #7
    ldr r3, =0x15f0
    adds r3, r4
    movs r1,#0
reset_objects:
    movs r5, #16
    movs r7,r3
actor:
    ldrb r6, [r3, #8]
    cmp r6, #255
    bne discard
    ldrb r6,[r3]
    lsrs r6,r6,#1
    bcc discard
    cmp r7,r3
    bne player
    adds r7,#36
player:
    strh r0,[r3,#12]
    strh r2,[r3,#14]
    strh r0,[r3,#16]
    strh r2,[r3,#18]
    strh r0,[r3,#20]
    strh r2,[r3,#22]
    b next
discard:
    movs r6,#0
    str r6,[r3]
next:
    adds r3,#36
    subs r5,#1
    bne actor
    /* Restore the stationary guide on the landing before the first step.
     * All eight share the same native actor except map ID and coordinates. */
    movs r5,#1
    str r5,[r7]
    ldr r6,=0x00090017
    str r6,[r7,#4]
    ldr r6,=0x33570002
    str r6,[r7,#8]
    ldrb r5,[r4,#5]
    strb r5,[r7,#9]
    adds r0,#4
    strh r0,[r7,#12]
    strh r2,[r7,#14]
    strh r0,[r7,#16]
    strh r2,[r7,#18]
    strh r0,[r7,#20]
    strh r2,[r7,#22]
    subs r0,#4
    movs r5,#0x33
    str r5,[r7,#24]
    movs r5,#0xff
    str r5,[r7,#28]
    ldr r5,=0x01000003
    str r5,[r7,#32]
    cmp r1,#0
    bne view
    movs r1,#1
    ldr r3,=0x02001590
    b reset_objects
view:
    adds r4,#0x34
    movs r5,#128
    movs r6,#0
clear:
    stmia r4!,{r6}
    subs r5,#1
    bne clear
    pop {r4-r7}
resume:
    ldr r3, =0x084ee401
    bx r3
.ltorg
.balign 4
rooms:
