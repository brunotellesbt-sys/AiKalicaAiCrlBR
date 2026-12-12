.syntax unified
.cpu arm7tdmi
.thumb

/* The caller saved r4-r7 and LR. Look up the new lanes for both the player
 * and the coordinate warps. Only pre-v11 saves need the previous chain. */
lookup:
    lsls r4, r0, #8
    orrs r4, r1
    adr r5, rows
    movs r6, #48
loop:
    ldrh r7, [r5]
    cmp r7, r4
    bne skip
    ldrb r7, [r5, #2]
    cmp r7, r3
    bne skip
    ldrb r7, [r5, #3]
    cmp r2, r7
    blo skip
    ldrb r7, [r5, #4]
    cmp r2, r7
    bhs skip
    ldr r4, [sp, #20]
    ldrh r0, [r5, #8]
    strh r0, [r4, #2]
    ldrb r0, [r5, #6]
    subs r0, r0, r2
    strh r0, [r4, #12]
    ldrb r0, [r5, #7]
    subs r0, r0, r3
    strh r0, [r4, #14]
    movs r0, #2
    strb r0, [r4, #16]
    movs r0, #1
    strb r0, [r4, #17]
    b finish
skip:
    adds r5, #10
    subs r6, #1
    bne loop
    push {r0-r3}
    bl version
    cmp r0, #11
    pop {r0-r3}
    blo older
    movs r0, #0
finish:
    pop {r4-r7}
    pop {r1}
    bx r1
older:
    ldr r4, =0x09ffda51
    bx r4
version:
    ldr r0, =0x40dc
    ldr r3, =0x0811e4a1
    bx r3
.ltorg

.org 0x80
/* Only earlier saves can still need the #188 swimmer refresh. */
refresh:
    bl version
    cmp r0, #11
    blo old_refresh
    ldr r3, =0x0818901f
    bx r3
old_refresh:
    ldr r3, =0x09ffdad1
    bx r3
.ltorg

.org 0xa0
rows:
    .incbin "rows.bin"
