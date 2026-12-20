.syntax unified
.cpu arm7tdmi
.thumb
.text

@ Deslocamentos relativos ao filtro de mar aberto do #299 (0x08477C00).
@ O filtro de projeção continua reconhecendo o recife 0x1643 do primeiro
@ bloco. No desenho direto, usar o índice nativo apenas na borda de J633.
.org 0x2e
    beq escolher
.org 0x30
nativo:
.org 0x34
mar:
.org 0x58
escolher:
    ldr r3, =BORDA
    cmp r5, r3
    beq nativo
    b mar
.ltorg
