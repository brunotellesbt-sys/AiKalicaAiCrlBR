.syntax unified
.cpu arm7tdmi
.thumb
.global original
.type original,%function
.thumb_func
original:
    @ Relocated DrawMetatileAt prologue. The next instruction resets r1 from r3.
    push {r4, r5, r6, r7, lr}
    mov lr, r10
    mov r7, r9
    mov r6, r8
    mov r10, r0
    push {r6, r7, lr}
    movs r5, r1
    movs r0, r2
    ldr r1, =0x08135a55
    bx r1
.pool
