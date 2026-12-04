"""Keep the Gen 1–4 protagonist in the trainer profile across story events and Continue."""
import argparse
from pathlib import Path

from candidate_layer import Layer
from prepare_phione_egg import edit
from prepare_phione_frontier import LAYER as FRONTIER, PRIOR

LAYER = 'persistent-avatar'

PROFILE = '''// The profile uses two bytes reserved in the original save layout.
static u16 ProfileAvatar(void)
{
    u8 choice = gSaveBlock2Ptr->journeyAvatar;
    if (gJourneyBuildRules.maxNational == 493 && choice >= JOURNEY_HERO_RED && choice <= JOURNEY_HERO_MAY
        && gSaveBlock2Ptr->journeyAvatarCheck == (u8)(choice ^ 0xA5))
        return choice;
    return 0;
}

static void StoreProfileAvatar(u16 choice)
{
    gSaveBlock2Ptr->journeyAvatar = choice;
    gSaveBlock2Ptr->journeyAvatarCheck = choice ^ 0xA5;
}

u16 JourneyChosenAvatar(void)
{
    u16 choice = ProfileAvatar();
    return choice ? choice : VarGet(VAR_EVER_GRANDE_CITY_STATE);
}

void JourneyRestoreAvatarOnContinue(void)
{
    if (gJourneyBuildRules.maxNational != 493)
        return;

    u16 choice = JourneyChosenAvatar();
    if (choice >= JOURNEY_HERO_RED && choice <= JOURNEY_HERO_MAY)
    {
        StoreProfileAvatar(choice);
        VarSet(VAR_EVER_GRANDE_CITY_STATE, choice);
        gSaveBlock2Ptr->playerGender = (choice - 1) & 1;
    }
}

'''


def prepare(source):
    layer = Layer(source, LAYER, [*PRIOR, FRONTIER, 'dex-habitat-hints'])
    if previous := layer.existing():
        return previous
    edit(layer, 'include/global.h', [('u8 filler_90[0x8];', '''u8 journeyAvatar;
             u8 journeyAvatarCheck;
             u8 filler_90[0x6];''')])
    edit(layer, 'include/journey_birth.h', [('bool32 JourneyAvatarIsKanto(void);',
        'u16 JourneyChosenAvatar(void);\nvoid JourneyRestoreAvatarOnContinue(void);\nbool32 JourneyAvatarIsKanto(void);')])
    edit(layer, 'src/journey_birth.c', [
        ('#include "journey_birth.h"', '#include "journey_birth.h"\n#include "journey_story_rivals.h"\n#include "journey_version.h"'),
        ('bool32 JourneyAvatarIsKanto(void)', PROFILE + 'bool32 JourneyAvatarIsKanto(void)'),
        ('u16 choice=VarGet(VAR_EVER_GRANDE_CITY_STATE);', 'u16 choice = JourneyChosenAvatar();'),
        ('    if(choice>3)choice=0;\n    VarSet(VAR_EVER_GRANDE_CITY_STATE,choice+1);', '''    if (choice > 3)
        choice = 0;
    if (gJourneyBuildRules.maxNational == 493)
    {
        u16 recorded = ProfileAvatar();
        if (recorded)
            choice = recorded - 1;
        else
            StoreProfileAvatar(choice + 1);
    }
    VarSet(VAR_EVER_GRANDE_CITY_STATE, choice + 1);''')])
    edit(layer, 'src/journey_story_rivals.c', [
        ('u32 choice = VarGet(VAR_EVER_GRANDE_CITY_STATE);', 'u32 choice = JourneyChosenAvatar();'),
        ('    // Preserve the avatar fallback of older saves; do not add save fields.\n', '')])
    edit(layer, 'src/overworld.c', [
        ('#include "journey_family.h"', '#include "journey_family.h"\n#include "journey_birth.h"'),
        ('void CB2_ContinueSavedGame(void)\n{\n    u8 trainerHillMapId;\n',
         'void CB2_ContinueSavedGame(void)\n{\n    u8 trainerHillMapId;\n\n    JourneyRestoreAvatarOnContinue();\n')])
    return layer.finish(editions=['Gen1-4-Normal', 'Gen1-4-Hard'])


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--source', required=True, type=Path)
    prepare(parser.parse_args().source)
