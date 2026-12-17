@ MapGridGetMetatileIdAt só chega aqui depois de ler MAPGRID_UNDEFINED.
@ r4/r6 são as coordenadas da grade com sete casas de margem.
.syntax unified
.cpu arm7tdmi
.thumb
.global canto
.thumb_func
canto:
    cmp r4, #4                 @ x local de -7 a -3
    bhi original
    cmp r6, #39                @ y local de 32 a 37
    blo original
    cmp r6, #44
    bhi original
    ldr r3, =0x02001aa0        @ layout ativo
    ldr r3, [r3]
    ldr r2, =0x089e8774        @ somente o canal 96.8
    cmp r3, r2
    bne original

    @ 96.8 -> 92.69 -> 92.71 (largura 1) -> 92.74.
    @ x = 26 + r4, y = r6 - 39. Ler o terreno real no terceiro vizinho.
    movs r3, r6
    subs r3, #39
    movs r2, #31
    muls r3, r2
    adds r3, r4
    lsls r3, r3, #1
    ldr r2, =0x094b44b8 + 26 * 2
    ldrh r0, [r2, r3]
    ldr r3, =0x08151725        @ máscara de ID e epílogo da própria rotina
    bx r3
original:
    subs r3, r4, #7
    str r3, [sp, #12]
    bx lr
.ltorg
