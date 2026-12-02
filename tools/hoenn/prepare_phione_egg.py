"""Apply the Gen 1–4 Phione rule on a private PWT-arena source tree."""
import argparse
import json
from pathlib import Path

from atlas_surf_object_ids import native_local_id
from candidate_layer import Layer
from prepare_pwt_arena_positions import LAYER as PARENT, PRIOR as PARENT_LAYERS

LAYER = 'phione-egg'
PRIOR = [*PARENT_LAYERS, PARENT]
ROOM = 'MAP_JOURNEYLEGENDROOM0489'


def edit(layer, filename, replacements):
    text = (layer.source / filename).read_text()
    for before, after in replacements:
        if text.count(before) != 1:
            raise ValueError(f'Expected one match in {filename}: {before!r}')
        text = text.replace(before, after)
    layer.stage(filename, text)


def prepare(source):
    layer = Layer(source, LAYER, PRIOR)
    if previous := layer.existing():
        return previous
    include = ('#include "global.h"', '#include "global.h"\n#include "journey_phione.h"')
    layer.stage('include/journey_phione.h', '''#ifndef GUARD_JOURNEY_PHIONE_H
#define GUARD_JOURNEY_PHIONE_H

#include "journey_version.h"
#include "constants/species.h"

static inline bool32 JourneyEggOnlySpecies(enum Species species)
{
    return species == SPECIES_PHIONE && gJourneyBuildRules.maxNational == 493;
}
#endif
''')

    # The engine already chooses the non-Ditto parent and turns Manaphy into Phione.
    # It normally also accepts Phione as the non-Ditto parent.
    edit(layer, 'src/daycare.c', [include, (
        '    // check unbreedable egg group',
        '''    if (JourneyEggOnlySpecies(species[0]) || JourneyEggOnlySpecies(species[1]))
        return PARENTS_INCOMPATIBLE;

    // check unbreedable egg group'''), (
        '    return (daycare->offspringPersonality != 0);',
        '''    // Old saves may have an uncollected egg waiting for a now-incompatible pair.
    if (daycare->offspringPersonality && gJourneyBuildRules.maxNational == 493
        && (GetBoxMonData(&daycare->mons[0].mon, MON_DATA_SPECIES) == SPECIES_PHIONE
         || GetBoxMonData(&daycare->mons[1].mon, MON_DATA_SPECIES) == SPECIES_PHIONE))
    {
        RemoveEggFromDayCare(daycare);
        FlagClear(FLAG_PENDING_DAYCARE_EGG);
    }
    return daycare->offspringPersonality != 0;''')])

    room = json.loads((layer.source / 'data/maps/JourneyLegendRoom0489/map.json').read_text())
    actors = [(i, obj) for i, obj in enumerate(room['object_events'])
              if obj.get('script') == 'JourneySanctuary_489']
    if room['id'] != ROOM or len(actors) != 1 or actors[0][1]['flag'] != 'FLAG_JOURNEY_SPECIAL_489':
        raise ValueError('Unexpected Phione chamber actor')
    i, actor = actors[0]
    actor_id = native_local_id(actor, i)
    spawn = '    if(!JourneyStoryObjectVisible(objectEventTemplate->script))'
    restored = '        if (gObjectEvents[i].active)\n            SpawnObjectEventOnReturnToField(i, x, y);'
    edit(layer, 'src/event_object_movement.c', [include, (
        spawn,
        '''    if (objectEventTemplate->flagId == FLAG_JOURNEY_SPECIAL_489 && JourneyEggOnlySpecies(SPECIES_PHIONE))
        return OBJECT_EVENTS_COUNT;
''' + spawn), (restored, f'''        // Continue can restore an active actor saved before the chamber changed.
        if (gObjectEvents[i].active && gObjectEvents[i].localId == {actor_id}
            && gObjectEvents[i].mapGroup == MAP_GROUP({ROOM})
            && gObjectEvents[i].mapNum == MAP_NUM({ROOM})
            && gObjectEvents[i].graphicsId == OBJ_EVENT_GFX_SPECIES(PHIONE)
            && JourneyEggOnlySpecies(SPECIES_PHIONE))
            gObjectEvents[i].active = FALSE;
''' + restored)])
    guard = '    if(!JourneySpeciesAllowed(gSpecialVar_0x8004))'
    edit(layer, 'src/journey_special.c', [include, (guard,
        '    if(JourneyEggOnlySpecies(gSpecialVar_0x8004) || !JourneySpeciesAllowed(gSpecialVar_0x8004))')])

    # Maps without a replacement pool can fall back to a native encounter slot.
    wild = '    if(selected==SPECIES_NONE || selected>=ARRAY_COUNT(sJourneyWildStages))return SPECIES_NONE;'
    edit(layer, 'src/journey_wild.c', [include, (wild,
        '    if (JourneyEggOnlySpecies(selected)) return SPECIES_NONE;\n' + wild)])

    # The same row feeds the location count and marker sprites in the world Pokédex.
    row = '{SPECIES_PHIONE,MAP_JOURNEYLEGENDROOM0489,125,68,1,0}'
    edit(layer, 'src/data/journey_world_dex_locations.h', [(row, row[:-2] + '9}')])
    caption = 'sWorldDex->count?sLocationsLabel:sUnknownLabel'
    window = '            StringCopy(gStringVar4,sHabitatLabel);'
    edit(layer, 'src/journey_world_dex.c', [include, (caption, 'origin'), (window,
        '''            const u8 *origin = sWorldDex->count ? sLocationsLabel : sUnknownLabel;
            if (JourneyEggOnlySpecies(sWorldDex->species))
                origin = COMPOUND_STRING("Ovo de Manaphy com Ditto");
''' + window)])
    native_area = '    if (species == SPECIES_PHIONE && GetRegionMapType'
    edit(layer, 'src/pokedex_area_screen.c', [include, (native_area,
        '    if (species == SPECIES_PHIONE && !JourneyEggOnlySpecies(species) && GetRegionMapType')])

    # The player can still leave or revisit the room. Its historical name is used
    # by both the current-location display and the map cursor.
    world_point = 'const u8 *JourneyCurrentMapName(void)'
    edit(layer, 'src/journey_world_map.c', [include, (world_point, f'''static const u8 *WorldPointName(u16 index)
{{
    if (sWorldPoints[index].map == {ROOM} && JourneyEggOnlySpecies(SPECIES_PHIONE))
        return COMPOUND_STRING("SEA CROWN CAVE");
    return sWorldPoints[index].name;
}}

''' + world_point), ('if (sWorldPoints[i].map == map) return sWorldPoints[i].name;',
                     'if (sWorldPoints[i].map == map) return WorldPointName(i);'),
                    ('distance<100?sWorldPoints[best].name:', 'distance<100?WorldPointName(best):')])
    return layer.finish(editions=['Gen1-4-Normal', 'Gen1-4-Hard'],
                        egg_parents=['SPECIES_MANAPHY', 'SPECIES_DITTO'])


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--source', required=True, type=Path)
    prepare(parser.parse_args().source)
