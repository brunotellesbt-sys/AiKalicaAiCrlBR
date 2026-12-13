.syntax unified
.cpu arm7tdmi
.thumb
/* Private campaign compatibility test. Called in place of VarGet(0x40dc).
 * Versions <= 11 must still enter all the original rescue routines.
 * Leave v13 saves alone, including the new north edge of Sea000. */
    push {r4, lr}
    ldr r3, =0x0811e4a1
    bl call
    cmp r0, #12
    bne done
    ldr r1, =0x030052cc
    ldr r1, [r1]
    ldrh r2, [r1, #4]
    cmp r2, #90
    bne mark
    adds r1, #0x34
    movs r2, #128
    movs r3, #0
clear:
    stmia r1!, {r3}
    subs r2, #1
    bne clear
mark:
    ldr r0, =0x40dc
    movs r1, #13
    ldr r3, =0x0811e535
    bl call
    movs r0, #13
done:
    pop {r4}
    pop {r1}
    bx r1
call:
    bx r3
.ltorg
