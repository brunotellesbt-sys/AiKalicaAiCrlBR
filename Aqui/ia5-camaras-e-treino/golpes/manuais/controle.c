// Exercise the real selection code with small, deterministic level tables.
#include <assert.h>
#include <string.h>
#define HOST_TEST
#define CATEGORY(m) ((m) % 3)
#define COMPETITIVE(t) ((t) == RECORD(2000))
#define LEARNSET(s) levels(s)
#define LEGAL(s, m, l) legal(s, m, l)
static const struct Learn *levels(unsigned);
static int legal(unsigned, unsigned, unsigned);
#include "manuais.c"

static const struct Learn *levels(unsigned species)
{
    // Evolution, two physical, status, special, sentinel.
    static const struct Learn table[] = {{9,0},{3,1},{6,1},{5,2},{4,9},{0xffff,0}};
    assert(species == 311);
    return table;
}

static int legal(unsigned species, unsigned move, unsigned level)
{
    assert(species == 311);
    if (move == 17) return 0; // historical move
    if (move == 13 || move == 15 || move == 14) return level >= 12;
    return 1; // available now by another method
}

static void test(u32 trainer, u16 species, unsigned level, const u16 *before, const u16 *after)
{
    unsigned char mon[100] = {0};
    u16 entry[18] = {0};
    mon[84] = level;
    entry[10] = species;
    memcpy(entry+6, before, 8);
    adjust(mon, entry, trainer);
    assert(!memcmp(entry+6, after, 8));
    assert(entry[10] == species);
}

int main(void)
{
    const u32 excluded[] = {0, RECORD(1300), RECORD(1903), RECORD(2000),
                            RECORD(3492), RECORD(3653), RECORD(3806)};
    const u16 one[] = {13,8,17,0}, two[] = {13,6,15,8}, status[] = {14,0,0,0};
    const u16 mixed[] = {13,14,15,8}, empty[] = {0,0,0,0};
    for (unsigned i = 0; i < sizeof excluded / sizeof *excluded; i++)
        test(excluded[i], 311, 2, one, one);
    test(RECORD(1904), 235, 2, one, one);
    test(RECORD(1904), 311, 100, one, one);
    test(RECORD(1904), 311, 12, one, one);
    test(RECORD(1904), 311, 2, empty, empty);
    // No special move yet. Keep the latest physical attack even with status available.
    test(RECORD(1904), 311, 2, one, (u16[]){6,8,17,0});
    test(RECORD(3491), 311, 9, mixed, (u16[]){4,5,6,8});
    test(RECORD(3654), 311, 2, status, (u16[]){5,0,0,0});
    // The second physical attack is reserved. Do not duplicate or leave a gap.
    test(RECORD(3805), 311, 1, two, (u16[]){3,6,8,0});
    return 0;
}
