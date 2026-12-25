.syntax unified
.cpu arm7tdmi
.thumb

@ Manter os pontos de retorno da campanha. Ler a posição salva antes da
@ criação dos objetos e pedir o warp nativo só se o lugar deixou de existir.
.global resume
resume:
    push {r4,lr}
    ldr r3,=0x084e6f65
    bl invoke
    ldr r4,=0x030052cc
    ldr r4,[r4]
    ldrh r0,[r4,#4]
    ldrh r1,[r4]
    ldrh r2,[r4,#2]
    ldr r3,=0x605f
    cmp r0,r3
    beq south
    movs r3,#0xff
    ands r3,r0
    cmp r3,#94
    bne coast
    lsrs r3,r0,#8
    cmp r3,#49
    beq bend
    subs r3,#56
    cmp r3,#3
    bls south
    b done
bend:
    cmp r1,#0
    bne done
    cmp r2,#9
    blo done
    cmp r2,#14
    bhi done
    movs r1,#1
    ldr r3,=1570
    b warp
coast:
    ldr r3,=0x2e00
    cmp r0,r3
    beq r131
    ldr r3,=0x2d00
    cmp r0,r3
    beq r130
    ldr r3,=0x2b00
    cmp r0,r3
    beq r128
    ldr r3,=0x0800
    cmp r0,r3
    bne done
    cmp r1,#0
    bne done
    cmp r2,#56
    blo done
    movs r1,#3
    movs r2,#76
    movs r3,#9
    b warp
r128:
    cmp r1,#119
    bne done
    movs r1,#117
    movs r2,#28
    movs r3,#44
    b warp
r130:
    cmp r2,#39
    bne refresh
    cmp r1,#42
    bhs refresh
    movs r2,#38
    ldr r3,=263
    b warp
r131:
    cmp r2,#39
    bne refresh
    cmp r1,#17
    blo refresh
south:
    ldr r0,=0x2e00
    movs r1,#29
    movs r2,#36
    ldr r3,=319
warp:
    strh r3,[r4,#50]
    strh r1,[r4]
    strh r2,[r4,#2]
    movs r3,#255
    lsls r3,#16
    orrs r0,r3
    str r0,[r4,#4]
    str r0,[r4,#12]
    strh r1,[r4,#8]
    strh r2,[r4,#10]
    strh r1,[r4,#16]
    strh r2,[r4,#18]
    ldr r3,=0x08188a81
    bl invoke
refresh:
    adds r4,#52
    movs r0,#0
    movs r1,#105
clear:
    stmia r4!,{r0}
    subs r1,#1
    bne clear
done:
    pop {r4,pc}
invoke:
    bx r3
.ltorg

@ O gancho só é chamado em 0x3FF (sem bloco). Preencher os vazios
@ da câmera acima e abaixo de 94.52 sem alterar a água, os recifes
@ ou os blocos projetados pelos vizinhos. Preservar r1 no caminho antigo.
.global water
water:
    push {r1}
    ldr r3,=0x02001aa0
    ldr r3,[r3]
    ldr r1,=0x094d649c
    cmp r3,r1
    pop {r1}
    bne prior
    ldr r0,=0x170
    ldr r3,=0x08151725
    bx r3
prior:
    ldr r3,=0x0847a401
    bx r3
.ltorg
