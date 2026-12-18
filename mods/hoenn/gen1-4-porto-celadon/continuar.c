/* Atualizar a janela de Continue nas duas margens. Uma posição ocupada
 * por um novo recife volta à água pelo lado de dentro do porto. */
typedef unsigned short u16;
typedef signed short s16;
__attribute__((used,noinline)) void refresh(u16 *block) {
    const u16 *canal = (const u16 *)0x084dd74c;
    const u16 *cidade = (const u16 *)0x0937dabc;
    int celadon = block[2] == 0x0625;
    int channel = block[2] == 0x0960;
    if (block[2] == 0x0a60) {
        /* Na primeira versão havia um navio antes do barqueiro. O Continue
         * atualiza o script do primeiro molde, mas conserva a lista salva. */
        u16 *t = block + 0x1830/2;
        if (t[0] == 0x8c01 && t[12] == 0x3102) {
            for (int i=0; i<8; ++i) t[i]=t[i+12];
            for (int i=12; i<24; ++i) t[i]=0;
            for (int n=0; n<2; ++n) {
                u16 *obj = n ? block + 0x15f0/2 : (u16 *)0x02001590;
                for (int i=0; i<16; ++i, obj+=18)
                    if (obj[4]==0x0a01 && (obj[5]&255)==96) obj[0]&=~1;
            }
        }
        return;
    }
    if (!celadon && !channel && block[2] != 0x0525) return;
    int x0 = (s16)block[0], y0 = (s16)block[1];
    int x=x0, y=y0;
    u16 *cell = block + 0x34/2;
    if (channel) {
        if (y0>27) return;
        /* Uma casa na areia, um casco e uma rocha na água. Manter o modo
         * de deslocamento ao retirar o jogador das células ocupadas. */
        if (x>=19 && x<=25 && (y==13 || y==14)) y=15;
        if ((x==19 || x==20) && (y==19 || y==20)) x=18;
        if ((x==24 || x==25) && y>=16 && y<=18) x=26;
    } else if (!celadon) {
        cidade = (const u16 *)0x0937cb98;
        if (!x && (y < 16 || (y >= 26 && y < 39))) x = 1;
        if (!y && x <= 20) {
            y = 1;
        }
        if (y >= 30 && y < 39 && x == 47) x = 46;
    }
    if (channel || x != x0 || y != y0) {
        if (x != x0 || y != y0) {
            /* SaveBlock1.objectEvents e a cópia de campo guardam as
             * coordenadas anterior, atual e de origem do mesmo jogador. */
            for (int n=0; n<2; ++n) {
                u16 *obj = n ? block + 0x15f0/2 : (u16 *)0x02001590;
                for (int i=0; i<16; ++i, obj+=18) {
                    if ((obj[0]&1) && (obj[4]&255)==255) {
                        obj[6] = obj[8] = obj[10] = x+7;
                        obj[7] = obj[9] = obj[11] = y+7;
                        break;
                    }
                }
            }
            block[0] = x;
            block[1] = y;
        }
        for (int i=0; i<256; ++i) cell[i] = 0;
        return;
    }
    for (int j=0; j<14; ++j) {
        for (int i=0; i<15; ++i, ++cell) {
            int x=x0+i-7, y=y0+j-7;
            if (celadon) {
                if (x>=41 && x<60 && y>=32 && y<40) *cell=cidade[y*60+x];
                if (x>=32 && x<84 && y>=40 && y<47) *cell=canal[(y-40)*52+x-32];
            } else {
                if (x>=0 && x<48 && y>=0 && y<40 &&
                    (x<=4 || y>=38 || (y==3 && (x==8 || x==9)) || (y<2 && x<=20) || (y>=30 && x>=46) ||
                    (y==37 && (x==37 || x==38)))) *cell=cidade[y*48+x];
                if (x>=-7 && x<0 && y>=0 && y<30) *cell=canal[(y+40)*52+x+52];
            }
        }
    }
}
