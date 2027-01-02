.syntax unified
.cpu arm7tdmi
.thumb
@ A 36 usa sua posição no mar. Na entrada, acompanhar os mesmos
@ dois pixels da Sea202 e a curva até o rio da 114.
    ldr r3, =0x6007
    cmp r0, r3
    bne original
    cmp r1, #51
    blo original
    ldr r0, =0x4116
    cmp r1, #55
    blo row
    adds r0, #1
row:
    cmp r2, #4
    blo done
    adds r0, #255
    adds r0, #1
done:
    bx lr
original:
    ldr r3, =0x084ebd01
    bx r3
.ltorg
