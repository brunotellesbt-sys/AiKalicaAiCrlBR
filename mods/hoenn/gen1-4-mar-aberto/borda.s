.syntax unified
.cpu arm7tdmi
.thumb
.global direct
.thumb_func
direct:
    ldrb r3,[r2,#24]
    ldr r5,[r2,#8]
    b check

@ O caminho da grade virtual já possui a orla da Rota 104.
.org 0x10
.thumb_func
virtual:
    push {r0,lr}
    ldr r3,=0x084f3501
    bl invoke
    pop {r0,r1}
    mov lr,r1
    b check
invoke:
    bx r3

@ r2 é o layout. r4 e r6 são as coordenadas com o deslocamento de sete.
check:
    push {r0,r3}
    ldrh r1,[r5]
    ldr r3,=0x15f9
    cmp r1,r3
    beq sea
    ldr r3,=0x1643
    cmp r1,r3
    beq sea
    pop {r0,r3}
    bx lr
sea:
    pop {r0,r3}
    movs r0,r2
    movs r1,r4
    movs r2,r6
    ldrh r3,[r5]
    bl ocean
    ldr r3,=0x08151725
    bx r3
.ltorg

.org 0x80
.thumb_func
resume:
    push {r0-r3,lr}
    ldr r0,=0x030052cc
    ldr r0,[r0]
    ldr r1,=0x0850c400
    bl refresh
    pop {r0-r3}
    pop {r3}
    mov lr,r3
    ldr r3,=0x0846f401
    bx r3
.ltorg

@ O Atlas também projeta os mapas ao redor do jogador nos blocos vazios.
@ Preservar os objetos de costa. Filtrar só o recife de fundo projetado.
.org 0xb0
.thumb_func
projection:
    ldr r0,[sp,#24]
    ldr r3,=0x01f9
    cmp r0,r3
    beq verify
    ldr r3,=0x0243
    cmp r0,r3
    bne done
verify:
    ldr r2,=0x02001aa0
    ldr r2,[r2]
    ldr r5,[r2,#8]
    ldrh r3,[r5]
    ldr r1,=0x1400
    adds r1,r0,r1
    cmp r3,r1
    bne done
    movs r0,r2
    movs r1,r4
    movs r2,r6
    bl ocean
done:
    ldr r3,=0x08151725
    bx r3
.ltorg
