/* Native field integration for the three late Gen 1–4 rival battles. */
typedef unsigned char u8;
typedef unsigned short u16;
typedef unsigned int u32;

#define BYTE(address) (*(volatile u8 *)(address))
#define HALF(address) (*(volatile u16 *)(address))
#define WORD(address) (*(volatile u32 *)(address))
#define THUMB(address, type) ((type)((address) | 1))
#define VAR_REUNION_WINS 0x407F
#define REUNION_SAVE_TAG 0x6D60
#define REUNION_WINS 7
#define LOCAL_RIVAL_STOPS 5
#define FLAG_STARTER 0x0B56
#define FLAG_TEMP_HIDE_RIVAL 0x001E
#define REUNION_LOCAL_SPRITE 0x3EFC
#define REUNION_VISITOR_SPRITE 0x3EFB
#define REUNION_FIRST_TRAINER 1316
#define REUNION_TRAINER_COUNT 12
#define RESULT HALF(0x02001506)

struct Stop
{
    u16 map;
    u8 badges, rival;
};
#include "reunion_stops.inc"

static const u8 sDefeat[] = {0xD3, 0xE3, 0xE9, 0x00, 0xEB, 0xE3, 0xE2, 0xAB, 0xFF}; // You won!

static u32 CurrentStop(void)
{
    u32 save = WORD(0x030052CC);
    u16 map = (BYTE(save + 4) << 8) | BYTE(save + 5);
    for (u32 i = 0; i < 3; i++)
        if (sStops[i].map == map)
            return i;
    return 3;
}

static u32 Wins(void)
{
    u32 state = THUMB(0x0811E4A0, u16 (*)(u16))(VAR_REUNION_WINS);
    return (state & ~REUNION_WINS) == REUNION_SAVE_TAG ? state & REUNION_WINS : 0;
}

static u32 Rival(u32 slot)
{
    return THUMB(0x0817914C, u32 (*)(u32))(slot);
}

static u32 Available(u32 stop)
{
    return stop < 3
        && THUMB(0x0811EA68, u32 (*)(u16))(FLAG_STARTER)
        && THUMB(0x081749BC, u32 (*)(void))() >= sStops[stop].badges;
}

void ReunionVisibility(void)
{
    if (Available(CurrentStop()))
        THUMB(0x0811E848, void (*)(u16))(FLAG_TEMP_HIDE_RIVAL);
    else
        THUMB(0x0811E630, void (*)(u16))(FLAG_TEMP_HIDE_RIVAL);
}

void ReunionInfo(void)
{
    u32 stop = CurrentStop();
    if (!Available(stop))
    {
        RESULT = 0;
        return;
    }
    const u8 *name = THUMB(0x081791BC, const u8 *(*)(u32))(Rival(sStops[stop].rival));
    THUMB(0x0821F93C, u8 *(*)(u8 *, const u8 *))((u8 *)0x0203B4A8, name);
    RESULT = (Wins() & (1 << stop)) ? 2 : 1;
}

static void ReunionBattleEnd(void)
{
    u32 stop = CurrentStop();
    u16 trainer = HALF(0x0200081A);
    WORD(0x030067DC) = 0; // Back to the ordinary trainer bank before field scripts resume.
    RESULT = 3;
    if (BYTE(0x02000148) == 1 && stop < 3
        && trainer >= REUNION_FIRST_TRAINER
        && trainer < REUNION_FIRST_TRAINER + REUNION_TRAINER_COUNT)
    {
        THUMB(0x0811E534, u32 (*)(u16, u16))(VAR_REUNION_WINS, REUNION_SAVE_TAG | Wins() | (1 << stop));
        RESULT = 2;
    }
    if (RESULT == 3 && THUMB(0x080A8C88, u32 (*)(void))())
        THUMB(0x0818C2D8, void (*)(u32))(0x081A7CCD);
    else
    {
        THUMB(0x080B5CB8, void (*)(void))();
        THUMB(0x0818C2D8, void (*)(u32))(0x081A7F51);
    }
}

void ReunionBattleStart(void)
{
    u32 stop = CurrentStop();
    u32 wins = Wins();
    if (!Available(stop) || (wins & (1 << stop)) || THUMB(0x080A8C88, u32 (*)(void))())
    {
        RESULT = 0;
        return;
    }

    u32 slot = sStops[stop].rival;
    u32 hero = Rival(slot);
    u32 lineup = slot == 0 ? (wins & LOCAL_RIVAL_STOPS) != 0 : 2;
    THUMB(0x080B7360, void (*)(void))(); // InitTrainerBattleParameter
    BYTE(0x02000819) = HALF(0x02001504);
    HALF(0x0200081A) = REUNION_FIRST_TRAINER + 3 * (hero - 1) + lineup;
    WORD(0x02000820) = (u32)sDefeat;
    WORD(0x020000C8) = 8; // BATTLE_TYPE_TRAINER
    WORD(0x030067DC) = (u32)ReunionBattleEnd;
    u16 transition = THUMB(0x080B6E3C, u32 (*)(void))();
    u8 task = THUMB(0x08220348, u8 (*)(u32, u8))(0x080B5BED, 1);
    HALF(0x03006D3C + 40 * task + 10) = transition;
    THUMB(0x081CA4D4, void (*)(u16))(0);
    RESULT = 1;
    THUMB(0x0820BC8C, void (*)(void))(); // Resume the field script after battle.
}

u32 ReunionTrainerBank(u16 trainer)
{
    if (trainer >= REUNION_FIRST_TRAINER && trainer < REUNION_FIRST_TRAINER + REUNION_TRAINER_COUNT
        && HALF(0x0200081A) == trainer && WORD(0x030067DC) == (u32)ReunionBattleEnd)
        return 0;
    return THUMB(0x084E8254, u32 (*)(u16))(trainer); // Keep the #174 port bank available.
}

u16 ReunionGraphics(u16 token)
{
    if (token == REUNION_LOCAL_SPRITE || token == REUNION_VISITOR_SPRITE)
        return THUMB(0x081791D0, u16 (*)(u32))(Rival(token == REUNION_LOCAL_SPRITE ? 0 : 2));
    return THUMB(0x084E8438, u16 (*)(u16))(token); // Includes the #174 port rival.
}
