.syntax unified
.cpu arm7tdmi
.thumb
.text
.balign 4
@ GPS do Atlas. r0 = grupo * 256 + mapa, r1 = x, r2 = y.
position:
    ldr r3, =0x2538
    cmp r0, r3
    bne hoenn
    cmp r1, #24
    bhs channel
    cmp r1, #22
    blo previous
    cmp r2, #41
    blo previous
    cmp r2, #45
    bhi previous
    ldr r0, =0x61c6
    bx lr
channel:
    subs r1, #24
    lsrs r1, #3
    ldr r0, =0x61c7
    adds r0, r1
    bx lr
hoenn:
    cmp r0, #45
    bne pyre
    cmp r1, #24
    blo previous
    cmp r1, #59
    bhi previous
    cmp r2, #30
    bhi previous
    ldr r0, =0x6075
    bx lr
pyre:
    cmp r0, #37
    bne previous
    cmp r2, #7
    blo previous
    cmp r2, #32
    bhi previous
    ldr r0, =0x5157
    cmp r1, #20
    blo west
    adds r0, #5
west:
    bx lr
previous:
    ldr r3, =0x08477f01
    bx r3
.ltorg

.org 0x70
@ A janela do Continue inclui até sete casas do mapa vizinho.
resume:
    ldrh r1, [r0,#4]
    ldr r2, =0x3825
    cmp r1, r2
    bne sea
    ldrh r1, [r0]
    cmp r1, #17
    blo fallback
    b refresh
sea:
    ldr r2, =0x5f5f
    cmp r1, r2
    bne mirage
    ldrh r1, [r0,#2]
    cmp r1, #21
    bhi fallback
    b refresh
mirage:
    ldr r2, =0x2d00
    cmp r1, r2
    bne fallback
    ldr r1, =263
    strh r1, [r0,#50]
    @ Um save antigo em Surf pode ter mar no centro da nova ilha.
    @ Comparar o bloco salvo com o atual antes de reposicionar o jogador.
    ldrh r1, [r0]
    ldrh r2, [r0,#2]
    cmp r1, #80
    bhs refresh
    cmp r2, #40
    bhs refresh
    movs r3, #80
    muls r2, r3
    adds r1, r2
    lsls r1, #1
    ldr r2, =0x09339fd0
    ldrh r1, [r2,r1]
    ldr r2, =0x1170
    cmp r1, r2
    beq refresh
    ldr r3, =0x11be
    cmp r1, r3
    beq refresh
    ldr r3, =0x114
    ldrh r1, [r0,r3]
    cmp r1, r2
    bne refresh
    @ Boca da praia, ainda em Surf. Corrigir as duas cópias do avatar.
    movs r1, #41
    strh r1, [r0]
    movs r1, #31
    strh r1, [r0,#2]
    push {r4,lr}
    ldr r3, =0x02001590
    bl actors
    ldr r3, =0x15f0
    adds r3, r0
    bl actors
    pop {r4}
    pop {r1}
    mov lr, r1
refresh:
    adds r0, #52
    movs r1, #128
    movs r2, #0
clear:
    stmia r0!, {r2}
    subs r1, #1
    bne clear
    bx lr
fallback:
    ldr r3, =0x08478181
    bx r3
actors:
    movs r2, #16
next:
    ldrb r1, [r3]
    lsls r1, #31
    beq skip
    ldrb r1, [r3,#8]
    cmp r1, #255
    bne skip
    ldr r1, =0x00260030
    str r1, [r3,#12]
    str r1, [r3,#16]
    str r1, [r3,#20]
skip:
    adds r3, #36
    subs r2, #1
    bne next
    bx lr
.ltorg

.org 0x158
@ Mesma arte primária nos dois sentidos do canal. O motor atualiza o
@ banco secundário e as paletas normalmente, sem esgotar os buffers.
graphics:
    mov r1, r9
    ldr r2, =0x093cc338
    cmp r0, r2
    bne toward_sea
    ldr r2, =0x090b8960
    b match
toward_sea:
    ldr r2, =0x094d2474
    cmp r0, r2
    bne reload
    ldr r2, =0x090b81e0
match:
    cmp r1, r2
    bne reload
    bx lr
reload:
    ldr r3, =0x08477fa1
    bx r3
.ltorg

.org 0x190
@ Special 0xD4, consultado pela Rota 130 e pelo observador em Pacifidlog.
present:
    movs r0, #1
    bx lr
