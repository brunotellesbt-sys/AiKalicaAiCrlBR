.syntax unified
.cpu arm7tdmi
.thumb

@ Ajuste exclusivo do desenho das células indefinidas da Rota 104.
@ r2 = layout, r4/r6 = coordenadas da grade com o deslocamento de sete.
.thumb_func
.global vista
vista:
    ldr r5,[r2,#8]
    ldr r3,=0x092df210
    cmp r2,r3
    bne pronto
    cmp r4,#47
    bge leste
    cmp r4,#7
    bge pronto
    cmp r6,#38
    blt oeste
    beq pe
    cmp r6,#44
    blt palmas
    cmp r6,#46
    blt orla
    b pronto
leste:
    cmp r6,#57
    bge pronto
    cmp r6,#49
    bgt folha
    beq topo
    cmp r6,#39
    blt folha
    beq pe
palmas:
    adr r5,densa
    b pronto
folha:
    adr r5,floresta
    b pronto
oeste:
    adr r5,pinheiro
    b pronto
topo:
    adr r5,copa
    b pronto
pe:
    adr r5,base
    b pronto
orla:
    adr r5,costa
pronto:
    ldrb r3,[r2,#24]
    bx lr
.balign 4
floresta: .hword 0x05dc,0x05dd,0x05d4,0x05d5
pinheiro: .hword 0x05d4,0x05d5,0x05dc,0x05dd
densa:    .hword 0x04c7,0x04c7,0x04c7,0x04c7
copa:     .hword 0x05f4,0x05f5,0x05f4,0x05f5
base:     .hword 0x05ec,0x05ed,0x05ec,0x05ed
costa:    .hword 0x0479,0x0479,0x0416,0x0416
.ltorg
