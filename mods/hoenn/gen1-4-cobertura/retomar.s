.syntax unified
.cpu arm7tdmi
.thumb
.thumb_func
entry:
    ldr r3, =restore
    bx r3
.ltorg
