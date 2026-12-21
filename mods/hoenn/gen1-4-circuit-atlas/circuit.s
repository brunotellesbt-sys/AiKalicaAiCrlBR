.syntax unified
.cpu arm7tdmi
.thumb

@ O identificador serve só para a busca no Atlas e na faixa de nome.
@ Os dois leitores já recebem r2 = gSaveBlock1Ptr e r3 = 4.
.global local
local:
.Llocal:
    ldrsb r3, [r2, r3]
    movs r0, #5
    ldrsb r0, [r2, r0]
    lsls r3, #8
    orrs r0, r3
    ldr r1, =0x4c30             @ terminal
    cmp r0, r1
    beq vila
    ldr r1, =0x252c             @ exterior da Rota 25
    cmp r0, r1
    bne fim
    movs r1, #0
    ldrsh r1, [r2, r1]
    cmp r1, #43
    blt fim
vila:
    movs r0, #62               @ Sea Cottage, chave do ponto da vila
    lsls r0, #8
fim:
    movs r1, r0
    bx lr

@ JourneyWorldMapPosition recebe a posição com o halo de 7 casas.
.global gps
gps:
    mov r2, fp
    cmp r2, #62
    bne porto
    cmp r4, #0
    beq centro
    b anterior
porto:
    cmp r2, #76
    bne exterior
    cmp r4, #48
    beq centro
    b anterior
exterior:
    cmp r2, #37
    bne anterior
    cmp r4, #44
    bne anterior
    ldrh r0, [r5]
    subs r0, #7
    cmp r0, #43
    bhs centro
    lsrs r0, #4                @ Rota 25 entre 78 e 80, antes da vila
    adds r0, #78
    b ponto
centro:
    movs r0, #83
ponto:
    movs r3, #6
    lsls r3, #8
    orrs r0, r3
    ldr r3, =0x0817b053
    bx r3
anterior:
    ldr r3, =0x0851eb81        @ cadeia anterior, inclusive Rota 97
    bx r3

@ Só ao terminar um passo. r4 aponta para as coordenadas em campo.
.global passo
passo:
    push {r4, lr}
    ldr r3, =0x08149c11        @ manter a contagem de Birth Island
    bl chamar
    ldr r1, =0x030052cc
    ldr r1, [r1]
    ldrh r1, [r1, #4]
    ldr r2, =0x2c25
    cmp r1, r2
    bne sair
    ldrh r4, [r4]
    subs r4, #49               @ destino x=42 ou 43, mais o halo
    cmp r4, #1
    bhi sair
    ldr r3, =0x08142ead        @ GetPlayerMovementDirection
    bl chamar
    adds r4, #3                @ 42 para a esquerda ou 43 para a direita
    cmp r0, r4
    bne sair
    ldr r3, =0x0818fa85        @ ShowMapNamePopup
    bl chamar
sair:
    pop {r4, pc}
chamar:
    bx r3

@ SAVE usa o nome da seção inteira. Só a seção 125 precisa da subdivisão.
.global salvar
salvar:
    cmp r1, #125
    bne generico
    push {r4, lr}
    movs r4, r0
    ldr r2, =0x030052cc
    ldr r2, [r2]
    movs r3, #4
    bl .Llocal
    movs r3, #62
    lsls r3, #8
    cmp r0, r3
    bne rota
    ldr r1, =0x08451cef
    ldr r3, =0x0821f93d        @ StringCopy
    b copiar
rota:
    movs r1, #125
    ldr r3, =0x081fe075
copiar:
    movs r0, r4
    bl chamar
    pop {r4, pc}
generico:
    ldr r3, =0x081fe075        @ GetMapNameGeneric
    bx r3
.ltorg
