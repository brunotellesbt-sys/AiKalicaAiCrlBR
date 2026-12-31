/* Só trocar posições que deixaram de ser navegáveis. Remover a vista
 * antiga antes de o jogo desenhar o contorno e os terrenos vizinhos. */
#define MAP(g,n) ((n) << 8 | (g))
typedef unsigned short u16;

/* A Sea160 não tinha a vista lateral da balsa. Baterias anteriores
 * trazem o molde vazio e o jogo restaura os atores antes do 1º passo. */
static void ferry(u16 *s) {
    u16 *model = s+0x1830/2;
    const u16 *source = (const u16 *)0x084f1e24;
    for (int i=0; i<12; ++i) model[i] = source[i];
    if (s[0] > 7 || s[1] > 5) return;
    for (unsigned k=0; k<2; ++k) {
        u16 *obj = k ? s+0x15f0/2 : (u16 *)0x02001590;
        u16 *slot = 0;
        for (int i=0; i<16; ++i,obj+=18) {
            if (!(obj[0]&1)) slot = obj;
            else if (obj[4]==0x0806 && (obj[5]&255)==37) {
                slot=0;
                break;
            }
        }
        if (!slot) continue;
        /* Modelo do ator no campo. O formato serializado troca
         * os bytes do gráfico e guarda os bits da animação. */
        const u16 *actor = (const u16 *)0x084f1ea8;
        for (int j=0; j<18; ++j) slot[j]=actor[j];
        if (k) {
            slot[0]=0x101;
            slot[1]=0x80;
            slot[2]=0x5801;
        }
    }
}

void refresh(u16 *s) {
    unsigned x = s[0], y = s[1];
    switch (s[2]) {
    case MAP(96,7):
        if (x >= 24 || y >= 32 ||
            (((const u16 *)0x089e6fe8)[24*y+x] & 0xc00)) {
            s[0] = 14;
            s[1] = 9;
        }
        break;
    case MAP(96,8):
        if (y >= 25) s[1] = 23;
        break;
    case MAP(92,69):
        if (!y && x >= 2 && x <= 5) s[1] = 1;
        break;
    case MAP(91,60):
        if (y == 1 && x < 10) s[1] = 2;
        ferry(s);
        break;
    case MAP(0,29): case MAP(92,2): case MAP(92,1): case MAP(92,3):
    case MAP(92,71): case MAP(92,53): case MAP(0,30):
    case MAP(37,8): case MAP(91,82): case MAP(95,56):
    case MAP(0,19): case MAP(93,93): case MAP(94,16): case MAP(94,28):
    case MAP(94,29): break;
    default: return;
    }
    if (x != s[0] || y != s[1]) {
        for (unsigned k=0; k<2; ++k) {
            u16 *obj = k ? s+0x15f0/2 : (u16 *)0x02001590;
            for (int i=0; i<16; ++i,obj+=18)
                if ((obj[0]&1) && (obj[4]&255)==255) {
                    obj[6] = obj[8] = obj[10] = s[0]+7;
                    obj[7] = obj[9] = obj[11] = s[1]+7;
                }
        }
    }
    for (int i=0; i<256; ++i) s[26+i]=0;
}

/* Só para o fundo sem grade. A câmera da cidade não alcança o vizinho
 * diagonal. A câmera da entrada não conhece o lado esquerdo da cidade. */
int background(unsigned layout, int x, int y) {
    if (layout == 0x09380084 && y == 20 && (unsigned)(x-14) < 10)
        return 0x243;
    if (layout == 0x0949f7c0 && y == 0 && (unsigned)(x+6) < 6)
        return 0x243;
    if (layout == 0x0949edfc && (unsigned)(x+7)<17 && y<0 && y>=-6)
        return ((const u16 *)0x0937fcc4)[(y+19)*24+x+14] & 1023;
    if (layout == 0x092df210 && x == -1 && (unsigned)(y-66)<2)
        return 0x1f9;
    /* Continuar o topo da mata acima da foz nas duas câmeras. */
    if (layout == 0x089e8774) {
        x += 10;
        y -= 25;
    } else if (layout != 0x089e871c) {
        return 0;
    }
    if (y < 0 && y >= -7 && x >= 16 && x <= 23) {
        if (x == 16) return 0x192;
        if (x >= 21) return 0x269;
        return 0x26b + ((x-17)&1) + 8*(y&1);
    }
    return 0;
}
