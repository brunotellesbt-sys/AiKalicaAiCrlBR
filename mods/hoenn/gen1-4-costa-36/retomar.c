/* O #401 já restaura a balsa e os saves anteriores. Ajustar somente
 * posições que deixaram de existir e limpar a janela das duas margens. */
typedef unsigned short u16;
#define MAP(g,n) (((n)<<8)|(g))
static void *const actors = (void *)0x02001590;

void resume(u16 *s) {
    ((void (*)(u16 *))0x0846dc91)(s);
    unsigned x = s[0], y = s[1];
    switch (s[2]) {
    case MAP(37,8):
        if (y == 15 && x >= 5 && x <= 11) {
            /* Quem estava por baixo da ponte continua de Surf.
             * Não deslocar pedestres salvos sobre as tábuas. */
            u16 *o = actors;
            for (int i=0; i<16; ++i, o+=18) {
                if ((o[0]&1) && (o[4]&255)==255 && ((o[5]>>8)&15)==1) {
                    s[0] = x > 8 ? 8 : x;
                    s[1] = 16;
                    break;
                }
            }
        }
        break;
    case MAP(95,67):
        if (x==7 && y>=17 && y<=24) s[0]=6;
        break;
    case MAP(96,7):
        if (x<=3 && y>=8 && y<=21) s[0]=5;
        break;
    case MAP(92,2): case MAP(96,114): case MAP(96,115):
        break;
    default: return;
    }
    if (x!=s[0] || y!=s[1]) {
        for (int k=0; k<2; ++k) {
            u16 *o = k ? s+0x15f0/2 : actors;
            for (int i=0; i<16; ++i, o+=18)
                if ((o[0]&1) && (o[4]&255)==255) {
                    o[6]=o[8]=o[10]=s[0]+7;
                    o[7]=o[9]=o[11]=s[1]+7;
                }
        }
    }
    for (int i=0;i<210;i++) s[26+i]=0;
}
