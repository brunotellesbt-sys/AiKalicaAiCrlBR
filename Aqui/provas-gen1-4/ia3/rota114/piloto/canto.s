.syntax unified
.cpu arm7tdmi
.thumb
.global vista
.thumb_func
vista:
    @ At 08151786 the ROM has already checked the grid word is 03ff.
    @ Only the seven by seven southwest corner of the added map projects
    @ the west border of Route 115 (neighbor 92.69). Never touch movement.

    cmp r4,#7
    bhs anterior
    cmp r6,#47
    blt anterior
    cmp r6,#54
    bge anterior
    ldr r3, =0x02001aa0
    ldr r3, [r3]
    ldr r2, =ESTUARY_LAYOUT
    cmp r3,r2
    bne anterior
    ldr r3, =WEST_BORDER
    ldrh r0,[r3]
    lsls r0,r0,#22
    lsrs r0,r0,#22
    ldr r3, =0x08151729
    bx r3
anterior:
    @ Replay both displaced instructions before normal border selection.
    subs r3,r4,#7
    str r3,[sp,#12]
    bx lr
.ltorg
