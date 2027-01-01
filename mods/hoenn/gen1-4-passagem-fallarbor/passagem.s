.syntax unified
.cpu arm7tdmi
.thumb
.global camera, resume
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
