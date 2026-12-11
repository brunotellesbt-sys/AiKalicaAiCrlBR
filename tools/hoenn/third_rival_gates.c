/* Field integration for the Gen 1–4 circuit from PR #174. */
typedef unsigned char u8;
typedef unsigned short u16;
typedef unsigned int u32;
typedef signed short s16;

#define BYTE(address) (*(volatile u8 *)(address))
#define HALF(address) (*(volatile u16 *)(address))
#define WORD(address) (*(volatile u32 *)(address))
#define THUMB(address, type) ((type)((address) | 1))
#define RESULT HALF(0x02001506)
#define PORT_MASK 0x000F
#define PORT_TAG 0x6D40
#define PORT_WINS_OFFSET 0x9A

struct Gym
{
    u16 city, room, otherFloor, leader;
    u8 x, y, badge, kanto;
};
#include "gym_doors.inc"

struct GateScripts
{
    const u8 *message;
};
extern const struct GateScripts GateScriptTable;

static u16 Map(void)
{
    u32 save = WORD(0x030052CC);
    return (BYTE(save + 4) << 8) | BYTE(save + 5);
}

static u16 VarGet(u16 id)
{
    return THUMB(0x0811E4A0, u16 (*)(u16))(id);
}

static u32 Required(u32 badges)
{
    return (badges >= 6) + (badges >= 10) + (badges >= 14) + (badges >= 17);
}

static u32 Progress(void)
{
    u32 save = WORD(0x030052D0);
    u32 value = HALF(save + PORT_WINS_OFFSET);
    return (value & ~PORT_MASK) == PORT_TAG ? value & PORT_MASK : 0;
}

static u32 Gate(const struct Gym *gym)
{
    if (THUMB(0x08174914, u32 (*)(u32))(gym->badge)) // Already earned.
        return 0;

    u32 required = Required(THUMB(0x081749BC, u32 (*)(void))());
    u32 wins = Progress();
    u32 count = 0;
    for (u32 i = 0; i < 4; i++)
        count += (wins >> i) & 1;
    if (count >= required)
        return 0;

    /* Prefer a stop on this side of the network and give the next pending port. */
    static const u8 order[2][4] = {{1, 0, 3, 2}, {0, 3, 2, 1}};
    BYTE(0x0203B4A8) = 0xA1 + required - count; // STR_VAR_1, the number of wins still needed.
    BYTE(0x0203B4A9) = 0xFF;
    for (u32 i = 0; i < 4; i++)
    {
        u32 port = order[gym->kanto][i];
        if (!(wins & (1 << port)))
            return port + 1;
    }
    return 0;
}

extern u32 NativeGymDoor(s16 x, s16 y);

u32 CircuitGymDoor(s16 x, s16 y)
{
    if (NativeGymDoor(x, y)) // Give regional quests their original priority.
        return 1;

    u16 map = Map();
    /* Oak's basement uses a directional staircase. */
    for (u32 i = 0; i < 23; i++)
    {
        const struct Gym *gym = &sGyms[i];
        if (gym->city != map || x != gym->x + 7 || y != gym->y + 7)
            continue;
        /* Keep Norman and the capture tutorial reachable from older saves. */
        if (gym->badge == 4 && VarGet(0x4085) <= 1)
            return 0;
        u16 hint = Gate(gym);
        if (!hint)
            return 0;
        RESULT = hint;
        THUMB(0x0820BC08, void (*)(const u8 *))(GateScriptTable.message);
        return 1;
    }
    return 0;
}

u32 CircuitStairGate(u16 behavior, u8 direction, const s16 *position)
{
    u32 valid = THUMB(0x081457B4, u32 (*)(u16, u8))(behavior, direction);
    const struct Gym *oak = &sGyms[23];
    if (valid && position[0] == oak->x + 7 && position[1] == oak->y + 7 && Map() == oak->city)
    {
        u16 hint = Gate(oak);
        if (hint)
        {
            RESULT = hint;
            THUMB(0x0820BC08, void (*)(const u8 *))(GateScriptTable.message);
            return 2;
        }
    }
    return valid;
}

u32 CircuitGymTrainer(void *ctx)
{
    u16 map = Map();
    u32 pc = WORD((u32)ctx + 8);
    u16 trainer = BYTE(pc + 2) | (BYTE(pc + 3) << 8);
    for (u32 i = 0; i < 24; i++)
    {
        const struct Gym *gym = &sGyms[i];
        if ((map == gym->room || map == gym->otherFloor)
            && (trainer == gym->leader || (gym->badge == 17 && trainer == 1768)))
        {
            u16 hint = Gate(gym);
            if (hint)
            {
                RESULT = hint;
                WORD((u32)ctx + 8) = (u32)GateScriptTable.message;
                return 0;
            }
            break;
        }
    }
    return THUMB(0x0820A818, u32 (*)(void *))(ctx);
}

/* Replay the displaced prologue. The original regional gate resumes at +8. */
__asm__(
    ".align 2\n"
    ".thumb_func\n"
    ".global NativeGymDoor\n"
    "NativeGymDoor:\n"
    "push {r4-r7, lr}\n"
    "mov lr, r9\n"
    "mov r7, r8\n"
    "lsl r3, r1, #16\n"
    "ldr r2, =0x08172F21\n"
    "bx r2\n"
    ".ltorg\n"
    ".align 2\n"
    /* Read the caller's MapPosition from r4. A refusal consumes the field
       input through the same epilogue as an arrow warp or a door script. */
    ".thumb_func\n"
    ".global CircuitStairWarp\n"
    "CircuitStairWarp:\n"
    "push {r4, lr}\n"
    "mov r2, r4\n"
    "bl CircuitStairGate\n"
    "cmp r0, #2\n"
    "beq 1f\n"
    "pop {r4, pc}\n"
    "1:\n"
    "pop {r4}\n"
    "add sp, #4\n"
    "ldr r3, =0x08136F93\n"
    "bx r3\n"
    ".ltorg\n"
    ".align 2\n"
    ".global GateScriptTable\n"
    "GateScriptTable:\n"
    ".word 0\n"
);
