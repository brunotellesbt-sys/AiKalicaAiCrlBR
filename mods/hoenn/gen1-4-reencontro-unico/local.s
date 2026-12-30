@ Same Thumb entry and 128-byte slot as ReunionVisibility.
@ Only the three map transitions below call it. Flag 0x1e is temporary.
.syntax unified
.cpu arm7tdmi
.thumb
.global ReunionVisibility
.thumb_func
ReunionVisibility:
    push {r4, lr}
    ldr r0, =0x0b56                  @ Has a starter
    ldr r3, =0x0811ea69              @ FlagGet
    bl call_r3
    cmp r0, #0
    beq hide

    ldr r3, =0x081749bd              @ Total badges
    bl call_r3
    cmp r0, #19
    blo hide
    ldr r1, =0x030052cc
    ldr r1, [r1]
    ldrb r4, [r1, #5]                @ Map number (different at all three stops)
    cmp r4, #22                      @ Route 107, different rival
    bne local_rival
    cmp r0, #20
    bhs show
    b hide

local_rival:
    cmp r0, #21
    blo pallet
    ldr r0, =0x407f
    ldr r3, =0x0811e4a1              @ VarGet
    bl call_r3
    movs r1, #6                      @ Ignore the other two wins
    bics r0, r1
    ldr r1, =0x6d61                  @ Correct save tag and Pallet won
    cmp r0, r1
    bne pallet
    cmp r4, #37                      @ Route 19, including the final hint
    beq show
    b hide
pallet:
    cmp r4, #0                       @ Pallet stays active until its win
    beq show
hide:
    ldr r3, =0x0811e631              @ FlagSet
    b apply
show:
    ldr r3, =0x0811e849              @ FlagClear
apply:
    movs r0, #0x1e
    pop {r4}
    pop {r1}
    mov lr, r1
call_r3:
    bx r3
    .ltorg
