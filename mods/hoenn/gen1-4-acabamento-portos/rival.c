/* O porto e a porta do ginásio consultam o mesmo marco. */
typedef unsigned char u8;
typedef unsigned short u16;
typedef unsigned int u32;
#define BYTE(p) (*(volatile u8 *)(p))
#define HALF(p) (*(volatile u16 *)(p))
#define WORD(p) (*(volatile u32 *)(p))
#define FlagGet ((u32 (*)(u16))0x0811EA69)
#define BadgeEarned ((u32 (*)(u32))0x08174915)
#define BadgeCount ((u32 (*)(void))0x081749BD)

static const u16 maps[] = {0x2505, 0x0001, 0x252e, 0x4c11};
static const u8 badges[] = {6, 10, 14, 17};

/* Mesmo em uma bateria cuja ordem era livre, nunca descartar uma vitória. */
static unsigned pending(void)
{
    unsigned wins = HALF(WORD(0x030052D0) + 0x9A);
    if ((wins & ~15u) != 0x6D40)
        wins = 0;
    for (unsigned i = 0; i < 4; ++i)
        if (!(wins & (1 << i)))
            return BadgeCount() >= badges[i] ? i+1 : 0;
    return 0;
}

unsigned gate(const u8 *gym)
{
    return BadgeEarned(gym[10]) ? 0 : pending();
}

unsigned here(void)
{
    unsigned stage = pending();
    unsigned save = WORD(0x030052CC);
    unsigned map = (BYTE(save + 4) << 8) | BYTE(save + 5);
    return stage && maps[stage-1] == map ? stage : 0;
}

/* r3 apontava para flagId, 20 bytes após o início do ObjectEventTemplate. */
unsigned hidden(const u8 *flag)
{
    if (flag[-19] == 0xfd && flag[-18] == 0x3e)
        return !here();
    return FlagGet(*(const u16 *)flag);
}

void check(void)
{
    HALF(0x02001506) = here();
}
