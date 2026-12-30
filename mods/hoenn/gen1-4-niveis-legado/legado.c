// O seletor recebe r4 = Pokémon, r5 = cópia do TrainerMon e r7 = frame.
// Ao terminar, retoma o filtro de Nicolas, que encadeia o de golpes manuais.
typedef unsigned short u16;
struct Rule {
    u16 species, move, alternate, level;
};
#include "rules.h"

__asm__(".section .text.entry,\"ax\",%progbits\n"
        ".thumb\n.global entry\n.thumb_func\nentry:\n"
        "movs r0,r4\nmovs r1,r5\nldr r2,[r7,#36]\nbl filter\n"
        "ldr r3,=0x084e7605\nbx r3\n.ltorg\n.previous\n");

void filter(const unsigned char *mon, u16 *party, unsigned record)
{
    if (!party[6] || mon[84] >= MAX_LEVEL)
        return;
    for (unsigned i = 0; i < sizeof(pairs) / sizeof(pairs[0]); ++i) {
        // Os cinco bits inferiores identificam a regra na tabela.
        unsigned key = pairs[i];
        if (record != 0x084dbc78u + 52u * (1904u + (key >> 5)))
            continue;
        const struct Rule *r = &rules[key & 31];
        if (party[10] != r->species || mon[84] >= r->level)
            continue;
        for (unsigned j = 6; j < 10; ++j)
            if (party[j] == r->move)
                party[j] = r->alternate;
    }
}
