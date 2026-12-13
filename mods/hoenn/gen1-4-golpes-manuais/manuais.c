// Gen 1–4. Filter only ordinary teams before the #226 rival selector.
// r4 = Pokemon, r5 = stack copy of TrainerMon, [r7+36] = trainer record.
typedef unsigned short u16;
typedef unsigned int u32;

#define RECORD(i) (0x084dbc78u + 52u * (i))

#ifndef HOST_TEST
#define FN(address, type) ((type)((address) | 1u))
#define LEGAL FN(0x081732cc, u32 (*)(u16, u16, u32))
#define INITIAL FN(0x081c6e40, void (*)(void *))
#define GET FN(0x081c550c, u32 (*)(void *, u32))
#define COMPETITIVE FN(0x081730d8, u32 (*)(u32))

// The original entry handles all rivals and calls CustomTrainerPartyAssignMoves.
// The partner path in FillPartnerParty and the PWT have separate callers.
__asm__(".section .text.entry,\"ax\",%progbits\n"
        ".thumb\n.global entry\n.thumb_func\nentry:\n"
        "movs r0,r4\nmovs r1,r5\nldr r2,[r7,#36]\nbl adjust\n"
        "ldr r3,=0x084e7001\nbx r3\n.ltorg\n.previous\n");
#endif

static int ordinary(u32 trainer)
{
    if (trainer < RECORD(1904) || trainer >= RECORD(3806)
        || (trainer >= RECORD(3492) && trainer < RECORD(3654)))
        return 0;
    return !COMPETITIVE(trainer);
}

static int contains(const u16 *moves, u16 move)
{
    for (unsigned i = 0; i < 4; ++i)
        if (moves[i] == move)
            return 1;
    return 0;
}

void adjust(void *mon, u16 *entry, u32 trainer)
{
    u16 *moves = entry + 6;
    u16 species = entry[10];
    unsigned level = ((const unsigned char *)mon)[84];
    if (!moves[0] || species == 235 || level >= 100 || !ordinary(trainer))
        return;

    // Keep moves available by another method (TM, egg, form) and separately
    // reviewed historical sets that are absent even at the level cap.
    unsigned gaps = 0;
    for (unsigned i = 0; i < 4; ++i) {
        u16 m = moves[i];
        if (m && !LEGAL(species, m, level) && LEGAL(species, m, 100)) {
            moves[i] = 0;
            gaps |= 1u << i;
        }
    }
    if (!gaps)
        return;

    INITIAL(mon);
    unsigned cursor = 4;
    for (unsigned i = 0; i < 4; ++i) {
        if (!(gaps & (1u << i)))
            continue;
        while (cursor) {
            u16 choice = GET(mon, 20 + --cursor);
            if (choice && !contains(moves, choice)) {
                moves[i] = choice;
                break;
            }
        }
    }

    // A low-level species can have fewer distinct attacks than the template.
    unsigned used = 0;
    for (unsigned i = 0; i < 4; ++i)
        if (moves[i])
            moves[used++] = moves[i];
    while (used < 4)
        moves[used++] = 0;
}
