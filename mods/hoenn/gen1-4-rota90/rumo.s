.syntax unified
.cpu arm7tdmi
.thumb

@ r0 = grupo e número, r1 = x, r2 = y. Devolver x | y << 8.
.global gps
gps:
    cmp r0,#44
    beq r129
    ldr r3,=0x5e19
    cmp r0,r3
    beq junction
    ldr r3,=0x5e1b
    cmp r0,r3
    beq r90
    ldr r3,=0x5e31
    cmp r0,r3
    beq r91
    ldr r3,=0x5e3e
    cmp r0,r3
    beq elbow
    ldr r3,=0x0851fe51
    bx r3
r129:
    @ A 129 fica junto da 128. Não projetar o GPS no mar vazio a oeste.
    ldr r0,=0x6080
    bx lr
junction:
    ldr r0,=0x6180
    movs r3,#1
    lsls r3,#8
    cmp r2,#16
    blo done
    adds r0,r3
    cmp r2,#22
    blo done
    adds r0,r3
    bx lr
elbow:
    ldr r0,=0x6380
    cmp r2,#3
    blo done
    ldr r0,=0x6480
    bx lr
r90:
    adds r1,#3
    ldr r0,=0x627c
    b horizontal
r91:
    cmp r2,#7
    blo straight
    ldr r0,=0x6377
    bx lr
straight:
    ldr r0,=0x6274
horizontal:
    lsrs r1,#3
    adds r0,r1
done:
    bx lr
.ltorg

@ Só realocar quem parou em um dos blocos que viraram recife.
@ O mapa não muda. Recarregar os 15 x 14 blocos da câmera salvos na bateria.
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
    ldr r3,=0x315e
    cmp r0,r3
    bne other
    cmp r2,#7
    blo refresh
    cmp r1,#25
    bhs refresh
    movs r2,#4
    b move
other:
    ldr r3,=0x195e
    cmp r0,r3
    bne south
    cmp r1,#0
    bne refresh
    cmp r2,#7
    blo refresh
    cmp r2,#12
    bhi refresh
    movs r1,#1
    b move
south:
    ldr r3,=0x3e5e
    cmp r0,r3
    beq refresh
    ldr r3,=0x3b5e
    cmp r0,r3
    beq refresh
    ldr r3,=0x2c00
    cmp r0,r3
    bne exit
    cmp r1,#79
    bne coast
    cmp r2,#24
    blo refresh
    cmp r2,#38
    bhi refresh
    movs r1,#78
    b move
coast:
    cmp r2,#39
    bne refresh
    cmp r1,#40
    blo exit
    cmp r1,#63
    bhi exit
    movs r2,#38
move:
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
exit:
    pop {r4,pc}
invoke:
    bx r3
.ltorg

@ O mesmo tratamento da curva de Mirage nas demais trocas de banco
@ destas passagens. Usar o tamanho do banco de destino e liberar o buffer.
.global graphics
graphics:
    ldr r2,=0x094d3018
    cmp r0,r2
    beq hoenn
    ldr r2,=0x094d752c
    cmp r0,r2
    beq hoenn
    ldr r2,=0x094d6468
    cmp r0,r2
    beq kanto
    ldr r2,=0x094d8aa4
    cmp r0,r2
    beq kanto
    ldr r2,=0x094d9918
    cmp r0,r2
    bne fallback
kanto:
    ldr r2,=0x090b9050
    cmp r9,r2
    bne fallback
    movs r1,#160
    b copy
hoenn:
    ldr r2,=0x090b8960
    cmp r9,r2
    bne fallback
    movs r1,#128
copy:
    lsls r1,#2
    ldr r0,[r0,#16]
    movs r2,#0
    ldr r3,=0x08150431
    bx r3
fallback:
    ldr r3,=0x0851fea1
    bx r3
.ltorg
