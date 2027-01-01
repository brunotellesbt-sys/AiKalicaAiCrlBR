.syntax unified
.cpu arm7tdmi
.thumb

@ Substitui o GPS e o Continue do #404 até o início de pier.
@ O GPS já voltou ao #357. A pilha é a mesma de rumo.s:resume.
.global resume
resume:
    push {r4,lr}
    ldr r3,=0x0851fd41
    bl invoke
    ldr r4,=0x030052cc
    ldr r4,[r4]
    ldrh r0,[r4,#4]
    ldrh r1,[r4]
    ldrh r2,[r4,#2]
    ldr r3,=0x3e5e
    cmp r0,r3
    bne south
    @ A curva 94.62 volta de 41 para 8 colunas. Preservar toda
    @ posição ainda válida, inclusive a saída a leste em x=7.
    cmp r1,#7
    blo refresh
    bne extended
    cmp r2,#3
    bhs refresh
    b edge
extended:
    cmp r1,#33
    bls edge
    subs r1,#33
    b move
edge:
    movs r1,#6
    b move
south:
    @ O #357 já trata a junção, o leste e o sul até x=63.
    ldr r3,=0x2c00
    cmp r0,r3
    bne neighbours
    cmp r2,#39
    bne original
    cmp r1,#64
    blo original
    cmp r1,#78
    bhi original
    movs r2,#38
move:
    ldr r3,=0x084ebdf3
    bx r3
neighbours:
    ldr r3,=0x1b5e
    cmp r0,r3
    beq refresh
    ldr r3,=0x435e
    cmp r0,r3
    beq refresh
    ldr r3,=0x4a5e
    cmp r0,r3
    bne original
refresh:
    ldr r3,=0x084ebe0f
    bx r3
original:
    ldr r3,=0x084ebd9b
invoke:
    bx r3
.ltorg
