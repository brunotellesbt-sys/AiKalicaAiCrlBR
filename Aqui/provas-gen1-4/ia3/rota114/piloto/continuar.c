/* Refresh only stale cells of the saved 15 by 14 map view. */
typedef unsigned short u16;
typedef signed short s16;
__attribute__((used,noinline)) void refresh(u16 *block, const u16 *delta) {
    unsigned id = block[2];
    if (id != 0x1d00 && id != 0x1e00) return;
    int x0 = (s16)block[0]-7;
    int y0 = (s16)block[1]-7;
    u16 *cell = block+0x34/2;
    for (int j=0; j<14; ++j) {
        for (int i=0; i<15; ++i,++cell) {
            int x=x0+i, y=y0+j;
            if (id == 0x1d00) {
                if (x==0 && (y==17 || y==18) && *cell==0x15f9) *cell=0x1170;
                if (x>=0) continue;
                x+=40;
            } else {
                if (x==0 && y==0 && *cell==0x1145) *cell=0x1123;
                if (y>=0 || x<0) continue;
                y+=40;
            }
            if ((unsigned)x<40 && (unsigned)y<40 && *cell==0x3ff)
                *cell=delta[y*40+x];
        }
    }
}
