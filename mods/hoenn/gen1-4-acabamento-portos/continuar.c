typedef unsigned char u8;
typedef unsigned short u16;

/* Uma partida antiga pode ter a treinadora copiada para a água. */
static void restore(u8 *obj, unsigned x) {
    for (int i = 0; i < 16; ++i, obj += 36) {
        if (!(obj[0] & 1) || obj[8] != 1 || obj[9] != 59 || obj[10] != 37)
            continue;
        if (*(u16 *)(obj+12) != 12+7 || *(u16 *)(obj+14) != 6+7)
            continue;
        for (int j = 12; j <= 20; j += 4) {
            *(u16 *)(obj+j) = x+7;
            *(u16 *)(obj+j+2) = 6+7;
        }
    }
}

void refresh(u16 *block, unsigned (*active)(void)) {
    unsigned id = block[2], y = block[1];
    /* Retirar o atendente em cache. Preservar o rival ativo mesmo com a câmera parada. */
    if ((id == 0x0525 || id == 0x0100 || id == 0x2e25 || id == 0x114c) && !active()) {
        for (int i = 0; i < 16; i++) {
            u8 *live = (u8 *)0x02001590 + 36*i;
            u8 *saved = (u8 *)block + 0x15f0 + 36*i;
            if (*(u16 *)(live + 4) == 0x3efd) live[0] &= ~1;
            if (*(u16 *)(saved + 4) == 0x3efd) saved[0] &= ~1;
        }
    }
    if (id == 0x3b25 && y <= 26) {
        unsigned x = block[0] == 9 && y == 6 ? 10 : 9;
        restore((u8 *)0x02001590, x);
        restore((u8 *)block + 0x15f0, x);
    } else if (!(id == 0x1225 && y >= 21) && !(id == 0x3825 && y >= 61 && y <= 88)
               && !(id == 0x1125 && y >= 17) && !(id == 0x3c25 && y <= 7)) {
        return;
    }
    /* Descartar apenas as janelas que alcançam as novas margens. */
    for (int i = 0; i < 256; ++i) block[26+i] = 0;
}
