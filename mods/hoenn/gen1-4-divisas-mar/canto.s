.syntax unified
.cpu arm7tdmi
.thumb
.global corner
.thumb_func
corner:
    @ Só para MAPGRID_UNDEFINED. Os blocos físicos já foram lidos.
    push {r0-r2,lr}
    movs r0, r4
    movs r1, r6
    bl shore
    cmp r0, #0
    beq prior
    add sp, #16
    ldr r3, =0x08151725
    bx r3
prior:
    pop {r0-r3}
    mov lr, r3
    ldr r3, =0x084f3b51  @ Leitura da Rota 114 e demais projeções
    bx r3
.ltorg
