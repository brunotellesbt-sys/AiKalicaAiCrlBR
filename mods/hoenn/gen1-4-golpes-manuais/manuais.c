// Gen 1–4. Filter only ordinary teams before the #226 rival selector.
// r4 = Pokemon, r5 = stack copy of TrainerMon, [r7+36] = trainer record.
typedef unsigned short u16;
typedef unsigned int u32;
struct Learn { u16 move, level; };

#define RECORD(i) (0x084dbc78u + 52u * (i))

#ifndef HOST_TEST
#define FN(address, type) ((type)((address) | 1u))
#define LEGAL FN(0x081732cc, u32 (*)(u16, u16, u32))
#define LEARNSET FN(0x081c7fcc, const struct Learn *(*)(u16))
#define CATEGORY(m) ((*(const unsigned char *)(0x08a8caac + 68u * (m) + 10u) >> 5) & 3u)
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

// Prefer the same category. A damaging move of the other category is
// preferable to leaving a low-level opponent with only status moves.
// On a tie use the latest eligible entry in the compiled learnset.
static u16 replacement(u16 species, unsigned level, u16 original, const u16 *moves)
{
    unsigned wanted = CATEGORY(original);
    unsigned best = 0;
    u16 choice = 0;
    for (const struct Learn *p = LEARNSET(species);
         p->move != 0xffff && p->level <= level; ++p) {
        if (!p->level || !p->move || contains(moves, p->move))
            continue;
        unsigned kind = CATEGORY(p->move);
        unsigned score = (kind == wanted) ? 3 : (kind != 2 && wanted != 2) ? 2 : 1;
        if (score >= best) {
            best = score;
            choice = p->move;
        }
    }
    // Lucas's Wailmer only has Splash and Growl before Astonish at level 6.
    // Whirlpool is a legal TM. Use it only while no natural attack is available.
    if (best < 2 && species == 320 && original == 55 && !contains(moves, 250)
        && LEGAL(species, 250, level))
        return 250;
    return choice;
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
    u16 pending[4];
    unsigned gaps = 0;
    for (unsigned i = 0; i < 4; ++i) {
        u16 m = moves[i];
        if (m && !LEGAL(species, m, level) && LEGAL(species, m, 100)) {
            pending[i] = m;
            moves[i] = 0;
            gaps |= 1u << i;
        }
    }
    if (!gaps)
        return;

    for (unsigned i = 0; i < 4; ++i)
        if (gaps & (1u << i))
            moves[i] = replacement(species, level, pending[i], moves);

    // A low-level species can have fewer distinct attacks than the template.
    unsigned used = 0;
    for (unsigned i = 0; i < 4; ++i)
        if (moves[i])
            moves[used++] = moves[i];
    while (used < 4)
        moves[used++] = 0;
}
