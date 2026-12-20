.syntax unified
.cpu arm7tdmi
.thumb
.text
.balign 4
@ Continue do #300. r0 aponta para SaveBlock1.
    ldrh r1, [r0, #4]
    ldr r2, =0x425a
    cmp r1, r2
    bne previous
    ldr r1, =0x1830
    adds r1, r0
    ldr r2, [r1, #16]
    ldr r3, =0x083e6c35
    cmp r2, r3
    bne previous
    ldrh r2, [r1, #4]
    cmp r2, #10
    bne previous
    push {r4-r7}
    movs r4, #5
    movs r5, #9
    @ Evitar sobreposição e batalha imediata ao retomar um save antigo.
    ldrh r2, [r0]
    cmp r2, r4
    bne move
    ldrh r2, [r0, #2]
    subs r2, r5
    cmp r2, #2
    bhi move
    subs r4, #1
move:
    strh r4, [r1, #4]
    strh r5, [r1, #6]
    adds r4, #7
    adds r5, #7
    @ Atualizar o ator salvo e a cópia ativa. Fora da câmera basta
    @ o modelo acima, usado quando a rota entrar no campo de visão.
    ldr r2, =0x15f0
    adds r2, r0
    movs r6, #2
objects:
    movs r3, #16
next:
    ldrb r7, [r2]
    lsrs r7, r7, #1
    bcc skip
    ldrh r7, [r2, #8]
    ldr r1, =0x4201
    cmp r7, r1
    bne skip
    ldrb r7, [r2, #10]
    cmp r7, #90
    bne skip
    strh r4, [r2, #12]
    strh r5, [r2, #14]
    strh r4, [r2, #16]
    strh r5, [r2, #18]
    strh r4, [r2, #20]
    strh r5, [r2, #22]
    b done
skip:
    adds r2, #36
    subs r3, #1
    bne next
done:
    ldr r2, =0x02001590
    subs r6, #1
    bne objects
    pop {r4-r7}
previous:
    ldr r3, =0x08477f41
    bx r3
.ltorg
