.syntax unified
.cpu arm7tdmi
.thumb
.text
/* O seletor antigo só distinguia Alola, Galar e Hisui.
 * O ramo comum fica fixo em todas as áreas da campanha. */
.thumb_func
JourneyEvolutionRegion:
    movs r0, #1                      @ REGION_KANTO
    bx lr

/* Fishing_CheckForBite só chega aqui se a água tiver tabela de pesca.
 * Entrada: r0 = taxa com bônus, r6 = sorteio inclusivo de 1 a 100.
 * O chamador compara r0 com r6 ao voltar. */
.thumb_func
JourneyFishingChance:
    push {r4, lr}
    bl . + (0x179cbc - 0x1795a2)            @ aplica o fator do habitat uma vez
    cmp r0, #34
    bhs .Ltaxa
    movs r0, #34
.Ltaxa:
    ldr r2, =0x030052cc              @ gSaveBlock1Ptr
    ldr r2, [r2]
    ldr r3, =0x2198 + 2 * 0x4e      @ antiga variável 0x404E
    adds r2, r2, r3
    movs r1, #0
    cmp r0, r6
    bhs .Lsalvar                     @ já mordeu pelo sorteio
    ldrh r3, [r2]
    cmp r3, #0xf2
    beq .Lgarantir
    movs r1, #0xf1                   @ inclusive saves antigos com 0..3
    cmp r3, #0xf1
    bne .Lsalvar
    adds r1, #1
    b .Lsalvar
.Lgarantir:
    movs r0, #100
.Lsalvar:
    strh r1, [r2]
    pop {r4, pc}
    .pool
