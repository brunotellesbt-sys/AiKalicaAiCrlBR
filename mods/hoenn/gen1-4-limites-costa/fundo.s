.syntax unified
.cpu arm7tdmi
.thumb

@ O primeiro desvio atende coordenadas fora da grade virtual. O segundo
@ só recebe o sentinela 0x3ff, depois de ler os mapas conectados.
.global direct
.thumb_func
direct:
    push {r0-r3,r5,r7,lr}
    ldr r3,=0x08477c01
    b lookup

.org 8
.thumb_func
empty:
    push {r0-r3,r5,r7,lr}
    ldr r3,=0x0851fe25
lookup:
    mov lr,r3
    ldr r1,=0x02001aa0
    ldr r1,[r1]
    adr r0,layouts
    movs r7,r0
next_map:
    ldr r2,[r0]
    cmp r2,#0
    beq miss
    cmp r2,r1
    beq found
    adds r0,#8
    b next_map
found:
    ldrh r2,[r0,#4]
    ldrh r1,[r0,#6]
    adds r0,r7,r2
    adds r1,r0,r1
    @ Paridade local de x e y. A grade começa em (7,7).
    movs r2,#1
    movs r5,r6
    ands r5,r2
    lsls r5,r5,#1
    ands r2,r4
    adds r5,r5,r2
    lsls r5,r5,#1

check:
    cmp r0,r1
    bhs miss
    ldrb r2,[r0]
    cmp r4,r2
    blt next
    ldrb r2,[r0,#1]
    cmp r4,r2
    bgt next
    ldrb r2,[r0,#2]
    cmp r6,r2
    blt next
    ldrb r2,[r0,#3]
    cmp r6,r2
    bgt next
    ldrh r0,[r0,#4]
    lsls r2,r0,#16
    bmi done
    adds r2,r7,r0
    ldrh r0,[r2,r5]
done:
    add sp,#28
    ldr r3,=0x08151725
    bx r3
next:
    adds r0,#6
    b check
miss:
    @ Repor a chamada original, inclusive o LR usado pelo Atlas.
    mov r3,lr
    ldr r0,[sp,#24]
    mov lr,r0
    str r3,[sp,#24]
    pop {r0-r3,r5,r7,pc}
.ltorg
.org 0xa0
layouts:
    .incbin "layouts.bin"
