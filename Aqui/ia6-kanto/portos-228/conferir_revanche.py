"""Confere os saves e os registros de derrota e revanche da Gen 1–4 no #228."""
import argparse
import gzip
import json
from pathlib import Path
import struct
import sys
from zipfile import ZipFile

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
CAMPAIGN = ROOT / 'Aqui/provas-ia2-gen1-4/campanha-v11'
sys.path.insert(0, str(HERE.parent / 'portos-226'))
from conferir_portos import (GYMS, MOVES, SITES, check_battle, check_state,
                             controls, digest, moves, party, sections)

ORDERS = {'A': (1, 2, 0, 3), 'B': (0, 3, 1, 2)}
# Insígnias atuais, índice da porta, save de campanha da IA 2.
STAGES = (
    (6, 20, 'inicio/insignia-6.sav'),
    (10, 23, 'inicio/insignia-10.sav'),
    (14, 5, 'tempo/shelly.sav'),
    (17, 7, 'magma/magma.sav'),
)


def prepare(original):
    """Reproduz o início mudando somente os HP e a soma do setor correspondente."""
    _, current, _ = sections(original)
    raw = bytearray(original)
    pos = raw.index(current[1])
    assert pos % 4096 == 0
    for i in range(6):
        struct.pack_into('<H', raw, pos + 0x238 + 100*i + 86, int(i == 1))
    total = sum(struct.unpack_from('<992I', raw, pos)) & 0xffffffff
    struct.pack_into('<H', raw, pos + 4086, (total + (total >> 16)) & 65535)
    return bytes(raw)


def scott(sectors):
    save = b''.join(sectors[i][:3968] for i in (1, 2, 3))
    return struct.unpack_from('<H', save, 8600 + 2*0xd2)[0]


def verify_case(z, rows, campaign, route, stage, rom, reference):
    case = f'{route}{stage+1}'
    badges, gate, filename = STAGES[stage]
    order = ORDERS[route]
    mask = 0 if stage == 0 else 0x6d40 | sum(1 << i for i in order[:stage])
    initial = prepare(campaign.read(f'{route}/{filename}'))
    seen = set()
    count = 0

    def picture(key):
        png = z.read(f'{case}/{key}.png')
        assert png.startswith(b'\x89PNG\r\n\x1a\n')
        assert struct.unpack_from('>II', png, 16) == (240, 160)

    def read(key, raw, ports):
        assert key not in seen
        seen.add(key)
        row = rows[key]
        assert row['input'] == digest(raw)
        controls(row)
        a, b = row['start'], row['end']
        check_state(raw, a)
        assert (a['hero'], a['origin'], a['ports']) == (1, 0, ports)
        assert len(a['badges']) == badges and gate not in a['badges']
        assert a['meet'] == a['porygon'] == 0
        assert all(a[k] == b[k] for k in ('badges', 'meet', 'porygon', 'hero', 'origin'))
        return row, a, b

    def door(key, raw, won=None):
        expected = mask if won is None else mask | 0x6d40 | (1 << won)
        row, a, b = read(key, raw, expected)
        check_state(raw, b)
        gym = GYMS[gate]
        x, y = gym['entrance']
        # No laboratório, um passo alcança o topo da escada e outro tenta descer.
        assert a['map'] == ([gym['city'], x-1, y] if gate == 23 else [gym['city'], x, y+1])
        assert row['blocked'] is (won is None)
        if won is None:
            assert b['map'] == ([gym['city'], x, y] if gate == 23 else a['map'])
            assert row['hint'] == 'a2ff'
        else:
            assert b['map'][0] == gym['room']
        picture(key)

    def battle(key, raw, site, win):
        nonlocal count
        row, a, b = read(key, raw, mask)
        assert a['map'] == [SITES[site]['map'], *SITES[site]['approach']]
        assert check_battle(row, 1304 + stage, (2, 2, 3, 4)[stage]) is win
        count += moves(rom, row['battle'], reference[1304 + stage], stage)
        if win:
            assert all(m['hp'] == m['max_hp'] for m in a['party'])
            assert b['map'] == a['map'] and b['ports'] == (mask | 0x6d40 | (1 << site))
        else:
            assert [m['hp'] for m in a['party']] == [0, 1, 0, 0, 0, 0]
            assert row['battle']['turns'][0][:2] == [46, 1]
            assert b['ports'] == mask and b['map'] == ['DewfordTown_PokemonCenter_1F', 7, 4]
            assert all(m['hp'] == m['max_hp'] for m in b['party'])
        saved = z.read(f'{case}/{key}.sav')
        gen, old, _ = sections(raw)
        current, new, previous = sections(saved)
        assert current == gen + 1 and previous == old
        if case == 'B3' and not win:
            assert row['scott'] > 0 and (scott(old), scott(new)) == (1, 2)
            picture('scott')
        else:
            assert scott(old) == scott(new)
        check_state(saved, b)
        restart = row['reload']
        assert restart['continued'] == b
        assert restart['input'] == row['output'] == digest(saved)
        controls(restart, 0)
        for suffix in ('convite', 'luta', 'continue'):
            picture(f'{key}-{suffix}')
        return saved

    door('antes', initial)
    retry = battle('derrota', initial, order[stage], False)
    door('depois', retry)
    won = battle('revanche', retry, order[stage], True)
    door('aberta', won, order[stage])
    # Ramificação independente com o mesmo save de derrota.
    if stage < 3:
        alternate = order[stage+1]
        won = battle('outro', retry, alternate, True)
        door('outra-porta', won, alternate)
    assert seen == set(rows)
    return count


def verify(ed, folder):
    public = json.loads((HERE / 'publicacao-228.json').read_bytes())['edicoes'][ed]
    manifest = ROOT / 'mods/hoenn/gen1-4-golpes-iniciais/rivais/manifest.json'
    expected = json.loads(manifest.read_bytes())[ed]['rom_sha256']
    rom = (folder / f'Pokemon-Journey-Gen1-4-{ed}.gba').read_bytes()
    assert digest(rom) == expected, 'Use --roms com a pasta do #228'
    assert expected == public['sha256_pages'] == public['sha256_manifesto'] == public['sha256_roms']
    assert public['bytes'] == len(rom)
    with ZipFile(MOVES / f'{ed}.zip') as base:
        cases = json.loads(gzip.decompress(base.read('base.json.gz')))['cases']
        # Referência com as formas pré-evoluídas observadas nesta faixa de níveis.
        reference = {t: party(bytes.fromhex(raw)) for level, t, raw in cases if level == 5}
    with ZipFile(CAMPAIGN / f'{ed}.zip') as campaign, ZipFile(HERE / f'{ed}.zip') as z:
        proof = json.loads(z.read('mgba.json'))
        assert proof['rom'] == expected
        jobs = {f'{o}{s+1}': (o, s) for o in ORDERS for s in range(4)}
        assert set(proof['cases']) == set(jobs)
        total = sum(verify_case(z, proof['cases'][case], campaign, o, s, rom, reference)
                    for case, (o, s) in jobs.items())
        assert total == 58
    print(ed, '· 8 derrotas, 8 revanches, 6 vitórias alternativas, 22 retomadas, 30 portas, 58 repertórios')


if __name__ == '__main__':
    if not __debug__:
        raise SystemExit('Execute sem -O para manter as verificações.')
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--roms', type=Path, default=ROOT / 'roms')
    folder = parser.parse_args().roms
    for edition in ('Normal', 'Hard'):
        verify(edition, folder)
