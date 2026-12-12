.syntax unified
.cpu arm7tdmi
.thumb

/* JourneyPrunedRouteMove already pushed r4-r7 and lr. Its fifth argument
 * points to the same move structure used for the player and coordinate warps.
 * Each ten-byte row holds map, y, left, end, padding, new x/y and group/num. */
lookup:
    lsls r4, r0, #8
    orrs r4, r1
    adr r5, rows
    ldr r6, =row_count
next_row:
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
    strb r0, [r4, #16]  /* Surf */
    movs r0, #1
    strb r0, [r4, #17]  /* elevation */
    b finish
skip:
    adds r5, #10
    subs r6, #1
    bne next_row

    /* v10 already applied all historical moves. Older batteries still need
     * #158's version-dependent lookup with its original four registers. */
    push {r0-r3}
    ldr r0, =0x40dc
    ldr r4, =0x0811e4a1
    bl call_r4
    cmp r0, #10
    pop {r0-r3}
    blo historical
    movs r0, #0
finish:
    pop {r4-r7}
    pop {r1}
    bx r1
historical:
    ldr r4, =0x09ff1201
call_r4:
    bx r4
.ltorg

.org 0x80
/* The player stayed on the map. r9 holds the location as group, num in
 * memory order. Refresh templates on all six maps touched by the swimmers. */
refresh:
    mov r0, r9
    adr r1, changed_maps
    movs r2, #6
check_map:
    ldrh r3, [r1]
    cmp r0, r3
    beq reload
    adds r1, #2
    subs r2, #1
    bne check_map
    ldr r3, =0x1a5d
    cmp r0, r3
    beq original_swimmer
    ldr r3, =0x0818901f
    bx r3
original_swimmer:
    movs r0, #0
    ldr r3, =0x09ff1281
    bx r3
reload:
    movs r0, #0
    movs r6, #1
    ldr r3, =0x15f8
    adds r1, r5, r3
    ldr r2, =0x15f0
    ldr r3, =0x08189481
    bx r3
.ltorg
.balign 4
changed_maps:
    .incbin "maps.bin"
.org 0x100
rows:
    .incbin "rows.bin"
.equ row_count, (. - rows) / 10
