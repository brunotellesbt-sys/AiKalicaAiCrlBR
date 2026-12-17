.syntax unified
.cpu arm7tdmi
.thumb
    @ Repetir o cálculo original e só especializar os dois novos mapas.
    ldrh r3, [r5]
    subs r3, #7
    mov r2, fp
    cmp r2, #96
    bne normal
    cmp r4, #8
    beq east
    cmp r4, #7
    bne normal
    ldrh r2, [r7]
    subs r2, #7
    cmp r2, #17
    bhi return_leg
    cmp r3, #32
    bhs east
    cmp r3, #15
    bhs centre
    b west
return_leg:
    cmp r3, #17
    bhs east
    cmp r3, #13
    bhs centre
west:
    ldr r0, =0x4d0e
    b show
centre:
    ldr r0, =0x4d0f
    b show
east:
    ldr r0, =0x4d10
show:
    ldr r3, =0x0817b053
    bx r3
normal:
    bx lr
.ltorg
