.syntax unified
.cpu arm7tdmi
.thumb
.text
.balign 4

@ JourneyPrepareGymLeader receives a Trainer whose party pointer identifies
@ the encounter even after the engine has copied the record. Both parties
@ are exclusive to these two slots in Gen 1–4.
.equ PETALBURG, 0x08526d2c
.equ LILYCOVE,  0x08527314

count:
    ldr r3, [r7, #8]
    ldr r0, =PETALBURG
    cmp r3, r0
    beq rival
    ldr r0, =LILYCOVE
    cmp r3, r0
    beq leader
    @ Replay the original split between regional and extra gyms.
    cmp r4, #17
    bls regional
    ldr r3, =0x08170c37
    bx r3
regional:
    bx lr
rival:
    movs r3, #1
    b badges
leader:
    movs r3, #2
badges:
    push {r3, lr}
    ldr r3, =0x081749bd  @ JourneyTotalBadgeCount
    bl indirect
    pop {r2, r3}
    adds r3, r0, r2
    cmp r3, #6
    bls ready
    movs r3, #6
ready:
    ldr r0, =0x08170c4d  @ store size and resume normal team generation
    bx r0
indirect:
    bx r3
.ltorg

.org 0x80
@ r0 = trainer, r1 = family (0 is the ace, generated last), r2 = real level.
@ Only friendship has no level in the species table. Use a training step
@ for those babies, then let the ROM enforce the entire ancestry chain.
species:
    push {r4}
    ldr r3, [r0, #8]
    ldr r4, =PETALBURG
    cmp r3, r4
    beq team_rival
    ldr r4, =LILYCOVE
    cmp r3, r4
    beq team_leader
    pop {r4}
    ldr r3, =0x0816ffe9  @ original LeaderSpecies for other trainers
    bx r3
team_rival:
    adr r3, rival_families
    b choose
team_leader:
    adr r3, fairy_families
choose:
    lsls r1, r1, #3
    adds r3, r3, r1
    ldrb r0, [r3, #4]
    cmp r2, r0
    blo baby
    ldrh r0, [r3, #0]
    b legal
baby:
    ldrh r0, [r3, #2]
legal:
    movs r1, r2
    pop {r4}
    ldr r3, =0x081796b9  @ JourneyTrainerSpecies(species, level)
    bx r3
.ltorg

.macro family final, baby=0, friendship=0
    .hword \final, \baby
    .byte \friendship, 0, 0, 0
.endm
.balign 4
rival_families:
    family 282           @ Gardevoir
    family 301           @ Delcatty
    family 407, 406, 18  @ Roserade, Budew
    family 462           @ Magnezone
    family 334           @ Altaria
    family 303           @ Mawile
fairy_families:
    family 282           @ Gardevoir
    family 40            @ Wigglytuff
    family 210           @ Granbull
    family 468, 175, 20  @ Togekiss, Togepi
    family 184, 298, 10  @ Azumarill, Azurill
    family 303           @ Mawile

.org 0x180
@ Only GetEvolutionTargetSpecies' EVO_ITEM branch receives this hook.
@ No change to encounter tables, dex limits or level-up evolutions.
item_allowed:
    ldr r3, =900
    cmp r0, r3
    bne normal_filter
    mov r3, fp
    cmp r3, #123
    bne normal_filter
    ldr r3, =795
    cmp r8, r3
    bne normal_filter
    movs r0, #1
    bx lr
normal_filter:
    ldr r3, =0x08179689
    bx r3
.ltorg
