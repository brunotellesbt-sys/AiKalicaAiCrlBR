.syntax unified
.cpu arm7tdmi
.thumb
.text
.balign 4

@ The same predicate handles the GPS and the resume path. Only these five
@ columns used to be on the wrong side of the reefs in the western sea.
position:
    push {r0-r2,lr}
    bl channel
    cmp r0, #0
    bne pinned
    pop {r0-r3}
    mov lr,r3
    ldr r3, =0x0846e095
    bx r3
pinned:
    add sp,#12
    pop {pc}
.ltorg

.org 0x20
resume:
    push {r0,lr}
    ldrh r1,[r0]
    ldrh r2,[r0,#2]
    ldrb r3,[r0,#4]
    ldrb r0,[r0,#5]
    lsls r3,r3,#8
    adds r0,r3
    bl channel
    cmp r0,#0
    pop {r0,r3}
    bne refresh
    mov lr,r3
    ldr r3,=0x0846e481
    bx r3
refresh:
    @ Refresh the map view without moving a swimmer to the eastern arm.
    adds r0,#52
    movs r1,#128
    movs r2,#0
clear:
    stmia r0!,{r2}
    subs r1,#1
    bne clear
    bx r3
.ltorg

channel:
    ldr r3,=0x5d5d
    cmp r0,r3
    bne middle
    subs r1,#15
    cmp r1,#4
    bhi other
    subs r2,#23
    cmp r2,#8
    bhi other
    ldr r0,=0x5f12
    bx lr
middle:
    ldr r3,=0x5e10
    cmp r0,r3
    bne south
    subs r1,#7
    cmp r1,#4
    bhi other
    cmp r2,#6
    bhi other
    ldr r0,=0x6012
    bx lr
south:
    ldr r3,=0x5e1c
    cmp r0,r3
    bne other
    subs r1,#9
    cmp r1,#4
    bhi other
    cmp r2,#7
    bhi other
    ldr r0,=0x6112
    bx lr
other:
    movs r0,#0
    bx lr
.ltorg
