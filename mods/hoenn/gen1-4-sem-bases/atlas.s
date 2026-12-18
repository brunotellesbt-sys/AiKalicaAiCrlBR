.syntax unified
.cpu arm7tdmi
.thumb
.text
@ Fim de .ewram.sbss = 0203bee8. Ambos os tamanhos vêm do chamador.
@ Reservas exclusivas do atlas, fora de gHeap e dos blocos de save.
    ldr r1, =0x0203bf00
    b clear
    ldr r1, =0x0203c800
clear:
    movs r2, #0
zero:
    subs r0, #4
    str r2, [r1,r0]
    bne zero
    movs r0,r1
    bx lr

@ Continue. Os slots antigos não são mais mapas jogáveis.
@ Para um save no interior, recarregar Petalburg pelo warp nativo
@ e reinicializar os objetos. Nenhuma escrita no flash.
.balign 4
resume:
    push {r4,lr}
    ldr r4, =0x030052cc
    ldr r4,[r4]
    @ Descartar somente episódios legados de visita (31) e segredos (38).
    ldr r0,=0x36e0
    adds r0,r4,r0
    movs r1,#25
    movs r3,#0
shows:
    ldrb r2,[r0]
    cmp r2,#31
    beq skip
    cmp r2,#38
    bne next
skip:
    strh r3,[r0]
next:
    adds r0,#36
    subs r1,#1
    bne shows
    ldrb r0,[r4,#4]
    cmp r0,#25
    bne done
    ldrb r0,[r4,#5]
    cmp r0,#24
    bhs done
    ldr r0,=0x00ff0000
    ldr r1,=0x0009000d
    str r1,[r4]
    str r0,[r4,#4]
    str r1,[r4,#8]
    str r0,[r4,#12]
    str r1,[r4,#16]
    movs r0,#1
    strh r0,[r4,#50]
    movs r0,#0
    adds r4,#52
    movs r1,#128
erase:
    stmia r4!,{r0}
    subs r1,#1
    bne erase
    ldr r3,=0x08188a81
    bl thunk
done:
    ldr r3,=0x081a40e1
    bl thunk
    pop {r4}
    pop {r0}
    bx r0
thunk:
    bx r3
.ltorg
