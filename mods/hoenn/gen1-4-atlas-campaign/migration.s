.syntax unified
.cpu arm7tdmi
.thumb

/* Enter after the original lookup saved r4-r7 and lr. The native loop
 * consumes r4 (row), r5 (index), r7 (count) and the packed map in r1. */
lookup:
    push {r0-r4}
    ldr r0, geometry_version
    ldr r4, var_get
    bl call_r4
    cmp r0, #9
    beq appended_rows
    movs r5, #0
    ldr r4, all_moves
    b search
appended_rows:
    ldr r5, old_count
    ldr r4, new_moves
search:
    pop {r0-r3}
    add sp, #4
    lsls r0, r0, #8
    orrs r1, r0
    ldr r7, total_count
    ldr r0, native_loop
    bx r0
call_r4:
    bx r4
.balign 4
geometry_version: .word 0x40dc
var_get:          .word 0x0811e4a1
all_moves:        .word 0x09ff9000
old_count:        .word 877
new_moves:        .word 0x09ff9000 + 877 * 12
total_count:      .word 1585
native_loop:      .word 0x08187f85

/* Version 9 already removed the swimmer on J. Repeat this work only for
 * older saves, as in prepare_atlas_approved_routes.migrate. */
.org 0x80
swimmer:
    push {r0, lr}
    ldr r0, geometry_version_id
    ldr r3, get_version
    bl call_r3
    cmp r0, #9
    pop {r0, r3}
    bhs finish
    movs r6, #1
    ldr r3, swimmer_offset
    adds r1, r5, r3
    ldr r2, objects_offset
    ldr r3, native_swimmer
    bx r3
finish:
    ldr r3, native_finish
call_r3:
    bx r3
.balign 4
geometry_version_id: .word 0x40dc
get_version:         .word 0x0811e4a1
swimmer_offset:      .word 0x15f8
objects_offset:      .word 0x15f0
native_swimmer:      .word 0x08189481
native_finish:       .word 0x0818901f
