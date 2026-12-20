/* Apenas para uma bateria do #317 em uma célula que deixou de ser água. */
typedef unsigned short u16;

static u16 *player(u16 *events) {
    for (int i = 0; i < 16; ++i, events += 18)
        if ((events[0] & 1) && (events[4] & 255) == 255)
            return events;
    return 0;
}

static void move(u16 *obj, int x, int y) {
    if (!obj) return;
    for (int i = 6; i <= 10; i += 2) {
        obj[i] = x + 7;
        obj[i+1] = y + 7;
    }
}

void refresh(u16 *save, const void *unused) {
    unsigned x = save[0], y = save[1];
    if (save[2] == 0x1225) {
        if (y < 30 && !(y == 29 && x >= 16 && x <= 20)) return;
        x = 15;
        y = 28;
    } else if (save[2] == 0x3825) {
        if (y == 76 && x < 6) {
            x = 13;
            y = 78;
        } else if (y >= 77 && y <= 79 && (x < 12 || (y == 77 && x == 12))) {
            /* Na antiga ponte quem vinha a pé continua na mesma trilha. */
            if (x >= 7 && x <= 10) {
                u16 *obj = player((u16 *)0x02001590);
                if (!obj) return;
                u16 gfx = obj[2];
                if (gfx != 0xf5 && gfx != 0xfd && gfx != 2 && gfx != 0x5c) return;
            }
            x = 13;
            y = 78;
        } else if ((x == 18 || x == 19) && (y == 78 || y == 79)) {
            x = 17;
        } else if ((x == 21 || x == 22) && (y == 79 || y == 80)) {
            x = 20;
        } else return;
    } else return;
    save[0] = x;
    save[1] = y;
    move(player((u16 *)0x02001590), x, y);
    move(player(save + 0x15f0/2), x, y);
    /* A rotina seguinte do #317 já descarta a câmera nessas duas faixas. */
}
