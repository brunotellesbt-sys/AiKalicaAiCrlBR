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
    pop {r4-r7}
    ldr r3, =0x084ee401
    bx r3
.ltorg
.balign 4
changes:

