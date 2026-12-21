.syntax unified
.cpu arm7tdmi
.thumb

.equ CIRCUIT, 0x3e00
.equ VISITED, 0x1acd

@ A B2 chama a faixa de nome com a direção do passo na divisa 42/43.
@ Só o passo para leste (4) entra na vila.
.global border
border:
    push {r4, lr}
    cmp r0, #4
    bne popup
    bl visit
popup:
    ldr r1, =0x0818fa85
    bl jump_r1
    pop {r4, pc}

@ Na troca de mapa, consultar a mesma chave da B2/L1 usada pelo Atlas.
@ Assim o desembarque no terminal também conta, mesmo sem passar pela praça.
.global transition
transition:
    push {r4, lr}
    ldr r2, =0x030052cc
    ldr r2, [r2]
    movs r3, #4
    ldr r1, =0x084ec381
    bl jump_r1
    ldr r1, =CIRCUIT
    cmp r0, r1
    bne scripts
    bl visit
scripts:
    movs r0, #3
    ldr r1, =0x0820bd19
    bl jump_r1
    pop {r4, pc}
visit:
    ldr r0, =VISITED
    ldr r1, =0x0811e631          @ FlagSet
jump_r1:
    bx r1

@ JourneyWorldFlyAllowed. A seção 125 também contém a Rota 25.
.global allowed
allowed:
    ldr r2, =CIRCUIT
    cmp r0, r2
    bne old_allowed
    cmp r1, #125
    bne old_allowed
    ldr r0, =VISITED
    ldr r3, =0x0811ea69          @ FlagGet
    bx r3
old_allowed:
    @ Repor o prólogo, inclusive a exceção da chave de Lavender.
    ldr r2, =0x4c11
    lsls r3, r0, #16
    lsls r1, r1, #16
    push {r4, lr}
    ldr r0, =0x081fe219
    bx r0

@ JourneyWorldFlyDestination. Usar a coordenada externa do retorno 43.
.global destination
destination:
    ldr r2, =CIRCUIT
    cmp r0, r2
    bne old_destination
    cmp r1, #125
    bne old_destination
    movs r0, #43
    ldr r3, =0x081a684d          @ SetWarpDestinationToHealLocation
    bx r3
old_destination:
    push {lr}
    ldr r3, =0x4c11
    lsls r0, r0, #16
    lsls r1, r1, #16
    ldr r2, =0x081fe27d
    bx r2
.ltorg
