/* O mesmo Continue do #302, com a ponta norte da ilhota 90.64. */
#define refresh refresh_beach
#include "../gen1-4-praias/continuar.c"
#undef refresh

__attribute__((used,noinline)) void refresh(u16 *save, const u16 *table) {
    u16 *view = save + 0x34/2;
    int x = save[0], y = save[1];
    /* Só o cache antigo tem mar no centro. Quem já está a pé fica no lugar. */
    if (save[2] == 0x405a && view[7*15+7] == 0x112b &&
        x >= 13 && x <= 17 && y >= 15 && y <= 17 &&
        !(y == 15 && (x == 13 || x == 17)) &&
        !(y == 17 && (x == 15 || x == 16))) {
        /* Retomar no mesmo canal, ainda em Surf, à frente da praia nova. */
        int next = (x == 13 || x == 17) ? 15 : 14;
        for (int k = 0; k < 2; k++) {
            u16 *o = k ? save + 0x15f0/2 : (u16 *)0x02001590;
            for (int i = 0; i < 16; i++, o += 18)
                if ((o[0] & 1) && (o[4] & 255) == 255)
                    for (int j = 7; j <= 11; j += 2) o[j] = next + 7;
        }
        save[1] = next;
        for (int i = 0; i < 256; i++) view[i] = 0;
        return;
    }
    refresh_beach(save, table);
}
