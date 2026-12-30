ENTRY(entry)
SECTIONS {
    . = 0x084E72D4;
    .text : { *(.text.entry) *(.text*) *(.rodata*) }
    ASSERT(entry == 0x084E72D4, "wrong entry point")
    ASSERT(SIZEOF(.text) <= 0x12C, "overlaps manual move filter")
}
