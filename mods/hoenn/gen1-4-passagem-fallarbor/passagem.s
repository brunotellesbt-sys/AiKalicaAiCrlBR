.syntax unified
.cpu arm7tdmi
.thumb
.global camera, gps, resume
@ O motor já consultou a grade e as conexões diretas. Coordenadas com borda +7.
.thumb_func
camera:
    push {r0-r3,lr}
    ldr r0,=0x02001aa0
    ldr r0,[r0]
    subs r1,r4,#7
    subs r2,r6,#7
    bl background
    cmp r0,#0
    beq prior
    add sp,#20
    ldr r3,=0x08151725
    bx r3
prior:
    pop {r0-r3}
    pop {r3}
    mov lr,r3
    ldr r3,=0x0846e8c9
    bx r3
.ltorg

.thumb_func
gps:
    ldr r3,=0x6007
    cmp r0,r3
    beq mouth
    adds r3,#1
    cmp r0,r3
    beq north
    ldr r3,=0x084ebd01
    bx r3
mouth:
    @ A partir da curva, seguir o braço azul que chega à 114 (23,66).
    ldr r0,=0x4115
    cmp r1,#17
    blo done
    ldr r0,=0x4216
    cmp r1,#21
    blo done
    adds r0,#1
done:
    bx lr
north:
    @ A ponta norte coincide com a coluna da Sea202.
    ldr r0,=0x4114
    cmp r2,#14
    blo done
    adds r0,#1
    bx lr
.ltorg

.thumb_func
resume:
    push {r4,lr}
    movs r4,r0
    ldr r3,=0x0851af81
    bl invoke
    movs r0,r4
    bl refresh
    pop {r4,pc}
invoke:
    bx r3
.ltorg
