// Continue só deve reposicionar quem ficaria sobre um recife novo.
// Os demais saves, inclusive os já feitos no novo canal, mantêm sua posição.
#define MAPA(g, n) ((n) << 8 | (g))
void refresh(unsigned short *save, const unsigned short *unused)
{
    unsigned x = save[0], y = save[1];
    switch (save[2]) {
    case MAPA(90, 53):  // Coast23
        if (x < 8 && y == 0)
            save[0] += 8;
        break;
    case MAPA(95, 11):  // Coast01
        if (x < 8 && (y == 0 || (y == 7 && x < 6)))
            save[0] += 8;
        break;
    case MAPA(90, 40):  // Sea040
    case MAPA(94, 95):  // Sea495
    case MAPA(95, 26):  // Cave06
    case MAPA(96, 4):   // Sea509
    case MAPA(94, 72):  // Sea472
    case MAPA(94, 84):  // Coast28
        break;
    default:
        return;
    }
    if (save[0] != x) {
        // A posição também existe no ator ativo e na cópia da bateria.
        for (int k = 0; k < 2; ++k) {
            unsigned short *o = k ? save + 0x15f0 / 2 : (unsigned short *)0x02001590;
            for (int i = 0; i < 16; ++i, o += 18) {
                if ((o[0] & 1) && (o[4] & 255) == 255)
                    o[6] = o[8] = o[10] = save[0] + 7;
            }
        }
    }
    for (int i = 0; i < 256; ++i)
        save[0x34 / 2 + i] = 0;
}
