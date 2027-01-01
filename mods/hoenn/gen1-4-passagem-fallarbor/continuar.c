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
        const u16 *actor = (const u16 *)0x084f1e60;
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
    /* O #400 mantém todos os seus acessos. Para quem chegou a usar a
     * primeira versão do PR, corrigir somente casas que voltaram a ser
     * terra ou pedra. Conservar a posição de quem já estava na água. */
    case MAP(96,7):
        if (x < 24 && y <= 10 &&
            (((const u16 *)0x089e6fe8)[63*y+x] & 0xc00)) {
            s[0] = 5;
            s[1] = 11;
        }
        break;
    case MAP(96,8):
        if (((const u16 *)0x089e7fa8)[7*y+x] & 0xc00) s[0] = 3;
        break;
    case MAP(92,2):
        if (y==7 && x>=2 && x<=6) s[1]=6;
        break;
    case MAP(0,19): case MAP(0,20): case MAP(0,30):
    case MAP(94,79): case MAP(92,69):
        break;
    case MAP(93,93):
        /* O miolo entre as paredes foi fechado no #400. */
        if (y>=23 && x>=20 && x<=24 && !(x==24 && y==23)) s[0]=19;
        if (y>=23 && x==31) s[0]=30;
        break;
    case MAP(94,16):
        if (x>=12 && x<=16) s[0]=x<=14 ? 11 : 17;
        if (x==23) s[0]=22;
        break;
    case MAP(94,28):
        if (y<8 && x>=14 && x<=18 && !(x==18 && y==7)) s[0]=13;
        break;
    case MAP(91,60):
        if (y == 1 && x < 10) s[1] = 2;
        ferry(s);
        break;
    case MAP(0,29): case MAP(95,67): case MAP(95,72):
    case MAP(37,8): case MAP(91,82): case MAP(95,56):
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
__attribute__((section(".camera")))
int background(unsigned layout, int x, int y) {
    /* A câmera sul da Sea211 já mostra a foz. Repetir a mesma
     * margem ao cruzar para a Sea236, antes de ela sair da tela. */
    if (layout == 0x094ad430 && x >= 8 && y < 9)
        return ((const u16 *)0x089e6fe8)[(y+23)*63+x-8] & 1023;
    /* Na curva da 104 o último trecho da linha fica no mapa diagonal.
     * Continuar a pedra da coluna 23 da Sea416 até a borda da praia. */
    if (layout == 0x092df210 && x == -1 && (unsigned)(y-59)<9)
        return 0x1f9;
    /* Na 105 a Sea473 já fornece as pedras na penúltima coluna da
     * Coast14. O fundo ao lado dela deve ser água nas duas câmeras. */
    if (layout == 0x092e0b34) {
        if (x == -2 && (unsigned)(y-29) <= 8) return 0x1f9;
        if (x == -1 && (y == 29 || (unsigned)(y-45) <= 9)) return 0x1f9;
        if (x == -1 && (unsigned)(y-30) < 7) return 0x170;
    }
    if (layout == 0x094dada4 && x == 7 && y < 0) return 0x170;
    /* Na 115 o bloco repetido enchia a tela inteira de pedras.
     * Manter uma coluna, interrompida apenas no acesso à Coast15. */
    if (layout == 0x092edeec && x < 0 && y >= 29 && y <= 80)
        return x == -1 ? 0x1f9 : 0x170;
    if (layout == 0x094b3d84 && x == 7 && (unsigned)y >= 8)
        return 0x1f9;
    if (layout == 0x09380084 && y == 20 && (unsigned)(x-14) < 10)
        return 0x243;
    if (layout == 0x0949f7c0 && y == 0 && (unsigned)(x+6) < 6)
        return 0x243;
    if (layout == 0x0949edfc && (unsigned)(x+7)<17 && y<0 && y>=-6)
        return ((const u16 *)0x0937fcc4)[(y+19)*24+x+14] & 1023;
    return 0;
}
