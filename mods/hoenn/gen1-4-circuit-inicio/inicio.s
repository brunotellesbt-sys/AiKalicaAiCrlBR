.syntax unified
.cpu arm7tdmi
.thumb
@ Somente na escolha do professor e dos iniciais, a origem 32
@ pertence ao primeiro conjunto de Kanto, como a de Viridian.
.thumb_func
regiao:
    push {lr}
    ldr r3,=0x0811e4a1
    bl chamar
    cmp r0,#32
    bne fim
    movs r0,#2
fim:
    pop {pc}
chamar:
    bx r3
.ltorg
.org 0x20
@ A posição já foi lida da entrada 32. Escolher o sprite da mãe de Kanto.
.thumb_func
chegada:
    cmp r5,#32
    bne pronto
    movs r5,#2
pronto:
    movs r3,r5
    movs r2,r0
    bx lr
