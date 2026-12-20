.syntax unified
.cpu arm7tdmi
.thumb

@ A boca da Rota 104 segue a ponta já desenhada em (19,94).
@ O canal norte e todos os pontos fora da passagem mantêm a projeção do #306.
.thumb_func
position:
    cmp r0,#19
    bne previous
    cmp r1,#2
    bhi previous
    subs r3,r2,#0
    subs r3,#45
    cmp r3,#4
    bhi previous
    ldr r0,=0x5e13
    bx lr
previous:
    ldr r3,=0x08516001
    bx r3
.ltorg

.org 0x20
@ Continue do #307 pode sobrepor a colisão do recife antigo. Comparar somente
@ o limite da Rota 104 na janela salva de 15x14. A costa já é tratada no #306.
.thumb_func
resume:
    push {r0-r5,lr}
    ldr r0,=0x030052cc
    ldr r0,[r0]
    ldrh r1,[r0,#4]
    ldr r2,=0x1300
    cmp r1,r2
    bne next
    ldrh r1,[r0]
    cmp r1,#8
    bhi next
    ldrh r2,[r0,#2]
    adds r0,#52
    movs r3,#51                 @ y=44 + borda
    subs r3,r2
    movs r2,#30                 @ 15 palavras por fila
    muls r3,r2
    lsls r1,#1
    subs r3,r1
    adds r3,r0
    adds r3,#16                 @ coluna local 1 + borda
    ldr r1,=0x15f9
    ldr r4,=420
    adds r4,r0
    adds r3,#30                 @ y=45
    movs r2,#5
row:
    cmp r3,r0
    blo skip
    cmp r3,r4
    bhs next
    ldrh r5,[r3]
    cmp r5,r1
    beq stale
skip:
    adds r3,#30
    subs r2,#1
    bne row
    b next
stale:
    @ Invalidar só a vista obsoleta. O motor recarrega a grade sem mover o jogador.
    movs r1,#0
    movs r2,#128
clear:
    stmia r0!,{r1}
    subs r2,#1
    bne clear
next:
    @ Aplicar o atualizador de células do #299 às grades e faixas vizinhas.
    ldr r0,=0x030052cc
    ldr r0,[r0]
    movs r4,r0
    ldr r1,=0x0851ef00
    ldr r3,=0x08477d95
    bl invoke

    @ Só um antigo nadador ao sul dos faróis pode ter perdido o piso.
    ldrh r1,[r4,#4]
    ldr r2,=0x0525
    cmp r1,r2
    bne finish
    ldrh r2,[r4,#2]
    cmp r2,#33
    blo finish
    cmp r2,#38
    bhi finish
    ldr r3,=0x15fb
    ldrb r3,[r4,r3]
    lsls r3,#28
    lsrs r3,#28
    cmp r3,#1
    bne finish
    ldrh r1,[r4]
    cmp r1,#47
    bhi finish
    cmp r1,#24
    bhi east
    cmp r1,#19
    bls west
    movs r1,#19
west:
    cmp r1,#7
    bhs relocate
    movs r1,#7
    b relocate
east:
    cmp r1,#27
    bhs upper
    movs r1,#27
upper:
    @ Evitar o barco no cais leste (34,32) e sua largura visível.
    cmp r1,#33
    blo relocate
    cmp r1,#36
    bhi cap
    movs r1,#37
cap:
    cmp r1,#40
    bls relocate
    movs r1,#40
relocate:
    movs r2,#32
    strh r1,[r4]
    strh r2,[r4,#2]
    adds r1,#7
    adds r2,#7
    ldr r0,=0x15f0
    adds r0,r4
    bl avatar
    ldr r0,=0x02001590
    bl avatar
    @ A janela nova de 15 x 14 fica toda dentro do mapa de Vermilion.
    @ Recarregar o layout real a partir de (x-7, 25) antes do Continue.
    ldrh r1,[r4]
    subs r1,#7
    lsls r1,#1
    ldr r0,=0x0937cb98 + 25 * 96
    adds r0,r1
    movs r1,r4
    adds r1,#52
    movs r2,#14
copy_row:
    movs r3,#15
copy_cell:
    ldrh r5,[r0]
    strh r5,[r1]
    adds r0,#2
    adds r1,#2
    subs r3,#1
    bne copy_cell
    adds r0,#66
    subs r2,#1
    bne copy_row
finish:
    pop {r0-r5}
    pop {r3}
    mov lr,r3
    ldr r3,=0x08477c81
    bx r3
.ltorg

invoke:
    bx r3
avatar:
    movs r5,#16
object:
    ldrb r3,[r0]
    lsls r3,#31
    beq advance
    ldrb r3,[r0,#8]
    cmp r3,#255
    bne advance
    strh r1,[r0,#12]
    strh r1,[r0,#16]
    strh r1,[r0,#20]
    strh r2,[r0,#14]
    strh r2,[r0,#18]
    strh r2,[r0,#22]
    bx lr
advance:
    adds r0,#36
    subs r5,#1
    bne object
    bx lr

.org 0x180
@ DrawWholeMapView usa 16 colunas para uma tela de 15 metatiles.
@ No passo para leste, a 16a coluna nova ocupa no buffer circular
@ a mesma posição da coluna oeste que ainda está saindo de cena.
@ Deixar essa coluna da Rota 38 intacta até o passo normal seguinte.
@ Neste ponto r3 = j+2, r8 = layout atual. A pilha guarda o fp antigo
@ (+12) e o retorno de DrawWholeMapView (+32) antes da chamada.
.thumb_func
next_column:
    lsls r3,r3,#24
    lsrs r7,r3,#24
    cmp r7,#30
    bne done
    ldr r3,=0x092df210
    cmp r8,r3
    bne done
    ldr r3,[sp,#32]
    ldr r2,=0x08136329      @ CameraUpdate, logo após a chamada de desenho
    cmp r3,r2
    bne done
    ldr r3,[sp,#12]
    ldr r2,=0x094cbacc      @ apenas ao sair de J1514
    cmp r3,r2
    bne done
    movs r7,#32
done:
    bx lr
.ltorg
