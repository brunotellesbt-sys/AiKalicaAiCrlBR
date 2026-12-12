.syntax unified
.cpu arm7tdmi
.thumb
/* These islands have no moving scenery. Only the cached view can bring
 * back their old summits. Keep the position, Surf mode and object events. */
    ldr r0, =0x030052cc
    ldr r0, [r0]
    ldrh r1, [r0, #4]
    adr r2, islands
scan:
    ldrh r3, [r2]
    cmp r3, #0
    beq resume
    adds r2, #2
    cmp r1, r3
    bne scan
    adds r0, #0x34
    movs r1, #128
    movs r2, #0
clear:
    stmia r0!, {r2}
    subs r1, #1
    bne clear
resume:
    ldr r3, =0x084e9f81  /* Chain to the existing Lavender / interior hook. */
    bx r3
.ltorg
.balign 4
islands:
    .byte ISLAND_BYTES
    .hword 0
