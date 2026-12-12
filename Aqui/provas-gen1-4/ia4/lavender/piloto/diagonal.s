.syntax unified
.cpu arm7tdmi
.thumb
/* 99.1 is not in the compiled world's JourneyAtlasUndefinedWater table.
 * Reproduce its water ONLY in the two undefined strips beside Sea000.
 * The camera passes coordinates with a 7-tile margin. Preserve the existing
 * renderer for the entire 8-wide neighbor and for every other map. */
    push {r4}
    ldr r4, =LANDING_LAYOUT
    cmp r0, r4
    bne original
    cmp r3, #63          /* y >= 56 + 7 */
    blo original
    cmp r2, #14          /* x < 7 + 7 */
    blo water
    cmp r2, #22          /* x >= 7 + 8 + 7 */
    blo original
water:
    pop {r4}
    movs r2, r1
    ldr r1, =WATER_TILES
    movs r0, #WATER_LAYER
    ldr r3, =0x08135959
    bx r3
original:
    ldr r4, =0x09fef579
    mov r12, r4
    pop {r4}
    bx r12
.ltorg
