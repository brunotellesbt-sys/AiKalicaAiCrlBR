/* Only the stale west and north edges. A newer map view is left intact. */
typedef unsigned short u16;
typedef signed short s16;
void refresh(u16 *block, const u16 *grid) {
    unsigned id = block[2];
    if (id != 0x1d00 && id != 0x4a5c) return;
    int x0 = (s16)block[0]-7;
    int y0 = (s16)block[1]-7;
    u16 *cell = block + 0x34/2;
    for (int j=0; j<14; ++j) {
        for (int i=0; i<15; ++i,++cell) {
            int x=x0+i, y=y0+j;
            if (id==0x1d00) {
                if (x==0 && y==18 && *cell==0x15f9) *cell=0x1170;
                if (x>=0 || *cell!=0x3ff) continue;
                x+=22;
            } else {
                if (y>=0 || x<17 || x>=31) continue;
                /* This face used to show undefined buffer cells and
                   the water in the last rows of 92.53. Preserve overrides. */
                if (*cell!=0x3ff && *cell!=0x1170) continue;
                x-=17;
                y+=31;
            }
            if ((unsigned)x<22 && (unsigned)y<31 && *cell!=grid[22*y+x])
                *cell=grid[22*y+x];
        }
    }
}
