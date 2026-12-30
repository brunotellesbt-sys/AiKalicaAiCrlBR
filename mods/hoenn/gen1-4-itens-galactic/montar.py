"""Recompensas da Team Galactic e grafia dos bilhetes na Gen 1–4 após o #369."""
from hashlib import sha256
import json
from pathlib import Path
from runpy import run_path
from struct import pack, unpack_from
import sys
from tempfile import TemporaryDirectory

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
BASE = HERE.parent / 'gen1-4-orla14/manifest.json'
transform = run_path(str(HERE.parent / 'gen1-4-sem-bases/montar.py'))['transform']
encode = run_path(str(HERE.parent / 'gen1-4-dialogos-ingles/montar.py'))['encode']

# Endereço de giveitem no capítulo compilado. A ordem de Palkia e Giratina
# nas duas listas de itens é diferente.
REWARDS = (
    (0x3EDF01, 792, 'Adamant Crystal', 401, 'Adamant Orb'),
    (0x3EDF31, 794, 'Lustrous Globe', 402, 'Lustrous Orb'),
    (0x3EDF56, 793, 'Griseous Core', 403, 'Griseous Orb'),
)
TICKETS = ((729, 'Mystic Ticket', 'MysticTicket'), (730, 'Aurora Ticket', 'AuroraTicket'))


def install(data, edition):
    return transform(data, edition, False, HERE)


def parent(data, edition):
    return transform(data, edition, True, HERE)


def pointer(data, offset):
    return unpack_from('<I', data, offset)[0] - 0x08000000


def name_address(data, item):
    return pointer(data, 0x8937B0 + item * 48)


def give(item):
    # copyvarifnotzero VAR_0x8000, item / quantidade 1 / callstd STD_OBTAIN_ITEM
    return b'\x1a' + pack('<HH', 0x8000, item) + b'\x1a\x01\x80\x01\x00\x09\x00'


def replace_text(data, start, old, new):
    end = data.index(0xFF, start)
    original = data[start:end]
    if original.count(encode(old)) != 1:
        raise ValueError(f'Texto inesperado em {start:#x}: {old}')
    result = original.replace(encode(old), encode(new))
    if len(result) > len(original):
        raise ValueError(f'Sem espaço em {start:#x}')
    # Preservar a posição dos textos seguintes e todos os ponteiros.
    data[start:end] = result.ljust(len(original), b'\xff')


def prepare(data, edition):
    expected = json.loads(BASE.read_bytes())[edition]['rom_sha256']
    if sha256(data).hexdigest() != expected:
        raise ValueError(f'Base de {edition} diferente do #369')
    result = bytearray(data)
    for addr, previous, old, item, name in REWARDS:
        if not data.startswith(give(previous), addr):
            raise ValueError(f'Entrega inesperada em {addr:#x}')
        for ident, label in ((previous, old), (item, name)):
            if not data.startswith(encode(label) + b'\xff', name_address(data, ident)):
                raise ValueError(f'Nome incorreto no item {ident}')
        replace_text(result, pointer(data, addr - 7), old.upper(), name.upper())
        result[addr + 3:addr + 5] = pack('<H', item)
    for item, old, new in TICKETS:
        replace_text(result, name_address(data, item), old, new)
    return bytes(result)


def build(source, output):
    sys.path.insert(0, str(ROOT / 'tools/porymap'))
    import migrar

    original = migrar.pair(source)
    final = {ed: prepare(data, ed) for ed, data in original.items()}
    with TemporaryDirectory() as tmp:
        old, new = Path(tmp) / 'old', Path(tmp) / 'new'
        migrar.export(old, original)
        migrar.export(new, final)
        changes = migrar.differences(old, new)
        if changes:
            raise ValueError(f'Mudanças de mapa inesperadas: {changes}')
        migrar.save_pair(output, original, final, changes, new)


if __name__ == '__main__':
    build(*map(Path, sys.argv[1:]))
