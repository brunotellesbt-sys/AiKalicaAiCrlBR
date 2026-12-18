/* Janela de 15 x 14 casas lida pelo Continue da Gen 1–4. */
typedef unsigned char u8;
typedef unsigned short u16;
typedef signed short s16;
typedef struct {
    signed char x, y;
    u16 old, next;
} Change;

static void place(u8 *obj, int x, int y, int level) {
    for (int k = 12; k <= 20; k += 4) {
        *(u16 *)(obj + k) = x + 7;
        *(u16 *)(obj + k + 2) = y + 7;
    }
    obj[11] = level * 17;
}

static void actors(u8 *p, int shift, int x, int y, int level, int beach) {
    for (int i = 0; i < 16; ++i, p += 36) {
        if (!(p[0] & 1)) continue;
        /* Só o nadador de ID local 4, ainda na posição antiga da ilhota. */
        if (beach && p[8] == 4 && p[9] == 9 && p[10] == 93 &&
            *(u16 *)(p+16) == 34 && *(u16 *)(p+18) == 24)
            place(p,28,18,1);
        if (!shift || p[8] != 255) continue;
        place(p,x,y,level);
        if (level == 3 && !p[5]) {
            /* Red, Leaf, Brendan e May ao retornar ao solo. */
            switch (p[4]) {
            case 0xf5: case 0xfd: case 2: p[4] -= 2; break;
            case 0x5c: p[4] = 0x59; break;
            }
        }
    }
}

__attribute__((used,noinline)) void refresh(u16 *block, const u16 *table) {
    u16 id = block[2], *grid = block + 0x34/2;
    int x = (s16)block[0], y = (s16)block[1], nx = x, ny = y, level = 1;
    u16 center = grid[7*15 + 7];
    if (!center) return;
    /* Cada grupo contém mapa, contagem e alterações. Preservar eventos locais. */
    while (*table != 0xffff && *table != id)
        table += 2 + table[1] * 3;
    if (*table == 0xffff) {
        table = (const u16 *)0x084eca40;
        while (*table != 0xffff && *table != id)
            table += 2 + table[1] * 3;
        if (*table == 0xffff) return;
    }
    const Change *c = (const Change *)(table + 2);
    for (int n = table[1]; n; --n, ++c) {
        int i = c->x - x + 7, j = c->y - y + 7;
        if ((unsigned)i >= 15 || (unsigned)j >= 14) continue;
        u16 *cell = grid + j*15 + i;
        if (*cell == c->old) *cell = c->next;
    }
    /* Posições antigas que ficariam isoladas ou sobre o novo recife. */
    if (id == 0x0760 && x == 34 && y >= 26 && y <= 31 && center == 0x1192) {
        ny = 25;
    } else if (id == 0x1e00 && x >= 0 && x <= 6 && y >= 0 && y <= 29 &&
               center >> 12 == 1 && !(center & 0xc00)) {
        nx = 4; ny = 31;
    } else if (id == 0x0300 && x >= 0 && x <= 9 && y >= 0 && y <= 35 &&
               (center == 0x3170 || center == 0x1170 || (x < 2 && y >= 34))) {
        nx = 19; ny = 5; level = 3;
    } else if (id == 0x095d) {
        if (center >> 12 == 3 && grid[7*15+7] >> 12 == 1) {
            nx = x < 20 ? 14 : 26;
            ny = y == 20 && x >= 24 ? 22 : 17;
            level = 3;
        } else if (center >> 12 == 1 && grid[7*15+7] >> 12 == 3) {
            ny = 14;
        } else if (x == 28 && y == 18) {
            nx = 29;
        }
    }
    int shift = nx != x || ny != y;
    if (!shift && id != 0x095d) return;
    actors((u8 *)0x02001590, shift,nx,ny,level,id == 0x095d);
    actors((u8 *)block + 0x15f0, shift,nx,ny,level,id == 0x095d);
    if (shift) {
        block[0] = nx;
        block[1] = ny;
        for (int i = 0; i < 0x200/2; ++i) grid[i] = 0;
    }
}
