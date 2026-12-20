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

/* O Continue conserva os moldes de eventos da ROM anterior. Replicar os
 * dois barcos de Five Island e manter os demais objetos nos próprios slots. */
static void boats(u16 *save, int dx, int dy, int first) {
    const u16 *src = (const u16 *)0x092bd10c;
    u16 *dst = save + 0x1830/2 + first*12;
    for (int i=0; i<2; i++, src+=12, dst+=12) {
        for (int n=0; n<12; n++) dst[n]=src[n];
        dst[0]=(src[0]&0xff00) | (first+i+1);
        dst[1]|=0xff00;
        dst[2]-=dx;
        dst[3]-=dy;
        dst[4]=(src[4]&0xff00) | (4+i);
        dst[6]=16;
        dst[7]=37;
    }
    /* Antes do primeiro passo o motor só restaura os atores salvos.
     * Não duplicar um barco que chegou ativo pelo mapa anterior. */
    for (int n=0; n<2; ++n) {
        int x=(n ? 4 : 8)-dx, y=17+n-dy;
        int id=0x1004+n;
        for (int k=0; k<2; k++) {
            u16 *obj=k ? save+0x15f0/2 : (u16 *)0x02001590;
            u16 *free=0;
            for (int i=0; i<16; ++i, obj+=18) {
                if (!(obj[0]&1)) {
                    if (!free) free=obj;
                } else if ((obj[5]&255)==37 && obj[4]==id) {
                    for (int j=6; j<=10; j+=2) {
                        obj[j]=x+7;
                        obj[j+1]=y+7;
                    }
                    free=0;
                    break;
                }
            }
            if (!free || (unsigned)(x-save[0]+9)>18 ||
                (unsigned)(y-save[1]+6)>12) continue;
            int dir=n ? 3 : 1;
            free[0]=k ? 0x101 : 1;
            free[1]=k ? 0x80 : 0;
            /* No save, os bytes do gráfico são invertidos. */
            free[2]=k ? (n ? 0x5801 : 0x3502) : (n ? 0x158 : 0x235);
            free[3]=8+n;
            free[4]=id;
            free[5]=0x1125;
            for (int j=6; j<=10; j+=2) {
                free[j]=x+7;
                free[j+1]=y+7;
            }
            free[12]=dir*17;
            free[13]=0;
            free[14]=255;
            free[15]=0x1515;
            free[16]=dir;
            free[17]=0x7f00;
        }
    }
}

__attribute__((used,noinline)) void refresh(u16 *save, const u16 *unused) {
    int x = save[0], y = save[1];
    switch (save[2]) {
    case (16<<8)|37:
        if (x > 17 || y < 2) return;
        if (!x && y >= 7 && y <= 12) x = 4;
        break;
    case 93:
        boats(save,-19,20,0);
        if (y > 7) return;
        if (!y && x >= 19) y = 1;
        break;
    case (5<<8)|37: if (x < 26 || y < 24) return; break;
    case (80<<8)|95: if (x < 8) return; break;
    case (4<<8)|93: boats(save,5,22,1); if (y > 6 || x > 12) return; break;
    case (52<<8)|92: boats(save,8,-36,0); if (y < 51 || x > 9) return; break;
    case (90<<8)|92: boats(save,-8,12,0); break;
    case (1<<8)|93: boats(save,5,20,0); break;
    case (50<<8)|37:
    case (51<<8)|37: break;
    default: return;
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
