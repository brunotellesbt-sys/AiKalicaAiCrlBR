/* Janela de 15 x 14 casas no Continue. Só preenche a área acrescentada e os recifes removidos. */
typedef unsigned short u16;
typedef signed short s16;
__attribute__((used,noinline)) void refresh(u16 *block, const u16 *delta) {
    unsigned id = block[2];
    if (id != 0x1d00 && id != 0x455c) return;
    int x0 = (s16)block[0]-7, y0 = (s16)block[1]-7;
    u16 *cell = block+0x34/2;
    for (int j=0; j<14; ++j) {
        for (int i=0; i<15; ++i,++cell) {
            int x=x0+i, y=y0+j;
            if (id == 0x1d00) {
                if (x==0 && (y==17 || y==18) && *cell==0x15f9)
                    *cell=0x1170;
                if (x>=0) continue;
                if ((unsigned)(x+63)<63 && (unsigned)(y-8)<32 && *cell==0x3ff)
                    *cell=delta[(y-8)*63+x+63];
            } else {
                if (x>=2 && x<=5 && y==0 && *cell==0x15f9) *cell=0x1170;
                if (y<0 && y>=-31 && x>=1 && x<=7 && *cell==0x3ff)
                    *cell=delta[63*32+(y+31)*7+x-1];
            }
        }
    }
}
