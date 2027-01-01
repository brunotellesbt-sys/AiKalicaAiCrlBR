.syntax unified
.cpu arm7tdmi
.thumb

@ Mesmo contrato de atlas-oeste/entrada.s: r0 = mapa, r1 = x, r2 = y.
@ A saída oeste da foz e a curva para Cinnabar dividem o vértice (13,65).
@ A posição espacial original continua valendo para câmera e colisões.
    ldr r3, =0x5f43              @ 95.67, Sea211
    cmp r0, r3
    beq canal
    ldr r3, =0x5c00              @ 92.0, Sea200
    cmp r0, r3
    bne anterior
    cmp r1, #8                   @ o braço horizontal já avança para leste
    bhs anterior
vertice:
    ldr r0, =0x410d
    bx lr
canal:
    cmp r2, #24                  @ as oito saídas da 114 chegam em y=17..24
    bls vertice
    adds r2, #41                 @ y=25..31 segue a coluna 13 até a Sea216
    lsls r0, r2, #8
    adds r0, #13
    bx lr
anterior:
    ldr r3, =0x084ebd01          @ preservar a cadeia do GPS da 129 e demais rotas
    bx r3
.ltorg
