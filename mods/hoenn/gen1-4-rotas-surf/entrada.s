.syntax unified
.cpu arm7tdmi
.thumb
.text
@ LoadMapFromCameraTransition já aplicou a mudança de mapa.
@ Na divisa interna, conservar a janela em andamento sem reiniciar o aviso.
    push {lr}
    ldr r0, =0x030052cc
    ldr r0, [r0]
    adds r0, #4
    bl numero
    cmp r0, #0
    beq exibir
    movs r3, r0
    ldr r0, =0x02035cdc
    bl numero
    cmp r0, r3
    beq terminar
exibir:
    ldr r0, =0x0818fa85
    bl chamar
terminar:
    pop {r0}
    bx r0
chamar:
    bx r0
numero:
    ldrb r1, [r0]
    subs r1, #90
    cmp r1, #6
    bhi fora
    ldrb r0, [r0, #1]
    cmp r0, #99
    bhi fora
    lsls r1, #7
    adds r1, r0
    ldr r0, =INDICE
    ldrb r0, [r0, r1]
    bx lr
fora:
    movs r0, #0
    bx lr
.ltorg
