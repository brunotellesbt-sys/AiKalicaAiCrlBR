/* O leitor de bordas já descartou blocos reais e conexões carregadas.
 * Usar a mesma margem do outro lado antes de consultar o filtro do mar. */
typedef unsigned int u32;
typedef unsigned char u8;
static const u8 *const *const savePtr = (const u8 *const *)0x030052cc;
static const u32 *const cells = (const u32 *)TABLE;
typedef struct { int w,h; const unsigned short *border; } Layout;
static const Layout *const *const active = (const Layout *const *)0x02001aa0;

int shore(int x, int y) {
    const u8 *save = *savePtr;
    if ((unsigned)(x | y) <= 255) {
        u32 key = ((u32)save[4]<<24) | (save[5]<<16) | (x<<8) | y;
        unsigned lo = 1, hi = cells[0] + 1;
        while (lo < hi) {
            unsigned mid = (lo + hi) / 2;
            u32 cell = cells[mid];
            if (cell == key) return (*active)->border[0] & 1023;
            if (cell < key) lo = mid + 1;
            else hi = mid;
        }
    }
    return 0;
}
