.syntax unified
.cpu arm7tdmi
.thumb
.global gps, resume
.thumb_func
gps:
    push {r0-r4,lr}
    mov r0,fp
    lsls r0,#8
    adds r0,r4
    ldrh r1,[r5]
    subs r1,#7
    ldrh r2,[r7]
    subs r2,#7
    bl position
    cmp r0,#0
    beq original
    add sp,#24
    ldr r3,=0x0817b053
    bx r3
original:
    pop {r0-r4}
    pop {r3}
    mov lr,r3
    ldr r3,=0x084e6f01
    bx r3
.ltorg
.thumb_func
resume:
    push {r0-r4,lr}
    ldr r0,=0x030052cc
    ldr r0,[r0]
    bl recover
    pop {r0-r4}
    pop {r3}
    mov lr,r3
    ldr r3,=0x084e6c01
    bx r3
.ltorg
