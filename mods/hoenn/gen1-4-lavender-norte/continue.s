.syntax unified
.cpu arm7tdmi
.thumb
/* Before InitMapFromSavedGame restores the cached 15 x 14 window.
 * SaveBlock1.location uses group,number in memory, so read it little endian.
 * Use the centre metatile to distinguish an old pier save from a new Surf
 * save at the very same coordinates, without granting Surf to a pedestrian. */
    push {r4-r7}
    ldr r0, =0x030052cc
    ldr r0, [r0]
    ldrh r1, [r0, #4]
    ldrh r4, [r0]
    ldrh r5, [r0, #2]
    ldr r3, =0x114c
    cmp r1, r3
    beq port
    ldr r3, =0x025a
    cmp r1, r3
    bne resume
    /* Coast07 (5,8) corresponds to Shipyard (4,0). */
    subs r4, #1
    subs r5, #8
    b window
port:
    cmp r4, #13
    bhi resume
    cmp r5, #20
    bhi resume
    cmp r5, #14
    bhs window
    subs r2, r4, #4
    cmp r2, #2
    bhi window
    ldr r2, =0x34 + 2 * (7 * 15 + 7)
    ldrh r1, [r0, r2]
    ldr r3, =0x32f3
    cmp r1, r3
    bne window
    /* Same column on the new tip. Save data and live object have both
     * already been loaded. Preserve pose, facing, elevation and flags. */
    movs r1, #14
    strh r1, [r0, #2]
    adds r1, #7
    ldr r2, =0x15f0
    adds r2, r0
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
    strh r1, [r2, #14]
    strh r1, [r2, #18]
    strh r1, [r2, #22]
    b found
next:
    adds r2, #36
    subs r3, #1
    bne actor
found:
    ldr r2, =0x02001590
    subs r6, #1
    bne objects
    /* Changing the centre invalidates the entire old view. */
    adds r0, #0x34
    movs r1, #128
    movs r2, #0
clear:
    stmia r0!, {r2}
    subs r1, #1
    bne clear
    b resume
window:
    /* All other saves stay put. Only replace old planks at x=4..6,
     * y=0..13 in port coordinates, including the neighbour's apron. */
    adds r0, #0x34
    subs r5, #7
    ldr r6, =0x32f3
    ldr r7, =0x112b
    movs r1, #14
row:
    cmp r5, #14
    bhs skip_row
    movs r2, #11
column:
    subs r3, r2, r4
    cmp r3, #15
    bhs skip
    lsls r3, r3, #1
    ldrh r4, [r0, r3]
    cmp r4, r6
    bne restore_x
    strh r7, [r0, r3]
restore_x:
    lsrs r3, r3, #1
    subs r4, r2, r3
skip:
    adds r2, #1
    cmp r2, #14
    blo column
skip_row:
    adds r0, #30
    adds r5, #1
    subs r1, #1
    bne row
resume:
    pop {r4-r7}
    ldr r3, =0x084e7801  /* #247 -> facades -> coast, Fallarbor and older hooks */
    bx r3
.ltorg
