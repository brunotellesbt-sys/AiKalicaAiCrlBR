/* Temporary cast, only while a locked conversation is running.
 * No global graphics overrides, object flags, trainers or battle callbacks. */
typedef unsigned char u8;
typedef unsigned short u16;
typedef unsigned int u32;

#define ARG(n) (*(volatile u16 *)(0x0200151e - 2*(n)))
#define Object(i) ((volatile u8 *)(0x02001590 + 36*(i)))
#define Protagonist ((u32 (*)(void))0x0817911d)
#define Graphics ((u16 (*)(u32))0x081791d1)
#define Name ((const u8 *(*)(u32))0x081791bd)
#define Copy ((u8 *(*)(u8 *,const u8 *))0x0821f93d)
#define Spawn ((u8 (*)(u16,u8,u8,short,short,u8))0x08129f45)
#define Remove ((void (*)(volatile u8 *))0x08128629)
#define FIRST 0xe1
#define LAST 0xe5

static int occupied(unsigned x, unsigned y)
{
    for (int i = 0; i < 16; i++) {
        volatile u8 *o = Object(i);
        if ((o[0] & 1) && *(volatile u16 *)(o+16) == x+7
            && *(volatile u16 *)(o+18) == y+7) return 1;
    }
    return 0;
}

void enter(void)
{
    unsigned gfx = ARG(4), pos = ARG(5), alt = ARG(6), role = ARG(7);
    unsigned x = pos & 255, y = pos >> 8;
    if (gfx < 3) {
        /* Red, Leaf, Brendan, May. Each role switches a different pair of bits. */
        unsigned hero = ((Protagonist() - 1) ^ (1 + gfx)) + 1;
        Copy((u8 *)0x0203b4a8, Name(hero));
        gfx = Graphics(hero);
    }
    if (occupied(x, y)) {
        x = alt & 255;
        y = alt >> 8;
        if (occupied(x, y)) return;
    }
    Spawn(gfx, role >> 8, role & 255, x+7, y+7, 0);
}

void leave(void)
{
    for (int i = 0; i < 16; i++) {
        volatile u8 *o = Object(i);
        if ((o[0] & 1) && o[8] >= FIRST && o[8] <= LAST)
            Remove(o);
    }
}
