"""Integrate qualifying ferry travel on the compiled Phione source."""
import argparse
from pathlib import Path

from candidate_layer import Layer
from prepare_phione_egg import LAYER as PARENT, PRIOR as PARENT_LAYERS
from prepare_sootopolis_rescue import replace

LAYER = 'phione-frontier'
PRIOR = [*PARENT_LAYERS, PARENT]
SCRIPT = 'data/scripts/journey_campaign_gates.inc'
PORT = '''LavenderNetwork_Destination15::
	goto_if_eq VAR_0x8008, 15, Journey_Ferry_AlreadyHere
'''
REGULAR = '''	checkitem ITEM_SS_TICKET
	goto_if_eq VAR_RESULT, FALSE, LavenderNetwork_FrontierLocked
	goto_if_unset FLAG_SYS_GAME_CLEAR, LavenderNetwork_FrontierLocked
	goto_if_unset FLAG_MET_SCOTT_ON_SS_TIDAL, LavenderNetwork_FrontierLocked
	msgbox Journey_Ferry_BoardText, MSGBOX_DEFAULT
'''
BOARD = '''	closemessage
	setvar VAR_0x8004, MAP_GROUP(MAP_BATTLE_FRONTIER_OUTSIDE_WEST)
'''


def prepare(source):
    layer = Layer(source, LAYER, PRIOR)
    if existing := layer.existing():
        return existing
    replace(layer, SCRIPT, PORT + REGULAR + BOARD, PORT + '''	callnative JourneyQualifierAvailable
	goto_if_eq VAR_RESULT, TRUE, LavenderNetwork_QualifierBoard
''' + REGULAR + '''	goto LavenderNetwork_FrontierBoard

LavenderNetwork_QualifierBoard::
	msgbox LavenderNetwork_QualifierBoardText, MSGBOX_DEFAULT
LavenderNetwork_FrontierBoard::
''' + BOARD)
    replace(layer, SCRIPT, 'LavenderNetwork_FrontierLocked::\n', r'''LavenderNetwork_QualifierBoardText::
	.string "The QUALIFIER is ready.\nAll aboard for the FRONTIER!$"

LavenderNetwork_FrontierLocked::
''')
    return layer.finish(editions=['Gen1-4-Normal', 'Gen1-4-Hard'])


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--source', type=Path, required=True)
    prepare(parser.parse_args().source)
