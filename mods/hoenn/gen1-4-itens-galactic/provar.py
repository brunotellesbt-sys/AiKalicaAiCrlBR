"""Ensaio dirigido a partir da etapa de recompensas, com mGBA e uma cópia de teste."""
import ctypes
import json
from pathlib import Path
from runpy import run_path
import sys
from tempfile import TemporaryDirectory

ROOT = Path(__file__).resolve().parents[3]
Trial = run_path(str(ROOT / 'Aqui/revisao-ia-c/provar.py'))['Trial']
from test_counter import CounterTest

STATE = 0x40FE
ITEMS = (401, 402, 403, 792, 794, 793)


def run(lib, ed, output):
    with TemporaryDirectory() as tmp:
        game = Trial(lib, ed, Path(tmp))
        bag = CounterTest(game)

        def counts():
            return [bag.quantity(n) for n in ITEMS]

        game.set_var(STATE, 4)
        game.badges_at(8, 8, 8)
        game.set_var(0x40FF, 0x3FFF)
        game.place(0x5315, 15, 10)
        assert game.actors()['1'] == [15, 10]
        before = counts()
        phases = [game.var(STATE)]
        photos = []
        game.press(1, 2, 110)
        assert not game.unlocked()
        for _ in range(45):
            if game.unlocked():
                break
            game.press(1, 2, 68)
            if phases[-1] != game.var(STATE):
                phases.append(game.var(STATE))
            if sum(counts()) > sum(before) + len(photos):
                item = ITEMS[len(photos)]
                assert counts()[len(photos)] == before[len(photos)] + 1
                photos.append(f'{ed}-{item}')
                game.note(photos[-1], photo=True)
        assert phases == [4, 5, 6, 7] and game.unlocked() and len(photos) == 3
        after = counts()
        assert after == [n + 1 for n in before[:3]] + before[3:]
        game.restart('continue')
        assert game.var(STATE) == 7 and counts() == after and '1' not in game.actors()
        for photo in photos:
            path = Path(photo + '.png')
            (output / path).write_bytes((Path(tmp) / path).read_bytes())
        return dict(rom=game.log['rom'], base=game.log['seed'], etapas=phases,
                    antes=before, depois=after, continuar=counts())


if __name__ == '__main__':
    lib = ctypes.CDLL(str(Path(sys.argv[1]).resolve()))
    lib.image.restype = ctypes.c_void_p
    lib.read32.restype = ctypes.c_uint32
    folder = Path(sys.argv[2])
    folder.mkdir(exist_ok=True, parents=True)
    log = {'itens': ITEMS}
    for edition in ('Normal', 'Hard'):
        try:
            log[edition] = run(lib, edition, folder)
            print(edition, log[edition]['depois'])
        finally:
            lib.stop()
    (folder / 'provas.json').write_text(json.dumps(log, indent=2) + '\n')
