/* A bateria conserva os blocos da câmera e a orientação anterior do navio. */
typedef unsigned short u16;

static void actors(u16 *o, int x, int y) {
    for (int i = 0; i < 16; ++i, o += 18) {
        if (!(o[0] & 1)) continue;
        if (o[4] == 0x2c0e && (o[5] & 255) == 37) {
            o[3] = (o[3] & 0xff00) | 10;
            o[12] = (o[12] & 0xff00) | 0x44;
            o[16] = (o[16] & 0xff00) | 4;
        }
        if (y && (o[4] & 255) == 255)
            for (int j = 6; j <= 10; j += 2) {
                o[j] = x + 7;
                o[j+1] = y + 7;
            }
    }
}

void refresh(u16 *save, const void *unused) {
    if (save[2] != 0x2c25) return;
    u16 *t = save + 0x1830/2;
    for (int i = 0; i < 64; ++i, t += 12)
        if ((t[0] & 255) == 14 && t[2] == 68 && t[3] == 13)
            t[4] = (t[4] & 255) | (10 << 8);
    if (save[0] < 34) return;
    unsigned x = save[0], y = save[1];
    int dest = 0;
    /* A coluna 71 agora pertence ao contorno ou ao mar exterior.
       Retomar na mesma coluna quando houver água navegável nela. */
    if (x == 71 && y >= 8) {
        save[0] = 70;
        dest = y <= 10 ? 9 : 15;
    } else if (x == 70 && y >= 10 && y <= 14) {
        dest = y == 10 ? 9 : 15;
    } else if (x >= 41 && y >= (x >= 62 && x <= 69 ? 18 : 17)) {
        dest = 16;
    } else if (x >= 66 && x <= 69 && y >= 11 && y <= 13) {
        dest = 14;
    }
    if (dest) save[1] = dest;
    actors((u16 *)0x02001590, save[0], dest);
    actors(save + 0x15f0/2, save[0], dest);
    for (int i = 0; i < 256; ++i) save[0x34/2 + i] = 0;
}
