/* Reaproveita a rotina e as duas tabelas do #284. A tabela de Pallet é
 * gerada pelo montador a partir dos mesmos blocos conferidos no editor. */
#define refresh refresh_margens
#include "margens.c"
#undef refresh
#include "porto.h"

__attribute__((used,noinline)) void refresh(u16 *block, const u16 *table) {
    refresh_margens(block, table);
    u16 id = block[2], *grid = block + 0x34/2;
    if ((id != 0x0025 && id != 0x2725) || !grid[7*15+7]) return;
    int x = (s16)block[0], y = (s16)block[1];
    for (unsigned n = 0; n < sizeof(porto)/sizeof(*porto); ++n) {
        const Change *c = porto + n;
        int dx = c->x - x, dy = c->y - y;
        if (id == 0x2725) {
            if (c->x >= 24) continue;
            dy -= 30;  /* Linha zero da Rota 21 logo após a linha 29 de Pallet. */
        }
        if ((unsigned)(dx+7) >= 15 || (unsigned)(dy+7) >= 14) continue;
        u16 *word = grid + (dy+7)*15 + (dx+7);
        if (*word != c->old) continue;
        *word = c->next;
        /* Quem salvou sobre água ou sob a ponte volta a pé no mesmo ponto. */
        if (!dx && !dy && c->next >> 12 == 3 &&
            ((c->old >> 12) == 1 || c->old == 0xf305)) {
            actors((u8 *)0x02001590, 1, x, y, 3, 0);
            actors((u8 *)block + 0x15f0, 1, x, y, 3, 0);
        }
    }
}
