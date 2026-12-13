ENTRY(entry)
SECTIONS {
    . = 0x084E7000;
    .text : { *(.text.entry) *(.text*) *(.rodata*) }
    ASSERT(entry == 0x084E7000, "wrong hook destination")
    ASSERT(SIZEOF(.text) <= 0x800, "rival code overlaps next reservation")
}
