typedef unsigned char u8;
typedef unsigned short u16;
typedef unsigned int u32;
#define MAP(g,n) ((g)*256+(n))
#define PIN(x,y) ((x)|((y)<<8))
#define SURF (*(volatile u8*)0x02001560 & 8)

/* Zero delegates to the unchanged projection for other maps. */
unsigned position(unsigned id, int x, int y) {
    /* Use the very same center as the chart on dry land. In Surf, the
       existing per-tile projection follows the sea outside the port. */
    if (!(SURF) && (id < 16 || (id >= MAP(37,0) && id <= MAP(37,18)))) {
        const u16 *point = *(const u16 *const *)0x0817aa0c;
        for (unsigned i=0; i<83; i++, point+=6)
            if (point[0]==id) return point[2];
    }
    switch (id) {
    case MAP(76,48): return PIN(87,6);
    case MAP(76,49): return PIN(18,96);
    case MAP(37,44):
        if (x>=59 && y>=6) return PIN(87,6);
        break;
    case MAP(0,19):
        if (x<=19 && y>=47 && y<=56) return PIN(18,96);
        break;
    case MAP(0,13): return PIN(32,67);
    case MAP(0,29):
        if (SURF && y <= 36) return PIN(23,66);
        if (y < 16 && x > 16) return PIN(24 + ((x-16)*7 >> 5),67);
        if (y < 40) return PIN(22,69 + (y >> 4));
        return PIN(20,72 + ((y-40) >> 4));
    case MAP(0,30):
        if (SURF && y >= 26 && y <= 44) return PIN(17,77);
        return PIN(19,74 + (y >> 3));
    case MAP(96,6):
        if (((761+x)>>3) >= 98 && ((241+y)>>3) >= 33)
            return SURF ? PIN(97,35) : PIN(99,32);
        break;
    case MAP(96,7):
        if (y >= 17 && x <= 24) return PIN(13,65);
        return PIN(13 + ((x*11) >> 6),65);
    case MAP(96,8):
        if (y >= 28) return PIN(13 + y-28,77);
        return PIN(13,66 + ((y*13) >> 5));
    case MAP(93,9): return PIN(13,80 + ((y*7) >> 6));
    case MAP(94,2):
        if (y < 8 && x >= 23) return PIN(x < 25 ? 11 : 12,94);
        return PIN(11,y >= 56 ? 101 : 94 + (y >> 3));
    case MAP(93,93): return PIN(16+(x>>3),y < 24 ? 94 : 95);
    case MAP(94,16): return PIN(19,96);
    case MAP(94,28):
        if (x < 17 && y >= 8) return PIN(18,99);
        return PIN(19,y < 9 ? 97 : y < 17 ? 98 : y < 25 ? 99 : 100);
    case MAP(94,73): return PIN(19,100);
    case MAP(94,55): return PIN(14,y < 13 ? 99 : 100);
    case MAP(93,79): return PIN(13,y < 13 ? 89 : 90);
    case MAP(91,44): return PIN(120+(x>>3),59);
    case MAP(91,45): return PIN(124+(x>>3),59);
    case MAP(95,57): return PIN(128+(x>>3),59);
    case MAP(91,43): return PIN(119,59);
    case MAP(91,50): return PIN(116+(x>>3),59);
    case MAP(90,94): if (y >= 41) return PIN((902+x)>>3,59); break;
    case MAP(91,14): if ((459+y)>>3 == 60 && (1048+x)>>3 != 134) return PIN((1048+x)>>3,59); break;
    case MAP(92,44): return PIN(108+(x>>3),73);
    case MAP(92,45): if (y < 16) return PIN(112+(x>>3),73); break;
    case MAP(91,64): if ((1611+x)>>3 == 203 && (490+y)>>3 < 64) return PIN(204,(490+y)>>3); break;
    }
    return 0;
}

static void move(u8 *p, unsigned who, unsigned x, unsigned y) {
    for (unsigned i=0; i<16; i++,p+=36) {
        if (!(p[0]&1) || p[8]!=who) continue;
        if (who != 255 && (p[9]!=60 || p[10]!=93)) continue;
        for (unsigned j=12; j<=20; j+=4) {
            *(u16*)(p+j)=x+7;
            *(u16*)(p+j+2)=y+7;
        }
        return;
    }
}

/* Keep the old SaveBlock, avatar and live object in agreement before mapView. */
void recover(u16 *b) {
    unsigned id=(b[2]>>8)|((b[2]&255)<<8);
    unsigned x=b[0], y=b[1], tx=x, ty=y;
    switch(id) {
    case MAP(93,9):
        if (x>=35 && y>=29) { tx=21; ty=32; }
        break;
    case MAP(95,85): if (y>6 || y==0 || (y==6 && (x==2 || x==3))) {tx=3;ty=4;} break;
    case MAP(93,60):
        if (y>6 || y==0 || (x==4 && y==5) || (y==1 && (x==2 || x==3))) {tx=2;ty=4;}
        move((u8*)b+0x15f0,1,4,5);
        move((u8*)0x02001590,1,4,5);
        break;
    case MAP(95,91): if (y>6 || y==0 || (y==6 && (x==5 || x==6))) {tx=4;ty=4;} break;
    case MAP(93,93):
        if (y<=16 || (y>=23 && x<=15)) {tx=11;ty=20;}
        break;
    case MAP(94,16): if (x<16) tx=20; break;
    case MAP(94,28):
        if ((y<=7 && x<18) || (y>=23 && x<=16)) {tx=20;ty=y;}
        break;
    case MAP(94,73): if (x==1 && y==1) tx=3; break;
    case MAP(94,2): case MAP(95,98): case MAP(94,79): case MAP(94,30):
    case MAP(93,79): case MAP(94,55): break;
    default: return;
    }
    /* Decorative reefs in the remaining channels cannot strand a v13 save. */
    const u8 **groups = (const u8 **)0x09516c90;
    const u8 *header = ((const u8 **)groups[id>>8])[id&255];
    const u32 *layout = *(const u32 **)header;
    const u16 *grid = (const u16 *)layout[3];
    if ((grid[ty*layout[0]+tx] & 0xc00) != 0) {
        switch (id) {
        case MAP(93,93): tx=25;ty=20;break;
        case MAP(94,16): tx=20;break;
        case MAP(94,28): tx=20;break;
        case MAP(95,98): ty=4;break;
        case MAP(94,30): ty=4;break;
        case MAP(93,79): case MAP(94,55): tx=11;ty=14;break;
        default: break;
        }
    }
    if (tx!=x || ty!=y) {
        b[0]=tx;b[1]=ty;
        move((u8*)b+0x15f0,255,tx,ty);
        move((u8*)0x02001590,255,tx,ty);
    }
    for (unsigned i=0;i<256;i++) b[26+i]=0;
}
