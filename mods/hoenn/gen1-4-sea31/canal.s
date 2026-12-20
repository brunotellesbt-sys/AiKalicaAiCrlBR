.syntax unified
.cpu arm7tdmi
.thumb
.text
.balign 4
@ r0 = grupo * 256 + mapa. r1 e r2 = coordenadas locais.
@ A saída do porto aponta para a linha de Surf do Atlas na coluna 204.
position:
    ldr r3, =0x2531
    cmp r0, r3
    bne sea
    cmp r2, #26
    bne previous
    cmp r1, #11
    blo previous
    cmp r1, #15
    bhi previous
    b pin
sea:
    ldr r3, =0x5a42
    cmp r0, r3
    bne previous
    cmp r2, #17
    bhi previous
    cmp r1, #1
    blo previous
    cmp r1, #5
    bhi previous
pin:
    ldr r0, =0x36cc
    bx lr
previous:
    ldr r3, =0x084eae01
    bx r3
.ltorg

.org 0x40
@ O save antigo pode conter a parede e blocos vazios em vez do vizinho.
@ Recarregar a janela da grade somente nas proximidades da nova passagem.
resume:
    ldrh r1, [r0,#4]
    ldr r2, =0x3125
    cmp r1, r2
    bne south
    ldrh r1, [r0,#2]
    cmp r1, #20
    blo fallback
    b refresh
south:
    ldr r2, =0x425a
    cmp r1, r2
    bne fallback
    ldrh r1, [r0]
    cmp r1, #13
    bhi fallback
    ldrh r1, [r0,#2]
    cmp r1, #24
    bhi fallback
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
    ldr r3, =0x084eae21
    bx r3
.ltorg

.org 0xa0
@ Na travessia, r0 aponta para o novo layout e r9 para o banco primário
@ anterior. Só os metatiles mudam entre os dois bancos. Os 640 tiles
@ primários já estão na VRAM. O chamador ainda atualiza paletas, animações
@ e o banco secundário. Não acumular cópias de 20 KiB na RAM.
graphics:
    mov r1, r9
    ldr r2, =0x093c5304
    cmp r0, r2
    bne toward_sea
    ldr r2, =0x090b8960
    b match
toward_sea:
    ldr r2, =0x0948bb88
    cmp r0, r2
    bne reload
    ldr r2, =0x090b81e0
match:
    cmp r1, r2
    bne reload
    bx lr
reload:
    ldr r3, =0x08152879
    bx r3
.ltorg
