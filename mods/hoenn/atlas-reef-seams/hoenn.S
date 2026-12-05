.syntax unified
.cpu arm7tdmi
.thumb
.text
.align 2
.thumb_func
.global hoenn_champion
hoenn_champion:
    ldr r0, =0x030052cc       @ gSaveBlock1Ptr
    ldr r0, [r0]
    ldr r1, =0x1e30 + (0xb5a / 8)
    ldrb r0, [r0, r1]
    lsrs r0, r0, #2           @ FLAG_SYS_GAME_CLEAR de Hoenn, em qualquer porto
    movs r1, #1
    ands r0, r1
    ldr r1, =0x02001506       @ gSpecialVar_Result
    strh r0, [r1]
    bx lr
    .ltorg
