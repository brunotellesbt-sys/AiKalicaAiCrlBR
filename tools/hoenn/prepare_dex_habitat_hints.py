"""Add Gen 1–4 habitat directions to the AREA pages of the six reviewed species."""
import argparse
from pathlib import Path

from candidate_layer import Layer
from prepare_phione_egg import LAYER as PHIONE, PRIOR, edit


def prepare(source):
    layer = Layer(source, 'dex-habitat-hints', [*PRIOR, PHIONE])
    if previous := layer.existing():
        return previous
    task = 'static void Task_WorldDex(u8 id)'
    origin = '            const u8 *origin = sWorldDex->count ? sLocationsLabel : sUnknownLabel;'
    draw = '            PutWindowTilemap(sWorldDex->caption);CopyWindowToVram(sWorldDex->caption,COPYWIN_FULL);'
    edit(layer, 'src/journey_world_dex.c', [
        ('.tilemapTop=18,.width=28,.height=2', '.tilemapTop=17,.width=28,.height=3'),
        ('FONT_SMALL,0,8,0,0,sCaptionColors,0,origin', 'FONT_SMALL,0,10,0,0,sCaptionColors,0,origin'),
        (task, '''static const u8 *Gen4HabitatHint(u16 species)
{
    if (gJourneyBuildRules.maxNational != 493)
        return NULL;
    switch (species)
    {
    case SPECIES_CHIKORITA:
    case SPECIES_BAYLEEF:
    case SPECIES_MEGANIUM:
        return COMPOUND_STRING("Procure na sala 1 da Seafloor Cavern.");
    case SPECIES_MASQUERAIN:
        return COMPOUND_STRING("Em Celadon, evolua Surskit no Nv. 22.");
    case SPECIES_SWABLU:
    case SPECIES_ALTARIA:
        return COMPOUND_STRING("Na grama da Ilha Miragem, se surgir na Rota 130.");
    default:
        return NULL;
    }
}

''' + task),
        (origin, origin + '''
            const u8 *hint = Gen4HabitatHint(sWorldDex->species);
            if (hint != NULL)
                origin = hint;'''),
        (draw, '''            if (hint != NULL && sWorldDex->count)
                AddTextPrinterParameterized4(sWorldDex->caption, FONT_SMALL, 176, 0, 0, 0,
                                             sCaptionColors, 0, COMPOUND_STRING("A: ZOOM"));
''' + draw),
    ])
    return layer.finish(editions=['Gen1-4-Normal', 'Gen1-4-Hard'],
                        national_dex=[152, 153, 154, 284, 333, 334])


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--source', type=Path, required=True)
    prepare(parser.parse_args().source)
