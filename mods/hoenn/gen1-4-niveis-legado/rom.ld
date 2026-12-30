ENTRY(entry)
SECTIONS {
    . = 0x084E7640;
    .text : { *(.text.entry) *(.text*) *(.rodata*) }
    ASSERT(entry == 0x084E7640, "wrong entry point")
    ASSERT(SIZEOF(.text) <= 0x1C0, "overlaps the next trainer patch")
}
