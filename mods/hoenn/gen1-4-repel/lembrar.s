.syntax unified
.cpu arm7tdmi
.thumb
.text
.balign 4
.thumb_func
@ Task_UseRepel passa o ID do item em r0. Devolver o parâmetro de duração
@ habitual, guardando apenas o tipo do repelente que acaba de ser usado.
lembrar:
    push {r4, lr}
    movs r4, r0
    movs r1, r0
    ldr r0, =ultima
    ldr r3, =0x0811e535   @ VarSet
    bl chamar
    movs r0, r4
    ldr r3, =0x08168b49   @ GetItemHoldEffectParam
    bl chamar
    pop {r4, pc}
chamar:
    bx r3
    .ltorg
