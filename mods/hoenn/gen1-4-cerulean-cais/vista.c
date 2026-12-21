/* Só é consultada fora da grade e das conexões carregadas pelo jogo. */
typedef unsigned char u8;

int shore(int x, int y) {
    const u8 *s = *(const u8 *const *)0x030052cc;
    if (s[4] != 37 || s[5] != 44) return 0;
    x -= 7;
    y -= 7;
    if (x >= 72) {
        if (x == 72 && y <= 7) return 0x320;
        if (x == 72 && y == 8) return 0x323; /* canto inferior direito da encosta */
        return 0x12b;
    }
    if (y < 0 && x == 71) return 0x75;
    if (y >= 20 && x >= 40) {
        if (x == 40) return 0x75;
        if (x == 41) return 0x320;
        return 0x12b;
    }
    return 0;
}
