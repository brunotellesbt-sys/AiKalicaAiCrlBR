@ Entry before the #230 trainer filter. r5 is a temporary TrainerMon.
@ r4, r5, r7, sp and lr must reach that filter untouched.
.syntax unified
.cpu arm7tdmi
.thumb
.equ NICOLAS, 0x084dbc78 + 52 * 3358
.equ MANUAL, 0x084e7401
.equ VICTREEBEL, 71
.equ SLEEP_POWDER, 79
.equ SLAM, 21
.equ KNOCK_OFF, 282
.text
.balign 4
.thumb_func
start:
    ldr  r0, [r7, #36]
    ldr  r1, =NICOLAS
    cmp  r0, r1
    bne  resume
    @ Both slots can be Victreebel. Only slot two has Sleep Powder + Slam.
    ldrh r0, [r5, #20]
    cmp  r0, #VICTREEBEL
    bne  resume
    ldrh r0, [r5, #16]
    cmp  r0, #SLEEP_POWDER
    bne  resume
    ldrh r0, [r5, #18]
    cmp  r0, #SLAM
    bne  resume
    @ Use the rolled opponent level, not the player's or template's level.
    movs r0, #84
    ldrb r0, [r4, r0]
    cmp  r0, #47
    bhs  resume
    ldr  r0, =KNOCK_OFF
    strh r0, [r5, #18]
resume:
    ldr  r3, =MANUAL
    bx   r3
    .ltorg
