.syntax unified
.cpu arm7tdmi
.thumb

/* Preserve the previous Continue chain and refresh only obsolete mapView
 * words. SaveBlock1 keeps a 15 x 14 window centered on column/row 7. */
    push {r4-r7}
    ldr r0, =0x030052cc
    ldr r0, [r0]
    ldrh r1, [r0, #4]   /* map group and number */
    ldrh r4, [r0, #0]   /* player x */
    ldrh r5, [r0, #2]   /* player y */
    adds r0, #0x34
    adr r2, changes
scan:
    ldrh r3, [r2]
    cmp r3, #0
    beq done
    cmp r3, r1
    bne next
    ldrb r6, [r2, #2]   /* x + 7, including the neighbor's border */
    subs r6, r4
    cmp r6, #15
    bhs next
    ldrb r7, [r2, #3]
    subs r7, r5
    cmp r7, #14
    bhs next
    lsls r3, r7, #4
    subs r3, r7
    adds r3, r6
    lsls r3, r3, #1
    ldrh r6, [r0, r3]
    ldrh r7, [r2, #4]
    cmp r6, r7
    bne next
    ldrh r6, [r2, #6]
    strh r6, [r0, r3]
next:
    adds r2, #8
    b scan
done:
    /* Water Path only. Continue restores the saved object graphics, even
     * for legacy saves standing in the sea or riding Surf on grass. */
    ldr r3, =0x3825
    cmp r1, r3
    bne resume
    /* The central cell is row 7, column 7 of the corrected window. */
    movs r3, #224
    ldrh r3, [r0, r3]
    lsrs r3, r3, #12
    cmp r3, #1
    beq sea
    cmp r3, #3
    beq dry
    cmp r3, #4
    bne resume
dry:
    movs r7, #1             /* saved Surf to walking */
    b player
sea:
    movs r7, #0             /* saved walking to Surf */
player:
    ldr r0, =0x02001590  /* gObjectEvents already restored before map layout */
    movs r6, #16
    adds r4, #7
    adds r5, #7
find:
    ldrb r3, [r0]
    lsls r3, r3, #31
    beq skip
    ldrb r3, [r0, #2]
    lsls r3, r3, #31
    beq skip
    ldrb r3, [r0, #8]
    cmp r3, #255
    bne skip
    ldrh r3, [r0, #16]
    cmp r3, r4
    bne skip
    ldrh r3, [r0, #18]
    cmp r3, r5
    bne skip
    ldrb r3, [r0, #5]      /* Ignore extended graphics IDs. */
    cmp r3, #0
    bne resume
    ldrb r3, [r0, #4]
    adr r2, poses
    adds r2, r7
    movs r6, #4
match:
    ldrb r1, [r2]
    cmp r1, r3
    beq change
    adds r2, #2
    subs r6, #1
    bne match
    b resume
skip:
    adds r0, #36
    subs r6, #1
    bne find
    b resume
change:
    movs r1, #1
    eors r2, r1
    ldrb r1, [r2]
    strb r1, [r0, #4]
resume:
    pop {r4-r7}
    ldr r3, =0x084ee401
    bx r3
.ltorg
.balign 4
poses:
    /* Red, Leaf, Brendan and May. Walking, Surf. */
    .byte 0xf3,0xf5, 0xfb,0xfd, 0,2, 0x59,0x5c
changes:

