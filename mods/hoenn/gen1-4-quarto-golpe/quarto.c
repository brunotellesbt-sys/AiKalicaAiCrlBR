// A entrada recebe o Pokémon em r4 e a cópia da ficha do treinador em r5.
// Mantém o encadeamento de níveis históricos, Nicolas, golpes manuais e rivais.
typedef unsigned short u16;

struct Rule {
    unsigned trainer;
    u16 species, level;
    u16 before[4], after[4];
};

static const struct Rule rules[] = {
#include "slots.h"
};

__asm__(".section .text.entry,\"ax\",%progbits\n"
        ".thumb\n.global entry\n.thumb_func\nentry:\n"
        "movs r0,r4\nmovs r1,r5\nldr r2,[r7,#36]\nbl reserve_slot\n"
        "ldr r3,=0x084e7641\nbx r3\n.ltorg\n.previous\n");

void reserve_slot(const unsigned char *mon, u16 *party, unsigned trainer)
{
    for (unsigned i = 0; i < sizeof(rules) / sizeof(rules[0]); ++i) {
        const struct Rule *r = &rules[i];
        if (trainer != r->trainer || party[10] != r->species || mon[84] < r->level)
            continue;

        for (unsigned j = 0; j < 4; ++j)
            if (party[6 + j] != r->before[j])
                return;

        for (unsigned j = 0; j < 4; ++j)
            party[6 + j] = r->after[j];
        return;
    }
}
