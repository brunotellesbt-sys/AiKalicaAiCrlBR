ENTRY(Prepare)
SECTIONS {
 . = 0x084EF000;
 .text : {
    *(.text.entry)
    . = 0x300;
    *(.text.redraw)
    *(.text*) *(.rodata*)
 }
 ASSERT(Prepare == 0x084EF000, "prepare")
 ASSERT(Redraw == 0x084EF300, "redraw")
 ASSERT(SIZEOF(.text) <= 0x400, "overflow")
}
