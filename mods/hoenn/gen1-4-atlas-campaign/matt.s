.syntax unified
.cpu arm7tdmi
.thumb

/* Emerald event bytecode, installed at this address in the two campaign ROMs. */
.equ origin, 0x09ff1400
.equ escaped, 0x70
.equ harbor_theft, 0x61
.equ hide_grunts, 0x39c
.equ mossdeep_won, 0x4f6
.macro ptr label
    .4byte origin + (\label - table)
.endm
.macro flag op, id
    .byte \op
    .2byte \id
.endm
.macro branch_flag id, expected, dest
    flag 0x2b, \id
    .byte 0x06, \expected
    ptr \dest
.endm
.macro call_script dest
    .byte 0x04
    ptr \dest
.endm

table:
    .byte 3                      @ ON_TRANSITION
    ptr enter
    .byte 7                      @ ON_RETURN_TO_FIELD, including a cold Continue
    ptr resume
    .byte 0

.org 0x20
gym:
    flag 0x2a, 0x365             @ original clearflag for Mr. Briney
    branch_flag escaped, 0, done
    flag 0x29, hide_grunts
done:
    .byte 0x03                   @ return

.org 0x40
escape:
    flag 0x29, escaped
    flag 0x29, 0x354             @ original hide flag for Lilycove's Aqua grunts
    branch_flag mossdeep_won, 0, done
    flag 0x29, hide_grunts
    .byte 0x03

enter:
    call_script recover
    .byte 0x05                   @ goto original transition, including Matt's sight trigger
    .4byte 0x082ee6eb
resume:
    branch_flag hide_grunts, 0, finish
    call_script recover
    branch_flag hide_grunts, 1, finish
    .byte 0x23                   @ the player's save omitted the hidden objects
    .4byte origin + (spawn_visible - table) + 1
finish:
    .byte 0x02                   @ end

recover:
    branch_flag mossdeep_won, 0, done
    branch_flag harbor_theft, 0, done
    branch_flag escaped, 1, done
    flag 0x2a, hide_grunts
    .byte 0x03

.balign 4
spawn_visible:
    movs r0, #0
    movs r1, #0
    ldr r3, spawn_function
    bx r3                        @ TrySpawnObjectEvents(0, 0), in camera range only
.balign 4
spawn_function: .word 0x08129fb9
