.syntax unified
.cpu arm7tdmi
.thumb

/* InitMapFromSavedGame calls InitMapLayoutData with no arguments. Only the
 * four static rooms using renumbered metatiles need a fresh view on Continue.
 * No movable boulders or puzzle states are stored in these rooms. */
resume:
    ldr r0, =0x030052cc  /* gSaveBlock1Ptr */
    ldr r0, [r0]
    ldrb r1, [r0, #4]
    ldrb r2, [r0, #5]
    cmp r1, #83
    bne legend
    cmp r2, #5          /* Moon-Dream hall */
    beq refresh
    b original
legend:
    cmp r1, #98
    bne original
    cmp r2, #31         /* Jirachi */
    beq refresh
    cmp r2, #33         /* Heatran */
    beq refresh
    cmp r2, #44         /* Shaymin */
    bne original
    movs r1, #0x2e      /* Weather saved by the original foggy chamber */
    ldrb r2, [r0, r1]
    cmp r2, #6
    bne refresh
    movs r2, #0
    strb r2, [r0, r1]
refresh:
    adds r0, #0x34      /* SaveBlock1.mapView[0x100] */
    movs r1, #128
    movs r2, #0
clear_view:
    stmia r0!, {r2}
    subs r1, #1
    bne clear_view
original:
    ldr r3, =0x08150e29 /* InitMapLayoutData */
    bx r3
.ltorg
