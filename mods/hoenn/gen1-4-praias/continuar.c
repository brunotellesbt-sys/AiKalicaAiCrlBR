/* O save guarda 15 x 14 blocos ao redor do jogador, inclusive de vizinhos. */
typedef unsigned char u8;
typedef unsigned short u16;
typedef signed short s16;
typedef struct {
    signed char x, y;
    u16 before, after;
} Edit;

static void pier(u16 *save) {
    /* O molde do navio e as duas cópias dos atores ativos sobrevivem ao Continue. */
    u16 *t = save + 0x1830/2;
    for (int i=0; i<64; ++i, t+=12)
        if ((t[0]&255)==14 && t[2]==68 && t[3]==12) t[3]=13;
    int stranded = save[0]==66 && save[1]==13;
    for (int k=0; k<2; ++k) {
        u16 *o = k ? save+0x15f0/2 : (u16 *)0x02001590;
        for (int i=0; i<16; ++i, o+=18) {
            if (!(o[0]&1)) continue;
            if (o[4]==0x2c0e && (o[5]&255)==37 && o[8]==75 && o[9]==19) {
                for (int j=7; j<=11; j+=2) o[j]=20;
            }
            /* A antiga casa de Surf isolada agora pertence ao casco. */
            if (stranded && (o[4]&255)==255) {
                for (int j=6; j<=10; j+=2) {
                    o[j]=72;
                    o[j+1]=20;
                }
                o[5]=(o[5]&255)|0x3300;
                u8 *gfx=(u8 *)o+4;
                if (!gfx[1]) {
                    if (*gfx==0xf5 || *gfx==0xfd || *gfx==2) *gfx-=2;
                    else if (*gfx==0x5c) *gfx=0x59;
                }
            }
        }
    }
    if (stranded) {
        save[0]=65;
        for (int i=0; i<256; ++i) save[0x34/2+i]=0;
    }
}

__attribute__((used,noinline)) void refresh(u16 *save, const u16 *table) {
    if (save[2]==0x2c25) pier(save);
    u16 *view=save+0x34/2;
    if (!view[7*15+7]) return;
    while (*table!=0xffff && *table!=save[2])
        table+=2+3*table[1];
    if (*table==0xffff) return;
    const Edit *e=(const Edit *)(table+2);
    for (int n=table[1]; n; --n, ++e) {
        int x=e->x-(s16)save[0]+7, y=e->y-(s16)save[1]+7;
        if ((unsigned)x>=15 || (unsigned)y>=14) continue;
        u16 *cell=view+y*15+x;
        if (*cell==e->before) *cell=e->after;
    }
}
