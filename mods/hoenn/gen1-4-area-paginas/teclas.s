.syntax unified
.cpu arm7tdmi
.thumb
.section .keys,"ax"
@ Preserve the original branch on A and the palette checks before it.
b ToggleZoom
@ r2 holds newly pressed buttons. Keep r3 intact for the vanilla exit path.
movs r0, #0xc0
tst r0, r2
bne 1f
b OtherKeys
1:
movs r0, r2
bl MoveGate
b FinishFrame
.balign 4
.macro gate name
.global \name\()Gate
.thumb_func
\name\()Gate:
ldr r3, =\name
bx r3
.ltorg
.endm
gate Count
gate Caption
gate Move
