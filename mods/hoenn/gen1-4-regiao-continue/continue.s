.syntax unified
.cpu arm7tdmi
.thumb
.text
.global resume
.thumb_func
resume:
    .thumb_set Overworld_GetMapHeaderByGroupAndId, resume - 0x192c  @ 0x081a66cc
    @ CB2_ContinueSavedGame, ROM 0x081a7ff8. Keep r7 for the saved layout.
    ldr r7, [pc, #392]         @ 0x081a8184 = &gSaveBlock1Ptr
    ldr r3, [r7]
    ldrb r0, [r3, #4]          @ location.mapGroup
    ldrb r1, [r3, #5]          @ location.mapNum
    bl Overworld_GetMapHeaderByGroupAndId

    @ GetRegionForSectionId, exactly as on entry through a warp.
    ldrb r2, [r0, #20]
    movs r1, #0
    subs r2, #88
    cmp r2, #103               @ 88..191
    bls kanto
    subs r2, #121
    cmp r2, #3                 @ 209..212
    bhi store_region
kanto:
    movs r1, #1
store_region:
    ldr r3, region
    strb r1, [r3]
    b copy_header
.balign 4
region:
    .word 0x030067d1           @ isFrlg
.org 42
copy_header:                   @ 0x081a8022, r0 still points to the map header
