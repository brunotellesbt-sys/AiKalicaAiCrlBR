.syntax unified
.cpu arm7tdmi
.thumb
/* Replace the version read only. Versions 0..11 still run the campaign
 * migration. Keep r0 unchanged for 13 and later. */
    push {r4, lr}
    ldr r3, =0x0811e4a1  /* VarGet */
    bl invoke
    cmp r0, #12
    bne done
    ldr r4, =0x030052cc
    ldr r4, [r4]
    ldrh r2, [r4, #4]
    cmp r2, #90         /* group 90, map 0 */
    bne stamp
    adds r4, #52        /* SaveBlock1.mapView[256] */
    movs r1, #128
    movs r2, #0
clear:
    stmia r4!, {r2}
    subs r1, #1
    bne clear
stamp:
    ldr r0, =0x40dc
    movs r1, #13
    ldr r3, =0x0811e535  /* VarSet */
    bl invoke
    movs r0, #13
done:
    pop {r4}
    pop {r1}
    bx r1
invoke:
    bx r3
.ltorg
