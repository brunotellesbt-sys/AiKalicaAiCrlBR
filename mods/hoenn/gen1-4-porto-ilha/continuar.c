/* Descartar a janela de blocos guardada no save antigo só perto da obra.
 * O Continue anterior continua responsável pelos barcos e pelo avatar. */
typedef unsigned short u16;

void refresh(u16 *save, const u16 *unused) {
    int x = save[0], y = save[1];
    if ((save[2] == ((16 << 8) | 37) && x >= 14 && y >= 7) ||
        (save[2] == ((52 << 8) | 37) && x <= 9 && y >= 7 && y <= 35)) {
        for (int i = 0; i < 256; ++i)
            save[0x34 / 2 + i] = 0;
    }
}
