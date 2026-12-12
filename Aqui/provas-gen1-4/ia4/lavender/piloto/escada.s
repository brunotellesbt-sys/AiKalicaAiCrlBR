    /* Door 8 at (5,6) became floor. Do not clear the rest of Cerulean 1F:
     * the ladder at (1,7) uses the very same block. mapView has 15 columns,
     * 14 rows and its top-left corner is (playerX-7, playerY-7). */
    cmp r2, #72
    bne original
    ldrh r1, [r0]
    cmp r1, #12
    bhi original
    ldrh r2, [r0, #2]
    cmp r2, #13
    bhi original
    lsls r3, r2, #4
    subs r3, r3, r2
    adds r3, r3, r1
    movs r1, #207       /* (6+7)*15 + (5+7) */
    subs r1, r1, r3
    lsls r1, r1, #1
    adds r1, #0x34
    ldrh r3, [r0, r1]
    ldr r2, =0x3285
    cmp r3, r2
    bne original
    subs r2, #4
    strh r2, [r0, r1]
