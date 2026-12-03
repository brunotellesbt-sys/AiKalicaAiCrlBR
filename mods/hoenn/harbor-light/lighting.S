.syntax unified
.cpu arm7tdmi
.thumb
.text
.balign 4
.equ MAP_INDOOR, 8
.equ MAP_ROUTE, 6
.equ HARBOR_GROUP, 36
.equ BIRTH_HARBOR, 58
.equ NAVEL_HARBOR, 59
@ First two words expose the Thumb entries used by the nearby veneers.
.word is_lit
.word current_type

.thumb_func
is_lit:
    push {lr}
    movs r3, r0
    bl lighting_type
    subs r0, r3, #1
    cmp r0, #2
    bls yes
    cmp r3, #6
    beq yes
    movs r0, #0
    pop {pc}
yes:
    movs r0, #1
    pop {pc}

.thumb_func
current_type:
    ldr r3, =0x02001aa0
    ldrb r3, [r3, #23]

.thumb_func
lighting_type:
    cmp r3, #MAP_INDOOR
    bne done
    push {r0,r1}
    @ Only inspect the current save after the indoor-type check.
    ldr r0, =0x030052cc
    ldr r0, [r0]
    cmp r0, #0
    beq restore
    @ SaveBlock1.location contains the group and map at offsets 4 and 5.
    ldrb r1, [r0, #4]
    cmp r1, #HARBOR_GROUP
    bne restore
    ldrb r1, [r0, #5]
    subs r1, #BIRTH_HARBOR
    cmp r1, #(NAVEL_HARBOR - BIRTH_HARBOR)
    bhi restore
    movs r3, #MAP_ROUTE
restore:
    pop {r0,r1}
done:
    bx lr
.pool
