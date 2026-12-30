.syntax unified
.cpu arm7tdmi
.thumb
@ Fim da cadeia de adaptadores da travessia sem tela de carga.
@ r0 = layout de chegada, r9 = banco primário de saída.
@ O motor continua responsável pelas paletas, animações e banco secundário.
.global troca
.thumb_func
troca:
    ldr r3, [r0, #16]
    ldr r2, =0x090b81e0
    cmp r3, r2
    beq kanto
    ldr r2, =0x090b8960
    cmp r3, r2
    beq kanto
    ldr r2, =0x090b9050
    cmp r3, r2
    bne original
    b transferir
kanto:
    @ Os dois bancos de Kanto têm a mesma imagem primária.
    ldr r2, =0x090b81e0
    cmp r9, r2
    beq pronto
    ldr r2, =0x090b8960
    cmp r9, r2
    beq pronto
transferir:
    @ Mesmo tamanho de CopyPrimaryTilesetToVram, mas a rotina de campo
    @ devolve a memória após o DMA, inclusive ao alternar os mapas.
    ldrb r1, [r0, #24]
    cmp r1, #0
    beq pequeno
    movs r1, #160
    b copiar
pequeno:
    movs r1, #128
copiar:
    lsls r1, #2
    movs r0, r3
    movs r2, #0
    ldr r3, =0x08150431
    bx r3
pronto:
    bx lr
original:
    ldr r3, =0x08152879
    bx r3
.ltorg
