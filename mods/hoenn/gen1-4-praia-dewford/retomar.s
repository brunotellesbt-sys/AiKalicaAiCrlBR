.syntax unified
.cpu arm7tdmi
.thumb
@ Conservar as tabelas de #312 e #329. A terceira atualiza a janela salva
@ em Cinnabar e nas conexões, apenas quando coincide com o bloco antigo.
.thumb_func
start:
    push {r4-r6,lr}
    movs r4,r0
    ldr r3,=0x0954b001
    bl jump
    ldr r6,=0x114
    ldrh r5,[r4,r6]
    movs r0,r4
    ldr r1,=0x0954b900
    ldr r3,=0x08477d95
    bl jump
    @ O jogador pode ter salvado em Surf na faixa que virou terra.
    ldrh r0,[r4,#4]
    ldr r1,=0x0825
    cmp r0,r1
    bne done
    lsrs r5,r5,#12
    cmp r5,#1
    bhi done
    ldrh r0,[r4,r6]
    lsrs r0,r0,#12
    cmp r0,#3
    bne done
    ldr r0,=0x02001590
    bl walk
    ldr r0,=0x15f0
    adds r0,r4
    bl walk
done:
    pop {r4-r6,pc}
jump:
    bx r3
@ Somente o avatar ativo. Manter a posição e voltar ao gráfico a pé.
walk:
    movs r1,#16
loop:
    ldrb r2,[r0]
    lsls r2,r2,#31
    beq next
    ldrb r2,[r0,#8]
    cmp r2,#255
    bne next
    movs r2,#0x33
    strb r2,[r0,#11]
    ldrb r2,[r0,#5]
    cmp r2,#0
    bne end
    ldrb r2,[r0,#4]
    cmp r2,#0xf5
    beq normal
    cmp r2,#0xfd
    beq normal
    cmp r2,#2
    beq normal
    cmp r2,#0x5c
    bne end
    subs r2,#1
normal:
    subs r2,#2
    strb r2,[r0,#4]
end:
    bx lr
next:
    adds r0,#36
    subs r1,#1
    bne loop
    bx lr
.ltorg
