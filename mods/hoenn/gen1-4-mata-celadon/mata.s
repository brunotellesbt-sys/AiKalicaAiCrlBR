@ MapGridGetMetatileIdAt, somente células indefinidas, após o canto da Rota 114.
@ r4 e r6 incluem as sete células de margem de cada lado.
.syntax unified
.cpu arm7tdmi
.thumb
.global mata
.thumb_func
mata:
    @ As conexões reais já foram copiadas para a grade. O restante
    @ da moldura de Celadon pertence à mata, inclusive nas diagonais.
    ldr r2, =0x02001aa0
    ldr r2, [r2]
    ldr r3, =0x0937ed7c          @ layout ativo de Celadon
    cmp r2, r3
    bne original
    subs r0, r4, #7              @ x local para o cálculo de borda do motor
    ldr r3, =0x0815170b          @ repetir a mata 2x2 do próprio J487
    bx r3
original:
    subs r3, r6, #7
    str r3, [sp, #4]
    bx lr
.ltorg
