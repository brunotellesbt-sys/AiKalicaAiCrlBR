/* Runtime for the Gen 1–4 third-rival candidate. Native addresses are pinned by the builder. */
typedef unsigned char u8;
typedef unsigned short u16;
typedef unsigned int u32;

#define BYTE(address) (*(volatile u8 *)(address))
#define HALF(address) (*(volatile u16 *)(address))
#define WORD(address) (*(volatile u32 *)(address))
#define THUMB(address, type) ((type)((address) | 1))
#define VAR_CIRCUIT_WINS 0x4083
#define CIRCUIT_SAVE_TAG 0x6D40
#define CIRCUIT_SAVE_WINS 0x000F
#define GRAPHICS_CIRCUIT_RIVAL 0x3EFD
#define CIRCUIT_FIRST_TRAINER 1300
#define CIRCUIT_TRAINER_COUNT 16
#define BATTLE_TYPE_TRAINER 8
#define B_OUTCOME_WON 1
#define FLAG_SYS_POKEMON_GET 0x0B56
#define RESULT HALF(0x02001506)

static const u16 sCircuitMaps[] = {0x2505, 0x0001, 0x252E, 0x4C11};
static const u8 sDefeat[] = {0xD3, 0xE3, 0xE9, 0x00, 0xEB, 0xE3, 0xE2, 0xAB, 0xFF}; // You won!

static u32 CircuitMapIndex(void)
{
    u32 save = WORD(0x030052CC);
    u32 map = (BYTE(save + 4) << 8) | BYTE(save + 5);
    for (u32 i = 0; i < 4; i++)
        if (sCircuitMaps[i] == map)
            return i;
    return 4;
}

static u32 CircuitWins(void)
{
    u32 value = THUMB(0x0811E4A0, u16 (*)(u16))(VAR_CIRCUIT_WINS);
    return (value & ~CIRCUIT_SAVE_WINS) == CIRCUIT_SAVE_TAG ? value & CIRCUIT_SAVE_WINS : 0;
}

static u32 RivalHero(void)
{
    return THUMB(0x0817914C, u32 (*)(u32))(1);
}

static u32 CountWins(u32 wins)
{
    u32 count = 0;
    for (u32 i = 0; i < 4; i++)
        count += (wins >> i) & 1;
    return count;
}

void CircuitInfo(void)
{
    u32 place = CircuitMapIndex();
    u32 wins = CircuitWins();
    const u8 *name = THUMB(0x081791BC, const u8 *(*)(u32))(RivalHero());
    THUMB(0x0821F93C, u8 *(*)(u8 *, const u8 *))((u8 *)0x0203B4A8, name);
    if (place >= 4 || !THUMB(0x0811EA68, u32 (*)(u16))(FLAG_SYS_POKEMON_GET))
        RESULT = 5;
    else
        RESULT = wins & (1 << place) ? 4 : CountWins(wins);
}

static void CircuitBattleEnd(void)
{
    u32 place = CircuitMapIndex();
    u32 trainer = HALF(0x0200081A);
    u32 wins = CircuitWins();
    WORD(0x030067DC) = 0;  // Release the alternate trainer bank before returning to the field.
    RESULT = 5;  // A loss or forfeit leaves this site available.
    if (BYTE(0x02000148) == B_OUTCOME_WON && place < 4
        && trainer >= CIRCUIT_FIRST_TRAINER && trainer < CIRCUIT_FIRST_TRAINER + CIRCUIT_TRAINER_COUNT)
    {
        wins |= 1 << place;
        THUMB(0x0811E534, u32 (*)(u16, u16))(VAR_CIRCUIT_WINS, CIRCUIT_SAVE_TAG | wins);
        RESULT = CountWins(wins);
    }
    if (RESULT == 5 && THUMB(0x080A8C88, u32 (*)(void))())
        THUMB(0x0818C2D8, void (*)(u32))(0x081A7CCD);
    else
    {
        THUMB(0x080B5CB8, void (*)(void))(); // Downgrade bad poison like a regular field battle.
        THUMB(0x0818C2D8, void (*)(u32))(0x081A7F51);
    }
}

/* The active rival battle uses its own entries in the unused easy bank. */
u32 CircuitTrainerBank(u16 trainer)
{
    return !(trainer >= CIRCUIT_FIRST_TRAINER
             && trainer < CIRCUIT_FIRST_TRAINER + CIRCUIT_TRAINER_COUNT
             && HALF(0x0200081A) == trainer
             && WORD(0x030067DC) == (u32)CircuitBattleEnd);
}

void CircuitBattleStart(void)
{
    u32 place = CircuitMapIndex();
    u32 wins = CircuitWins();
    u32 hero = RivalHero();
    if (place >= 4 || (wins & (1 << place)) || hero < 1 || hero > 4
        || !THUMB(0x0811EA68, u32 (*)(u16))(FLAG_SYS_POKEMON_GET)
        || THUMB(0x080A8C88, u32 (*)(void))())
    {
        RESULT = 0;
        return;
    }

    THUMB(0x080B7360, void (*)(void))(); // InitTrainerBattleParameter
    BYTE(0x02000819) = HALF(0x02001504); // local ID of the actor spoken to
    HALF(0x0200081A) = CIRCUIT_FIRST_TRAINER + 4 * (hero - 1) + CountWins(wins);
    WORD(0x02000820) = (u32)sDefeat;
    WORD(0x020000C8) = BATTLE_TYPE_TRAINER;
    WORD(0x030067DC) = (u32)CircuitBattleEnd; // gMain.savedCallback
    u16 transition = THUMB(0x080B6E3C, u32 (*)(void))();
    u8 task = THUMB(0x08220348, u8 (*)(u32, u8))(0x080B5BED, 1);
    HALF(0x03006D3C + 40 * task + 10) = transition;
    THUMB(0x081CA4D4, void (*)(u16))(0); // Play the standard trainer battle music.
    RESULT = 1;
    THUMB(0x0820BC8C, void (*)(void))(); // ScriptContext_Stop, resumed by the return callback.
}

extern u16 NativeRivalGraphics(u16 graphics);
u16 CircuitGraphics(u16 graphics)
{
    if (graphics == GRAPHICS_CIRCUIT_RIVAL)
        return THUMB(0x081791D0, u16 (*)(u32))(RivalHero());
    return NativeRivalGraphics(graphics);
}

/* Replay the four displaced Thumb instructions with a relocated literal. */
__asm__(
    ".align 2\n"
    ".thumb_func\n"
    ".global NativeRivalGraphics\n"
    "NativeRivalGraphics:\n"
    "ldr r3, =0x030052CC\n"
    "push {r4-r7, lr}\n"
    "ldr r2, [r3]\n"
    "lsl r5, r0, #16\n"
    "ldr r1, =0x08179475\n"
    "bx r1\n"
    ".ltorg\n"
);
