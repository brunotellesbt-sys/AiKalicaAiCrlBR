// Exercise the exact selector from the patch against two simulated game calls.
#include <assert.h>
#include <stdio.h>
#include <string.h>
#define HOST_TEST
#define INITIAL(mon) memcpy(mon, learned, sizeof learned)
#define GET(mon, field) ((unsigned short *)(mon))[(field)-20]
#define ASSIGN(mon, entry) memcpy(mon, (unsigned short *)(entry)+6, sizeof learned)
static const unsigned short learned[] = {33, 45, 22, 74};
#include "progressao.c"

int main(void)
{
    static const u16 expected[5][4] = {
        {33,45,22,74}, {437,74,22,45}, {437,22,74,45},
        {437,22,188,74}, {437,22,188,80}
    };
    static const u32 ids[] = {STORY(1084), STORY(1087), STORY(1181), STORY(1184), STORY(1187)};
    for (unsigned stage = 0; stage < 5; stage++) {
        u16 entry[18] = {0};
        u16 moves[4];
        memcpy(entry+6, expected[4], sizeof moves);
        assign(moves, entry, ids[stage]);
        assert(memcmp(moves, expected[stage], sizeof moves) == 0);
        for (unsigned j = 0; j < 18; j++)
            if (j < 6 || j > 9)
                assert(entry[j] == 0);
    }
    for (unsigned i = 0; i < 3806; i++) {
        assert(budget(TRAINER(i)+1) == 4);
        if (i >= 1300 && i < 1316)
            assert(budget(TRAINER(i)) == (i - 1300) % 4);
        else if (i < 1903)
            assert(budget(TRAINER(i)) == 4);
        if (budget(TRAINER(i)) < 4)
            printf("%u %u\n", i, budget(TRAINER(i)));
    }
    return 0;
}
