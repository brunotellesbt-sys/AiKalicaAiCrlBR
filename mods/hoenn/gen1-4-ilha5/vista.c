/* Apenas no fundo sem conexão. O motor lê antes a grade física dos vizinhos. */
typedef unsigned char u8;
typedef unsigned short u16;
static const u8 *const *const savePtr = (const u8 *const *)0x030052cc;
static const u16 *const island = (const u16 *)0x093bfb08;

int shore(int x, int y) {
    const u8 *s = *savePtr;
    x -= 7;
    y -= 7;
    switch ((s[4]<<8) | s[5]) {
    case (37<<8)|50:
        /* Fechar a margem atrás dos dois rochedos, na ponta do Resort. */
        return y == 20 && (unsigned)(x-30) < 4 ? 0x243 : 0;
    case (37<<8)|16: break;
    case (92<<8)|90: x -= 8; y += 12; break;
    case (93<<8)|0: x -= 19; y += 20; break;
    case (93<<8)|1: x += 5; y += 20; break;
    case (93<<8)|4: x += 5; y += 22; break;
    case (92<<8)|52: x += 8; y -= 36; break;
    default: return 0;
    }
    if ((unsigned)x <= 10 && y == 20) return 0x243;
    /* A oeste da Rota 67, a coluna virtual já fica atrás da orla. */
    if (x == 7 && (unsigned)(y-13) < 7) return 0x12b;
    if ((unsigned)x <= 6 && (unsigned)(y-7) < 13) {
        int id = island[24*y+x] & 1023;
        if (s[4] == 93 && (unsigned)x < 2 && (unsigned)(y-14) < 2)
            return 0x110 + (y-14)*8 + x;
        return id;
    }
    return 0;
}
