typedef unsigned char u8;
typedef unsigned short u16;
typedef struct {
    int w, h;
    const u16 *border, *grid;
} Layout;

static const u8 *const *const savePtr = (const u8 *const *)0x030052cc;
static int (*const background)(int, int, int) = (void *)0x081a471d;

/* Só chega aqui quando não existe um bloco real no mapa nem no vizinho.
 * O desenho da borda não muda a colisão da grade virtual. */
int ocean(const Layout *map, int x, int y, int reef) {
    int water = reef == 0x15f9 ? 0x170 : 0x12b;
    x -= 7;
    y -= 7;
    if ((unsigned)y < map->h && (x == -1 || x == map->w))
        x = x < 0 ? 0 : x-1;
    else if ((unsigned)x < map->w && (y == -1 || y == map->h))
        y = y < 0 ? 0 : y-1;
    else
        return water;
    if (map->grid[y*map->w+x] & 0xc00)
        return water;
    const u8 *save = *savePtr;
    return background((save[4]<<8) | save[5], x, y) ? water : reef;
}

/* Na retomada, alterar somente uma pedra ainda presente na janela salva.
 * As coordenadas incluem a faixa de sete blocos copiada dos vizinhos. */
void refresh(u16 *save, const u16 *table) {
    u16 *view = save + 0x34/2;
    if (!view[7*15+7]) return;
    const u16 *pairs = table + 1;
    table = pairs + 2*table[0];
    while (*table != 0xffff && *table != save[2])
        table += 2 + (3*table[1]+1)/2;
    if (*table == 0xffff) return;
    const u8 *e = (const u8 *)(table+2);
    for (int n=table[1]; n; --n, e+=3) {
        int x = e[0] - (short)save[0], y = e[1] - (short)save[1];
        if ((unsigned)x >= 15 || (unsigned)y >= 14) continue;
        u16 *cell = view + y*15+x;
        const u16 *pair = pairs + 2*e[2];
        if (*cell == pair[0]) *cell = pair[1];
    }
}
