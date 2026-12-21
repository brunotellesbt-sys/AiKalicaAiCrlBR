/* Recarregar apenas a janela de terreno de um save feito junto às mudanças.
 * O carregamento anterior continua tratando os demais mapas e eventos. */
typedef unsigned short u16;

void refresh(u16 *save, const u16 *unused) {
    int x = save[0], y = save[1];
    switch (save[2]) {
    case 8 << 8:
        if (y < 36) return;
        break;
    case 42 << 8:
        if (x < 68 || y < 22) return;
        break;
    case 43 << 8:
        if (x < 61 || x > 88 || y < 20) return;
        break;
    case (54 << 8) | 94:
    case 86:
    case (1 << 8) | 86:
        break;
    default:
        return;
    }
    for (int i = 0; i < 256; ++i)
        save[0x34 / 2 + i] = 0;
}
