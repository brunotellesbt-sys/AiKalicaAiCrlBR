.syntax unified
.cpu arm7tdmi
.thumb
/* mGBA fixture only. Adapt the three arguments of Services.native to the
 * campaign's (group, number, x, y, out) lookup. Never installed in a ROM. */
    push {r4, lr}
    sub sp, #8
    ldr r4, =0x0203b0a0
    str r4, [sp]
    lsrs r3, r2, #8
    lsls r2, r2, #24
    lsrs r2, r2, #24
    ldr r4, =0x08187f79
    bl call
    add sp, #8
    pop {r4, pc}
call:
    bx r4
.ltorg
