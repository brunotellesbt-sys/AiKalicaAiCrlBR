.syntax unified
.cpu arm7tdmi
.thumb
.text

@ A função original recebe layout, x e y com margem de sete, e recife.
@ A chamada só ocorre quando o jogo precisa desenhar o fundo do mapa.
oceano:
.org INICIO
mata:
    mov ip,r3
    ldr r3,=ROTA106
    cmp r0,r3
    bne normal
    cmp r2,#27                  @ y >= 20
    blt normal
    cmp r1,#34                  @ x >= 27, início da encosta
    blt normal
    cmp r1,#67                  @ x < 60, início de Dewford
    bge normal
    cmp r1,#47                  @ x >= 40, prolongar as árvores
    blt encosta
    ldr r0,=0x243
    bx lr
encosta:
    @ Repetir as faces verticais da última linha da montanha de J22.
    ldr r0,[r0,#12]
    ldr r3,=(19*80-7)*2
    adds r0,r3
    lsls r1,r1,#1
    ldrh r0,[r0,r1]
    bx lr
normal:
    mov r3,ip
    b oceano
.ltorg
