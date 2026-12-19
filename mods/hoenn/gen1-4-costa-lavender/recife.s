@ MapGridGetMetatileIdAt, somente quando MAPGRID_UNDEFINED.
@ r4 e r6 incluem 7 casas de margem. As conexões copiadas na grade
@ (inclusive o tablado e as duas saídas da Rota 12) já retornaram.
.syntax unified
.cpu arm7tdmi
.thumb
.text
.global recife
.thumb_func
recife:
    ldr r2, =0x02001aa0
    ldr r2, [r2]
    ldr r3, =0x09425304             @ 76.17, J853
    cmp r2, r3
    beq estaleiro
    ldr r3, =0x0938ab3c             @ 37.30, J503
    cmp r2, r3
    beq rota12
    ldr r3, =0x0947fa28             @ Coast07
    cmp r2, r3
    beq norte
    ldr r3, =0x0947f49c             @ Sea000
    cmp r2, r3
    beq canal
    ldr r3, =0x09481f08             @ Coast08
    cmp r2, r3
    beq sul
    ldr r3, =0x09480038             @ Coast22
    cmp r2, r3
    beq leste
original:
    ldr r3, =0x084f3581             @ rotina anterior de Celadon, preserva lr
    bx r3

estaleiro:
    cmp r4, #7
    blo original                    @ oeste, manter a Rota 12
    cmp r6, #7
    blo acima
    cmp r6, #67
    bhs abaixo
    @ O recife interno ocupa x=62 até y=35. No trecho seguinte
    @ ambas as colunas 62 e 63 continuam navegáveis.
    cmp r6, #43
    blo agua
    cmp r4, #71
    beq pedra
    b agua
acima:
    cmp r4, #12                     @ boca de Coast07 até x=4
    blo original
    beq pedra
    cmp r4, #68                     @ J853 já tem pedra em (62,0)
    bhi agua
    cmp r6, #6
    beq pedra
    b agua
abaixo:
    cmp r4, #70
    bhi agua
    cmp r4, #33                     @ Coast08, x=26..33
    blo margem
    cmp r4, #40
    bls original
margem:
    cmp r6, #67
    beq pedra
    b agua

rota12:
    cmp r4, #31                     @ leste, x=24
    blo original
    cmp r6, #7
    blo original
    cmp r6, #62                     @ Coast23 e estaleiro
    bhs original
    cmp r6, #31
    blo limite
    cmp r6, #38                     @ Coast22
    bls original
limite:
    cmp r4, #31
    beq pedra
    b agua

canal:
    cmp r6, #13                     @ continuação de Sea000 em Coast07
    blo original
    cmp r4, #7
    blo original
    beq pedra
    cmp r4, #14
    beq pedra
    b agua
norte:
    cmp r6, #15
    bhs original                    @ o estaleiro começa aqui
    cmp r4, #6
    blo original
    beq pedra
    cmp r4, #13
    beq pedra
    blo agua
    cmp r6, #14                     @ limite norte do estaleiro visto do canal
    beq pedra
    b agua
sul:
    cmp r6, #7                      @ as duas margens já estão em Coast08
    blo original
    beq pedra                       @ curva de J853 para a boca sul
    cmp r6, #15
    bhs original
    b agua
leste:
    cmp r4, #7                      @ idem, margens horizontais de Coast22
    blo original
    beq pedra                       @ curva da Rota 12 para a boca leste
    cmp r4, #15
    bhs original
agua:
    ldr r0, =0x12b
    b desenhar
pedra:
    ldr r0, =0x243
desenhar:
    ldr r3, =0x08151729             @ epílogo da consulta gráfica
    bx r3
.ltorg
