"""Confere os saves e os registros do mGBA, sem executar o emulador."""
import gzip
import hashlib
import json
import struct
from pathlib import Path
from zipfile import ZipFile

HERE = Path(__file__).resolve().parent
MODS = HERE.parents[2] / 'mods' / 'hoenn'
BADGES = [base + n for base in (0xb5d, 0x1ab0, 0x1040) for n in range(8)]
# Protagonista, origem, último porto, líderes extras, treinadores dos reencontros.
ORDERS = {
    'Kanto': (1, 1, 3, [4, 0, 3, 1, 7], [1319, 1324, 1320]),
    'Hoenn': (4, 0, 1, [3, 1, 4, 0, 7], [1322, 1321, 1323]),
}
EDITIONS = ('Normal', 'Hard')
LEADS = {'blastoise': 9, 'dragonite': 149, 'lapras': 131, 'swampert': 260,
         'venomoth': 49, 'marshtomp': 259, 'solo': 259, 'fainted': 259}


def manifest(name):
    return json.loads((MODS / ('gen1-4-' + name) / 'validation.json').read_text())


def digest(data):
    return hashlib.sha256(data).hexdigest()


def u16(data, offset):
    return struct.unpack_from('<H', data, offset)[0]


def sections(data):
    """Cada SAVE conserva a geração anterior da bateria em outro conjunto de setores."""
    assert len(data) == 131072
    slots = {}
    for offset in range(0, len(data), 4096):
        index, check, marker, counter = struct.unpack_from('<HHII', data, offset + 4084)
        if marker == 0x08012025 and index < 14:
            slots.setdefault(counter, {})[index] = data[offset:offset+4096]
    generation = max(k for k, slot in slots.items() if len(slot) == 14)
    current = slots[generation]
    for index in (0, 1, 2, 3):
        chunk = current[index]
        total = sum(struct.unpack_from('<992I', chunk)) & 0xffffffff
        assert ((total + (total >> 16)) & 0xffff) == u16(chunk, 4086)
    return generation, current, slots.get(generation - 1)


def check_member(save, pos, mon):
    # Ordem das subestruturas de espécie e de golpes segundo a personalidade.
    personality, owner = struct.unpack_from('<II', save, pos)
    words = struct.unpack_from('<12I', save, pos+32)
    plain = struct.pack('<12I', *(w ^ personality ^ owner for w in words))
    checksum = u16(save, pos+28)
    if sum(struct.unpack('<24H', plain)) & 65535 != checksum:
        plain = save[pos+32:pos+80]
        assert sum(struct.unpack('<24H', plain)) & 65535 == checksum
    order = personality % 24
    growth = 12 * int('000000112323112323112323'[order])
    attacks = 12 * int('112323000000231132231132'[order])
    assert mon['species'] == u16(plain, growth) & 2047
    assert mon['moves'] == [u16(plain, attacks + 2*j) & 2047 for j in range(4)]
    assert (mon['level'], mon['hp'], mon['max_hp']) == struct.unpack_from('<BxHH', save, pos+84)


def check_state(data, state):
    _, current, _ = sections(data)
    opts = current[0]
    save = b''.join(current[n][:3968] for n in (1, 2, 3))
    assert state['fast'] == opts[30] & 7 == 2 and state['ff']
    assert state['hero'] == u16(save, 8600 + 2*0x5f)
    assert state['origin'] == u16(save, 8600 + 2*0xfd)
    assert state['badges'] == [i for i, flag in enumerate(BADGES)
                               if save[7728 + flag//8] & (1 << (flag % 8))]
    assert state['ports'] == u16(opts, 0x9a)
    assert state['meet'] == u16(save, 8600 + 2*0x7f)
    assert state['porygon'] == u16(save, 8600 + 2*0x83)
    assert len(state['party']) == save[0x234]
    for i, mon in enumerate(state['party']):
        check_member(save, 0x238 + 100*i, mon)


def controls(row, frame=1900):
    assert row['controls']
    for start, length, key in row['controls']:
        assert start == frame and length > 0 and key in (0, 1, 8, 16, 32, 64, 128, 256)
        frame += length


def check_battle(row, trainer, size):
    battle = row['battle']
    assert battle['trainer'] == trainer and battle['outcome'] in (1, 2)
    roster = battle['opponent']
    assert len(roster) == size and battle['turns']
    assert all(mon['species'] and mon['hp'] > 0 for mon in roster)
    team = row['start']['party']
    mean = sum(mon['level'] for mon in team) // len(team)
    levels = [mon['level'] for mon in roster]
    if 1760 <= trainer <= 1767:
        assert min(levels) >= mean-1 and max(levels) == mean+5
    else:
        assert min(levels) >= mean-5 and max(levels) <= mean+2
    if 1300 <= trainer <= 1327 and mean >= 50:
        port = trainer < 1316
        hero, stage = divmod(trainer-1300 if port else trainer-1316, 4 if port else 3)
        teams = manifest('third-rival' if port else 'rival-reunions')['teams']
        assert [m['species'] for m in roster] == teams[('Red','Leaf','Brendan','May')[hero]][stage]
    return battle['outcome'] == 1


def check_run(archive, rows, edition, region):
    hero, origin, port, gyms, rivals = ORDERS[region]
    gates = manifest('third-rival-gates')['gyms']
    sites = manifest('rival-reunions')['sites']
    pier = manifest('third-rival')['sites'][port]
    prefix = f'{edition}/{region}/'
    raw = archive.read(prefix + '17.sav')
    used = set()
    wins = losses = 0

    def step(key):
        nonlocal raw
        row = rows[key]
        assert key not in used
        used.add(key)
        assert row['input'] == digest(raw)
        controls(row)
        a, b = row['start'], row['end']
        check_state(raw, a)
        assert (a['hero'], a['origin']) == (hero, origin)
        if 'output' in row:
            saved = archive.read(prefix + key + '.sav')
            assert row['output'] == digest(saved)
            generation, current, _ = sections(raw)
            next_gen, _, previous = sections(saved)
            assert next_gen == generation + 1 and previous == current
            raw = saved
        check_state(raw, b)
        assert a['porygon'] == b['porygon'] == 0
        if 'battle' in row:
            assert row['reload']['input'] == row['output']
            assert row['reload']['continued'] == b
            controls(row['reload'], 0)
        return row

    def challenge(key, trainer, size, place, badge=None, meet=None, last_port=False):
        nonlocal wins, losses
        for attempt in range(1, len(rows)+1):
            row = step(f'{key}-{attempt}')
            a, b = row['start'], row['end']
            assert a['map'][0] == place
            won = check_battle(row, trainer, size)
            assert b['badges'] == sorted(a['badges'] + ([badge] if won and badge is not None else []))
            assert b['ports'] == (0x6d4f if last_port and won else a['ports'])
            assert b['meet'] == (meet if won and meet is not None else a['meet'])
            if won:
                wins += 1
                return b
            losses += 1
        raise AssertionError(key)

    refusal = step('blocked')
    assert refusal['blocked'] and refusal['start']['map'] == refusal['end']['map']
    assert refusal['start']['map'][0] == gates[16+gyms[0]]['city']
    assert len(refusal['start']['badges']) == 17 and refusal['start']['meet'] == 0
    assert refusal['start']['ports'] == 0x6d4f ^ (1 << port)
    assert refusal['hint'] == 'a2ff'
    challenge('17-port', 1315 if region == 'Kanto' else 1303, 4, pier['map'], last_port=True)
    for number, gym in enumerate(gyms, 18):
        gate = gates[16+gym]
        door = step(f'{number}-door')
        assert not door['blocked'] and door['start']['map'][0] == gate['city']
        assert door['end']['map'][0] == gate['room']
        assert len(door['start']['badges']) == number-1
        step(f'{number}-gym-center')
        challenge(f'{number}-gym', gate['leader'], 6, gate['room'], badge=16+gym)
        if 19 <= number <= 21:
            idx = number-19
            step(f'{number}-rival-center')
            challenge(f'{number}-rival', rivals[idx], [5, 5, 6][idx],
                      sites[idx]['map'], meet=[0x6d61, 0x6d63, 0x6d67][idx])
        if number == 21:
            early = step('21-ship')
            assert early['end']['map'] == ['AbandonedShip_HiddenFloorRooms',36,3]
            assert early['travelers'] == 13965 and 'battle' not in early
    step('22-ship-center')
    guard = step('22-ship')
    assert guard['travelers'] == 13965 and guard['rescue'] == 0 and 'battle' not in guard
    final = guard['end']
    assert final['map'] == ['AbandonedShip_HiddenFloorRooms',36,3] and len(final['badges']) == 22
    assert (final['meet'], final['ports']) == (0x6d67, 0x6d4f) and wins == 9
    assert used == set(rows)
    print(edition, region, 'vitórias', wins, 'derrotas', losses, 'com Continue')


def check_series(archive, series):
    assert set(series) == set(LEADS)
    parties = {}
    for name, lead in LEADS.items():
        raw = archive.read('Dewford/' + name + '.sav')
        data = sections(raw)[1][1]
        parties[name] = data[0x238:0x238+100*data[0x234]]
        assert data[0x234] == series[name]['slots']
        result = []
        for edition in EDITIONS:
            rows = series[name]['battles'][edition]
            assert set(rows) == {'0', '31', '67'}
            wins = 0
            for delay, row in rows.items():
                assert row['input'] == digest(raw)
                controls(row)
                if int(delay):
                    assert row['controls'][3] == [2187, int(delay), 0]
                assert row['controls'][3 + bool(int(delay))] == [2187+int(delay), 2, 32]
                check_state(raw, row['start'])
                a, b = row['start'], row['end']
                assert a['map'] == ['Route107',1,4] and a['party'][0]['species'] == lead
                assert a['badges'] == b['badges'] and a['meet'] == 0
                assert a['ports'] == b['ports'] and a['porygon'] == b['porygon']
                won = check_battle(row, 1324, 5)
                assert b['meet'] == (0x6d62 if won else 0)
                if name in ('solo', 'marshtomp', 'fainted'):
                    assert won == (name != 'solo')
                    assert (a['party'][0]['level'], a['party'][0]['hp']) == (35, 60)
                    assert all(turn[0] == 259 for turn in row['battle']['turns'])
                wins += won
            result.append(wins)
        print(name, 'Normal e Hard', result)
    # A única alteração nos seis registros do grupo é zerar os PS de cada reserva.
    party = bytearray(parties['marshtomp'])
    assert len(party) == 600 and parties['solo'] == party[:100]
    for pos in range(100, 600, 100):
        assert u16(party, pos+86) > 0
        struct.pack_into('<H', party, pos+86, 0)
    assert party == parties['fainted']


def check_ports(archive, proof):
    sites = manifest('third-rival')['sites']
    low = archive.read('Dewford/fainted.sav')
    trained = sections(archive.read('Dewford/swampert.sav'))[1][1]
    originals = sections(low)[1]
    assert set(proof) == set(EDITIONS)
    for edition in EDITIONS:
        runs = proof[edition]
        assert len(runs) == 24
        for i, site in enumerate(sites):
            mask = 0x6d4f ^ (1 << i)
            wins = []
            for kind in ('baixas', 'evoluidas'):
                raw = archive.read(f'Portos/{i}-{kind}.sav')
                before = bytearray(low)
                # Reconstrua a bateria alterando apenas o último porto, as reservas e checksums.
                for sector in (0, 1):
                    offset = low.index(originals[sector])
                    assert not offset % 4096
                    if sector == 0:
                        struct.pack_into('<H', before, offset+0x9a, mask)
                    elif kind == 'evoluidas':
                        for j in range(1, 6):
                            start = 0x238+100*j
                            dest = offset+start
                            assert trained[start:start+8] == before[dest:dest+8]
                            before[dest:dest+100] = trained[start:start+100]
                            struct.pack_into('<H', before, dest+86, 0)
                    total = sum(struct.unpack_from('<992I', before, offset)) & 0xffffffff
                    struct.pack_into('<H', before, offset+4086, (total + (total >> 16)) & 65535)
                assert raw == before
                score = 0
                for delay in (0, 31, 67):
                    row = runs[f'{i}-{kind}-{delay}']
                    assert digest(raw) == row['input']
                    controls(row)
                    if delay:
                        assert row['controls'][3] == [2187, delay, 0]
                    assert row['controls'][3 + bool(delay)] == [2187+delay, 2, (64, 16, 128, 128)[i]]
                    a, b = row['start'], row['end']
                    check_state(raw, a)
                    assert a['map'] == [site['map'], *site['approach']]
                    assert len(a['badges']) == 20 and a['badges'] == b['badges']
                    assert a['meet'] == b['meet'] == a['porygon'] == b['porygon'] == 0
                    assert [m['hp'] for m in a['party']] == [60, 0, 0, 0, 0, 0]
                    assert all(t[0] == 259 for t in row['battle']['turns'])
                    won = check_battle(row, 1307, 4)
                    assert a['ports'] == mask and b['ports'] == (0x6d4f if won else mask)
                    score += won
                wins.append(score)
            print(edition, site['map'], 'vitórias com reservas baixas e evoluídas', wins)


if __name__ == '__main__':
    if not __debug__:
        raise SystemExit('Execute sem -O para manter as verificações ativas.')
    proof = json.loads(gzip.decompress((HERE / 'mgba.json.gz').read_bytes()))
    with ZipFile(HERE / 'partidas.zip') as saves:
        for ed in EDITIONS:
            assert proof['roms'][ed] == manifest('rival-team-fix')[ed]['campanha']['output_sha256']
            for profile in ORDERS:
                check_run(saves, proof['runs'][ed][profile], ed, profile)
        check_series(saves, proof['series'])
        check_ports(saves, json.loads(gzip.decompress((HERE / 'portos.json.gz').read_bytes())))
