ENTRY(add)
SECTIONS {
    . = 0x09FDA800;
    .text : { *(.text*) *(.rodata*) }
    ASSERT(SIZEOF(.text) <= 0x1600, "limite da reserva da mochila")
}
