/* Loaded exclusively by the Saffron and Silph map scripts. No global FlagGet hook. */
typedef unsigned char u8;
typedef unsigned short u16;
typedef unsigned int u32;
#define BYTE(p) (*(volatile u8 *)(p))
#define HALF(p) (*(volatile u16 *)(p))
#define WORD(p) (*(volatile u32 *)(p))
#define FLAG_GET ((u32 (*)(u16))0x0811ea69)
#define FLAG_SET ((void (*)(u16))0x0811e631)
#define VAR_SET ((void (*)(u16,u16))0x0811e535)
#define PERMITTED ((u32 (*)(void))0x08172b15)
#define SPAWN ((void (*)(int,int))0x08129fb9)
#define WON 0x181b
#define TEMP_HIDE 0x1d
#define TEMP_RETURN 0x400e
#define LOBBY 47
#define STREET 0x250a
#define DIALOGS 0x084ef400

__attribute__((section(".text.entry")))
void Prepare(void)
{
    const u32 save = WORD(0x030052cc);
    const u32 group = BYTE(save+4), map = BYTE(save+5);
    const u32 street = (group << 8 | map) == STREET;
    const u32 events = WORD(0x02001aa4);
    if (!events || !(street || (group == 35 && map >= LOBBY && map <= 58)))
        return;

    const u32 won = FLAG_GET(WON);
    const u32 occupied = !won && PERMITTED();
    const u32 early = !won && !occupied;
    const u32 upper = !street && map > LOBBY;
    const u32 lateRival = won && group == 35 && map == 53;
    if (upper)
    {
        VAR_SET(TEMP_RETURN, early ? 0x3d15 : 0);
        if (!early && !lateRival)
            return; // Keep every native item, battle and door condition.
    }
    FLAG_SET(TEMP_HIDE);
    for (u32 i = 0; i < BYTE(events); ++i)
    {
        const u32 source = WORD(events+4)+24*i;
        const u32 dest = save+0x1830+24*i;
        const u32 id = BYTE(source);
        if ((lateRival && id != 1) || BYTE(dest) != id || (street && id > 14))
            continue;
        const u32 guard = street && id <= 8;
        const u32 hide = upper || (guard ? !occupied : occupied);
        HALF(dest+20) = hide ? TEMP_HIDE : 0;
        if (!upper)
        {
            WORD(dest+16) = early && !guard
                ? WORD(DIALOGS + 4*(street ? id-9 : 6))
                : WORD(source+16);
            if (guard && id == 6 && occupied)
                HALF(dest+4) = 32;
        }
    }

    /* Continue restores active objects separately from the templates. Drop only
     * stale actors before sprites are rebuilt, never the player or follower. */
    for (u32 i=0; i<16; ++i)
    {
        const u32 obj = 0x02001590 + 36*i;
        const u32 id = BYTE(obj+8);
        if (!(BYTE(obj)&1) || BYTE(obj+9)!=map || BYTE(obj+10)!=group
            || (lateRival && id != 1) || !id || id>BYTE(events) || (street && id>14))
            continue;
        if (upper || ((street && id<=8) ? !occupied : occupied))
            BYTE(obj) &= ~1u;
    }
}

/* Return to a saved street or lobby also needs any newly visible locals. */
__attribute__((section(".text.redraw")))
void Redraw(void)
{
    SPAWN(0,0);
}
