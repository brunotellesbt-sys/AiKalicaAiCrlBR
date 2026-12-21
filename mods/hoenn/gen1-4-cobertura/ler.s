@ Sonda apenas para mGBA. Lê com GetBoxMonData2, sem alterar o presente.
.syntax unified
.cpu arm7tdmi
.thumb
.thumb_func
ler:
    push {r4-r6,lr}
    ldr r4, =0x0203b1e0
    ldr r5, [r4]
    adr r6, campos
loop:
    movs r0,r5
    ldrb r1,[r6]
    adds r6,#1
    cmp r1,#255
    beq fim
    ldr r3, =0x081c5565
    bl chamar
    stmia r4!,{r0}
    b loop
fim:
    pop {r4-r6,pc}
chamar:
    bx r3
.balign 4
campos:
    .byte 18,11,0,48,49,50,51,52,53,255
.ltorg
