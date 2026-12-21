.syntax unified
.cpu arm7tdmi
.thumb
@ Usar a chave da vila da B2 inclusive dentro dos nove interiores.
.global local
local:
.Llocal:
    ldrb r0, [r2, #5]
    subs r0, #98
    @ Conferir o grupo também, para não capturar mapas de número igual.
    ldrb r1, [r2, #4]
    cmp r1, #96
    bne original
    cmp r0, #9
    bhi original
    movs r0, #62
    lsls r0, r0, #8
    movs r1, r0
    bx lr
original:
    ldr r3, =base_local
    mov ip, r3
    movs r3, #4
    bx ip

.global gps
gps:
    mov r2, fp
    cmp r2, #96
    bne anterior
    cmp r4, #98
    blo anterior
    cmp r4, #107
    bhi anterior
    ldr r0, =0x653
    ldr r3, =0x0817b053
    bx r3
anterior:
    ldr r3, =base_gps
    bx r3

.global salvar
salvar:
    cmp r1, #125
    bne anterior_save
    ldr r2, =0x030052cc
    ldr r2, [r2]
    ldrb r3, [r2, #4]
    cmp r3, #96
    bne anterior_save
    ldrb r3, [r2, #5]
    cmp r3, #98
    blo anterior_save
    cmp r3, #107
    bhi anterior_save
    ldr r1, =0x08451cef
    ldr r3, =0x0821f93d
    bx r3
anterior_save:
    ldr r3, =base_salvar
    bx r3

@ Na praça antiga a vista salva de 15 por 14 células contém a cerca e
@ a antiga borda superior. Recarregar o entorno ao continuar nesse trecho.
.global vista
vista:
    push {r4,lr}
    movs r4, r0
    ldr r3, =0x091d8461
    bl chamar
    ldrh r0, [r4, #4]
    ldr r1, =0x2c25
    cmp r0, r1
    bne fim
    ldrh r1,[r4]
    cmp r1,#43
    blo fim
    ldrh r1,[r4,#2]
    cmp r1,#13
    bhi fim
    adds r4,#52
    movs r1,#105
    movs r0,#0
limpar:
    stmia r4!, {r0}
    subs r1,#1
    bne limpar
fim:
    pop {r4,pc}
chamar:
    bx r3
.ltorg
