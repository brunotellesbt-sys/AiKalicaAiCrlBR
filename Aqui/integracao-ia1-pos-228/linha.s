.syntax unified
.cpu arm7tdmi
.thumb
/* mGBA harness only. Sample one row via JourneyWorldMapPosition, then
 * restore the live object's position before the overworld runs again.
 * r0 = currentCoords, r1 = y+7, r2 = output vector in scratch RAM. */
    push {r4-r7, lr}
    movs r4, r0
    movs r5, r2
    ldr r6, [r4]
    strh r1, [r4, #2]
    movs r7, #7
again:
    strh r7, [r4]
    ldr r3, =0x0817af6d
    bl invoke
    strh r0, [r5]
    adds r5, #2
    adds r7, #1
    cmp r7, #60
    blo again
    str r6, [r4]
    movs r0, #53
    pop {r4-r7, pc}
invoke:
    bx r3
.ltorg
