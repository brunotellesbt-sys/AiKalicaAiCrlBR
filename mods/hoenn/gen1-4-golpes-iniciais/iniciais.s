.syntax unified
.cpu arm7tdmi
.thumb
.text

@ GiveBoxMonInitialMoveset, starting at 0x081c6d2a.
@ r0 = count (0..4), r4 = move, r5 = buffer, r6 = entry, r7 = level.
@ r9 holds the sentinel 0xffff. The existing shift jumps to next at +2.
start:
    b first
next:
    movs r1, #0
    adds r6, #4
    ldrh r4, [r6]
    cmp r4, r9
    beq done
    b check
first:
    movs r1, #1
check:
    ldrh r3, [r6, #2]
    cmp r3, r7
    bhi done
    cmp r3, #0
    bne regular
    @ Only use the evolution move if this is the sole entry.
    cmp r1, #0
    beq next
    ldrh r3, [r6, #4]
    cmp r3, r9
    bne next
regular:
    lsls r3, r0, #1
    beq append
    movs r1, r3
scan:
    subs r1, #2
    ldrh r2, [r5, r1]
    cmp r2, r4
    beq next
    cmp r1, #0
    bne scan
    cmp r0, #4
    beq shift
append:
    strh r4, [r5, r3]
    adds r0, #1
    b next
done:
.set shift, start + 0xc2
