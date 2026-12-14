@ Called only for the port token 0x3efd, including actors restored from old saves.
@ r0 is the selected rival. r3 points at JourneyStoryHeroGraphics.
.syntax unified
.thumb
.cpu arm7tdmi
.global PortGraphics
.thumb_func
PortGraphics:
    ldr r1, =0x02001506
    ldrh r1, [r1]
    ldr r2, =0x6dcb
    cmp r1, r2
    bne staff
    bx r3
staff:
    ldr r1, =0x030052cc
    ldr r1, [r1]
    ldrb r1, [r1, #5]
    movs r0, #0x21
    cmp r1, #5
    beq done
    movs r0, #0x16
    cmp r1, #1
    beq done
    movs r0, #0x27
    cmp r1, #46
    beq done
    movs r0, #0x1d
done:
    bx lr
.ltorg
