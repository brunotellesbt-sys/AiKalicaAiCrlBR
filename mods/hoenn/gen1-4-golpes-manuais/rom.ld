ENTRY(entry)
SECTIONS {
    . = 0x084E7400;
    .text : { *(.text.entry) *(.text*) *(.rodata*) }
    ASSERT(entry == 0x084E7400, "wrong entry point")
    ASSERT(SIZEOF(.text) <= 0x400, "exceeds remaining space after the #226 selector")
}
