.syntax unified
.cpu arm7tdmi
.thumb

@ TrySpawnObjectEvents percorre os objetos do vizinho e já confere flag,
@ identidade e janela visível. Incluir só o casal original de 0.22 em 0.11.
@ r7 aponta para o template. Manter a comparação de cenário em 0812a1e4.
.global feira
feira:
    lsls r3,r3,#8
    lsrs r3,r3,#16
    push {r0,r1}
    ldr r0,=0x030052cc
    ldr r0,[r0]
    ldrh r0,[r0,#4]
    ldr r1,=0x0b00
    cmp r0,r1
    bne fim
    ldr r0,=CASAL
    cmp r7,r0
    beq visivel
    adds r0,#24
    cmp r7,r0
    bne fim
visivel:
    movs r3,#76
fim:
    pop {r0,r1}
    bx lr

@ Continue chama a rotina do #357 antes de renovar o recorte de Dewford.
@ Cada grupo da tabela contém mapa, número de pares e as células que
@ deixaram de ser chão. Um save já em água navegável mantém o Surf.
.global retorno
retorno:
    push {r4-r6,lr}
    ldr r3,=0x084ebd89
    bl invoke
    ldr r4,=0x030052cc
    ldr r4,[r4]
    ldrh r0,[r4,#4]
    ldr r5,=TABELA
mapa:
    ldrh r6,[r5,#2]
    cmp r6,#0
    beq exit
    ldrh r3,[r5]
    adds r5,#4
    cmp r0,r3
    beq buscar
    lsls r6,#2
    adds r5,r6
    b mapa
buscar:
    @ Na 107, a nova pedra em (8,18) substituiu água navegável.
    @ Mover o save para a água livre acima dela, preservando o Surf.
    movs r3,#22
    lsls r3,#8
    cmp r0,r3
    bne janela
    ldrh r1,[r4]
    cmp r1,#8
    bne janela
    ldrh r2,[r4,#2]
    cmp r2,#18
    bne janela
    subs r2,#1
    b move
janela:
    @ O bloco central da janela já tinha Surf nos saves novos.
    ldr r3,=0x114
    ldrh r3,[r4,r3]
    lsrs r3,#12
    cmp r3,#1
    beq refresh
    ldrh r1,[r4]
    ldrh r2,[r4,#2]
    lsls r2,#8
    orrs r1,r2
par:
    ldrh r3,[r5]
    cmp r3,r1
    beq destino
    adds r5,#4
    subs r6,#1
    bne par
    b refresh
destino:
    ldrb r1,[r5,#2]
    ldrb r2,[r5,#3]
move:
    strh r1,[r4]
    strh r2,[r4,#2]
    movs r3,#255
    lsls r3,#16
    orrs r0,r3
    str r0,[r4,#4]
    str r0,[r4,#12]
    strh r1,[r4,#8]
    strh r2,[r4,#10]
    strh r1,[r4,#16]
    strh r2,[r4,#18]
    ldr r3,=0x08188a81
    bl invoke
refresh:
    adds r4,#52
    movs r0,#0
    movs r1,#105
clear:
    stmia r4!,{r0}
    subs r1,#1
    bne clear
exit:
    pop {r4-r6,pc}
invoke:
    bx r3
.ltorg
