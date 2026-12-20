/* Continue guarda uma cópia da câmera e duas cópias do avatar. */
typedef unsigned short u16;

static void avatar(u16 *obj, int x, int y) {
    for (int i = 0; i < 16; ++i, obj += 18) {
        if (!(obj[0] & 1) || (obj[4] & 255) != 255)
            continue;
        for (int p = 6; p <= 10; p += 2) {
            obj[p] = x + 7;
            obj[p + 1] = y + 7;
        }
    }
}

__attribute__((used,noinline)) void refresh(u16 *save, const u16 *unused) {
    int x = save[0], y = save[1];
    switch (save[2]) {
    case (12 << 8) | 37: if (x < 10 || y < 9) return; break;
    case (45 << 8) | 37: if (x > 7 || y < 129) return; break;
    case (46 << 8) | 37: if (x < 18 || (y > 6 && (x < 26 || y < 34))) return; break;
    case (13 << 8) | 37: if (x > 25 || y > 10) return; break;
    case (18 << 8) | 37: if (y < 23) return; break;
    case (15 << 8) | 37:
        if (x == 1 && y >= 1 && y <= 5)
            y = 6;  /* Enseada isolada a oeste da praia. */
        else if (!((x <= 8 && y <= 12) || (x >= 27 && y >= 33)))
            return;
        break;
    case (56 << 8) | 37:
        if (x < 18 || x > 23 || y < 89 || y >= 100) return;
        y = 88; /* Abaixo das duas pedras. Manter o jogador em Surf. */
        if (x == 20) x = 19;
        if (x == 21) x = 22;
        break;
    default:
        return;
    }
    if (x != save[0] || y != save[1]) {
        save[0] = x;
        save[1] = y;
        avatar((u16 *)0x02001590, x, y);
        avatar(save + 0x15f0 / 2, x, y);
    }
    /* Recarregar o terreno e as projeções pela grade atual. */
    for (int i = 0; i < 256; ++i)
        save[0x34 / 2 + i] = 0;
}
