.syntax unified
.cpu arm7tdmi
.thumb
.thumb_func
entry:
    push {r0-r4,lr}
    ldr r3, =restore
    bl invoke
    pop {r0-r4}
    pop {r3}
    mov lr,r3
    ldr r3,=0x084ef901
invoke:
    bx r3
.ltorg
