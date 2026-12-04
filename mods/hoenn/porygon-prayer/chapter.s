/* Emerald field scripts. Labels are linked at the GBA address assigned by build.py. */
.macro jump target
.byte 5
.long \target
.endm
.macro when var,condition,value,target
.byte 0x21
.short \var,\value
.byte 6,\condition
.long \target
.endm
.macro stage value
.byte 0x16
.short PRAYER,\value
.endm
.macro message label,mode=4
.byte 15,0
.long Text_\label
.byte 9,\mode
.endm
.macro sound value
.byte 0x2f
.short \value
.byte 0x30
.endm
.macro hide flag
.byte 0x29
.short \flag
.endm
.macro show flag
.byte 0x2a
.short \flag
.endm
.macro spawn id,flag
show \flag
.byte 0x55
.short \id
.endm
.macro leave id,flag
hide \flag
.byte 0x53
.short \id
.endm
.macro gesture id,steps
.byte 0x4f
.short \id
.long \steps
.byte 0x51
.short \id
.endm
.macro finish
.byte 0x6b,2
.endm
.set PRAYER,0x4083
.set GALACTIC,0x40fe
.set RESULT,0x800d
.set EQ,1
.set LT,0
.set GE,4
.set LOW,62
.set MIDDLE,64
.set HIGH,66

CenterEntry:
hide 5
hide 6
hide 7
when PRAYER,GE,8,CenterFriends
when PRAYER,GE,5,CenterWithArceus
jump OriginalCenterEntry
CenterFriends:
show 5
show 6
jump OriginalCenterEntry
CenterWithArceus:
show 5
show 7
jump OriginalCenterEntry

CaveEntry:
hide 5
hide 6
hide 7
hide 8
hide 9
hide 10
when PRAYER,EQ,1,CaveFirst
when PRAYER,EQ,2,CaveSecond
when PRAYER,EQ,3,CaveThird
when PRAYER,EQ,4,CaveAudience
when PRAYER,EQ,8,CavePaper
jump OriginalCaveEntry
CaveFirst:
show 5
jump OriginalCaveEntry
CaveSecond:
show 6
jump OriginalCaveEntry
CaveThird:
show 7
jump OriginalCaveEntry
CaveAudience:
show 8
show 9
jump OriginalCaveEntry
CavePaper:
show 10
jump OriginalCaveEntry

/* A regular patient points out the printer. Keep the old interaction. */
Patient:
when GALACTIC,LT,7,OriginalPatient
when PRAYER,EQ,0,PatientHint
jump OriginalPatient
PatientHint:
.byte 0x69
message Hint
.byte 0x6b
jump OriginalPatient

Printer:
.byte 0x69
when PRAYER,GE,8,PrinterEnd
when PRAYER,GE,5,Replay
when PRAYER,GE,1,Directions
when GALACTIC,LT,7,Quiet
message Paper
message Stay,5
when RESULT,EQ,0,Later
.byte 0x97,1,0x97,0
sound 3
spawn 5,5
gesture 5,Crease
message Folding
message Question
message Invitation
stage 1
leave 5,5
finish
Later:
message Later
finish
Quiet:
message Quiet
finish
Directions:
message Directions
finish
PrinterEnd:
message Printed
finish

MemoryOne:
.byte 0x69
when PRAYER,EQ,1,Voice
jump Done
Voice:
gesture 1,Listen
sound MIDDLE
message Voice
stage 2
leave 1,5
spawn 2,6
finish
MemoryTwo:
.byte 0x69
when PRAYER,EQ,2,Drawing
jump Done
Drawing:
gesture 2,Crease
sound LOW
message Drawing
stage 3
leave 2,6
spawn 3,7
finish
MemoryThree:
.byte 0x69
when PRAYER,EQ,3,Meeting
jump Done
Meeting:
sound HIGH
message Meeting
stage 4
leave 3,7
spawn 4,8
spawn 5,9
finish
Audience:
.byte 0x69
when PRAYER,EQ,4,Answered
jump Done
Answered:
.byte 0x2b
.short 0x1b32
.byte 6,1
.long KnownArceus
message WildArceus
jump OfferMemories
KnownArceus:
message KnownArceus
OfferMemories:
sound MIDDLE
message FirstGift
sound LOW
message SecondGift
sound HIGH
message ThirdGift
gesture 5,Bow
gesture 4,Hop
message Ride
stage 5
.byte 0x39,15,2,255
.short 8,5
.byte 0x27,2

Friend:
.byte 0x69
when PRAYER,EQ,8,TwoBirds
when PRAYER,GE,5,Replay
message Folding
finish
TwoBirds:
message TwoBirds
finish
Power:
.byte 0x69
message Power
finish
Replay:
message Keys
sound MIDDLE
.byte 0x28
.short 18
sound LOW
.byte 0x28
.short 18
sound HIGH
finish

KeyMiddle:
.byte 0x69
when PRAYER,LT,5,Silent
when PRAYER,GE,8,Silent
sound MIDDLE
when PRAYER,EQ,5,FirstNote
jump Wrong
KeyLeft:
.byte 0x69
when PRAYER,LT,5,Silent
when PRAYER,GE,8,Silent
sound LOW
when PRAYER,EQ,6,SecondNote
jump Wrong
KeyRight:
.byte 0x69
when PRAYER,LT,5,Silent
when PRAYER,GE,8,Silent
sound HIGH
when PRAYER,EQ,7,LastNote
jump Wrong
FirstNote:
stage 6
message FirstNote
finish
SecondNote:
stage 7
message SecondNote
finish
Wrong:
stage 5
message Wrong
finish
LastNote:
message Refusal
message InvitationTwo
.byte 0x28
.short 35
sound 69
spawn 6,6
gesture 6,Hop
message FourthNote
stage 8
leave 7,7
message Morning
finish
Silent:
message Silent
finish
FoldedPage:
.byte 0x69
message FoldedPage
Done:
finish

Crease:
.byte 1,0x13,0,0x13,2,0xfe
Listen:
.byte 1,0x13,3,0xfe
Bow:
.byte 2,0x1b,0x13,2,0xfe
Hop:
.byte 0x48,0xfe
