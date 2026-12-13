// Gen 1–4, patch for the trainer party builder in #221.
// Called after CreateMon and before the native IV, EV and ability paths.
typedef unsigned short u16;
typedef unsigned int u32;

#define TRAINER(index) (0x084DBC78u + 52u * (index))
#define STORY(id) TRAINER(1903u + (id))
#define NATIVE(address, type) ((type)((address) | 1u))

// These are absolute trainer pointers, not the last trainer ID in the save.
// Bank zero contains the port circuit. Its numbers also exist in the normal bank.
static unsigned budget(u32 trainer)
{
    if (trainer >= TRAINER(1300) && trainer < TRAINER(1316)) {
        for (unsigned i = 0; i < 16; i++)
            if (trainer == TRAINER(1300 + i))
                return i & 3;
    }
    switch (trainer) {
    // Oak's lab, Route 22 (early), Route 103.
    case STORY(1080): case STORY(1081): case STORY(1082):
    case STORY(1083): case STORY(1084): case STORY(1085):
    case STORY(520): case STORY(523): case STORY(526):
    case STORY(529): case STORY(532): case STORY(535):
        return 0;
    // Cerulean and Rustboro.
    case STORY(1086): case STORY(1087): case STORY(1088):
    case STORY(592): case STORY(593): case STORY(599):
    case STORY(600): case STORY(768): case STORY(769):
        return 1;
    // S.S. Anne and Route 110.
    case STORY(1180): case STORY(1181): case STORY(1182):
    case STORY(521): case STORY(524): case STORY(527):
    case STORY(530): case STORY(533): case STORY(536):
        return 2;
    // Pokémon Tower and Route 119.
    case STORY(1183): case STORY(1184): case STORY(1185):
    case STORY(522): case STORY(525): case STORY(528):
    case STORY(531): case STORY(534): case STORY(537):
        return 3;
    default:
        return 4;
    }
}

#ifndef HOST_TEST
// r4 = party member, r5 = mutable stack copy of TrainerMon.
// [r7+36] = trainer, preserved across the entire party loop.
// Resume at JourneySolrockTrainerMoves with the original argument in r0.
__asm__(".section .text.entry,\"ax\",%progbits\n"
        ".thumb\n.global entry\n.thumb_func\nentry:\n"
        "movs r0,r4\nmovs r1,r5\nldr r2,[r7,#36]\nbl assign\n"
        "movs r0,r4\nldr r3,=0x080873e1\nbx r3\n.ltorg\n.previous\n");

#define INITIAL NATIVE(0x081C6E40, void (*)(void *))
#define GET NATIVE(0x081C550C, u32 (*)(void *, u32))
#define ASSIGN NATIVE(0x08087114, void (*)(void *, void *))
#endif

static unsigned append(u16 *out, unsigned used, u16 move)
{
    if (!move)
        return used;
    for (unsigned i = 0; i < used; i++)
        if (out[i] == move)
            return used;
    out[used] = move;
    return used + 1;
}

void assign(void *mon, void *entry, u32 trainer)
{
    unsigned limit = budget(trainer);
    if (limit == 4) {
        ASSIGN(mon, entry);
        return;
    }
    // Native level-up routine uses the actual species and rolled level.
    // This includes the single evolution-move case when #223 is installed.
    INITIAL(mon);
    if (!limit)
        return;

    u16 *moves = (u16 *)entry + 6;
    unsigned used = 0;
    for (unsigned i = 0; i < 4 && used < limit; i++)
        used = append(moves, used, moves[i]);
    // Keep the most recently learned distinct moves in the remaining slots.
    for (unsigned i = 4; i && used < 4; i--)
        used = append(moves, used, GET(mon, 20 + i - 1));
    while (used < 4)
        moves[used++] = 0;
    ASSIGN(mon, entry); // Includes the native PP for each slot.
}
