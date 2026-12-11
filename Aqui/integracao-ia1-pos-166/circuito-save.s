.syntax unified
.cpu arm7tdmi
.thumb

/* SaveBlock2 + 0x98/99 stores the avatar and checksum. The following
 * six bytes are reserved by prepare_persistent_avatar.py. Use two of them. */
.equ save2, 0x030052d0
.equ circuit, 0x9a
read_wins:
    ldr r0, =save2
    ldr r0, [r0]
    adds r0, #circuit
    ldrh r0, [r0]
    bx lr

.org 0x10
write_wins:
    ldr r2, =save2
    ldr r2, [r2]
    adds r2, #circuit
    strh r1, [r2]
    movs r0, #1
    bx lr

.org 0x24
resume:
    push {r4-r6, lr}
    ldr r3, =0x081724f5  /* JourneyRestoreAvatarOnContinue */
    bl call_r3
    ldr r0, =0x4083
    ldr r3, =0x0811e4a1  /* VarGet */
    bl call_r3
    lsrs r1, r0, #4
    ldr r2, =0x6d4
    cmp r1, r2
    bne done
    movs r4, r0
    ldr r5, =save2
    ldr r5, [r5]
    adds r5, #circuit
    ldrh r0, [r5]
    lsrs r1, r0, #4
    cmp r1, r2
    bne migrate
    orrs r4, r0
migrate:
    strh r4, [r5]
    /* A legacy rival tag replaced the chapter stage. Clear only that
     * impossible stage so the player can reenter the chapter normally. */
    ldr r0, =0x4083
    movs r1, #0
    ldr r3, =0x0811e535  /* VarSet */
    bl call_r3
done:
    pop {r4-r6, pc}
call_r3:
    bx r3
.ltorg
