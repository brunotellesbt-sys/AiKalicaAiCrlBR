.section .menu,"a"
.global CounterIV, BottleDescription
.macro jump label
    .byte 0x05
    .long \label
.endm
.macro when cmp,var,value,label
    .byte 0x21
    .short \var, \value
    .byte 0x06, \cmp
    .long \label
.endm
.macro set var,value
    .byte 0x16
    .short \var, \value
.endm
.macro copy to,from
    .byte 0x19
    .short \to, \from
.endm
.macro message label,type=4
    .byte 0x0f,0
    .long \label
    .byte 0x09,\type
.endm
.macro native fun
    .byte 0x23
    .long \fun
.endm
CounterIV:
    .byte 0x6a,0x5a,0xe3
    .short 0,0
    .byte 0,5,0
    .short 0
    .byte 255,5
    .long Supplies,Training,Original,Zero,Leave
    when 1,0x800d,0,0x09ff1832     @ existing EV Poké Mart
    when 1,0x800d,1,0x09ff183c     @ existing ordinary/Gold Bottle Caps
    when 1,0x800d,2,Restore
    when 1,0x800d,3,ZeroMode
End:
    .byte 0x6b,2
Restore:
    set 0x8006,0
    jump Choose
ZeroMode:
    set 0x8006,1
Choose:
    .byte 0x25
    .short 0xa2                   @ ChoosePartyMon
    .byte 0x27
    when 4,0x8004,6,End           @ >= 6, cancelled
    copy 0x8008,0x8004
    native 0x08173d75             @ JourneyHyperStatMenu
    .byte 0x27
    when 4,0x800d,6,End
    copy 0x8007,0x800d
    native PreviewAdjustment
    when 1,0x800d,2,0x083f2c91    @ original level/egg/no-cap messages
    when 1,0x800d,4,0x083f2cab
    when 1,0x800d,5,0x083f2cb8
    when 1,0x800d,3,Already
    when 1,0x8006,0,ConfirmRestore
    message ZeroPrompt,5
    jump Answer
ConfirmRestore:
    message RestorePrompt,5
Answer:
    when 1,0x800d,0,End
    native ApplyAdjustment
    when 1,0x800d,1,Done
    jump End
Already:
    message NoChange
    jump End
Done:
    message Finished
    jump End
