// Somente para ensaio isolado. O mGBA não carrega a bateria do jogador.
#include "mgba_bridge.c"

static unsigned reg(const char *name) {
    unsigned value;
    if (!core->readRegister(core, name, &value)) abort();
    return value;
}

static void setreg(const char *name, unsigned value) {
    if (!core->writeRegister(core, name, &value)) abort();
}

// Executa o BL real do Continue e para antes da rotina da camada anterior.
// O pequeno trampolim ARM em RAM entra no modo Thumb com a pilha limpa.
int invoke(unsigned call, unsigned entry, unsigned previous) {
    setreg("cpsr", 0xdf);
    setreg("sp", 0x03007e00);
    write32(0x03000000, 0xe59f3000); // ldr r3, [pc]
    write32(0x03000004, 0xe12fff13); // bx r3
    write32(0x03000008, call | 1);
    setreg("pc", 0x03000000);
    int entered = 0;
    for (int i = 0; i < 4000; ++i) {
        unsigned pc = reg("pc");
        // Em Thumb, o PC lido pelo mGBA adianta uma meia palavra.
        if (pc == entry + 2) entered = 1;
        if (pc == previous + 2)
            return entered && reg("sp") == 0x03007e00 && reg("lr") == call + 5;
        core->step(core);
    }
    return 0;
}
