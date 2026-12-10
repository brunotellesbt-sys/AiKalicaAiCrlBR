# Field script for the existing trainer. All menu strings use the game's charmap.
.section .text
.globl Counter
Counter:
    .byte 0x6a, 0x5a                  # lock / faceplayer
    .byte 0xe3                        # dynmultichoice
    .short 0, 0                       # left, top
    .byte 0, 3, 0                     # B enabled, three visible rows, preserve order
    .short 0                          # selected row
    .byte 255, 3                      # no callbacks, three options
    .long Supplies, Training, Leave
    .byte 0x21                        # compare VAR_RESULT, 0
    .short 0x800d, 0
    .byte 0x06, 1                     # goto_if_eq
    .long Shop
    .byte 0x21
    .short 0x800d, 1
    .byte 0x06, 1
    .long Hyper
End:
    .byte 0x6b, 0x02                  # releaseall / end
Shop:
    .byte 0x86                        # native Poké Mart
    .long Stock
    .byte 0x05
    .long End
Hyper:
    .byte 0x0f, 0                     # restore original intro prompt
    .long 0x083f2d7a
    .byte 0x05
    .long 0x083f2bde                  # original callstd / party picker / cap service
.balign 4
Stock:
    .short 65,66,67,68,69,70          # six vitamins
    .short 534,535,536,537,538,539    # six EV-reducing berries
    .short 812,0                      # Fresh-Start Mochi / end
