"""Gen 1–4, após #362. Altera só a rotina de visibilidade dos reencontros."""
import json
import sys
from hashlib import sha256
from pathlib import Path
from runpy import run_path
from subprocess import run
from tempfile import TemporaryDirectory

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]

START, END = 0x4ED10C, 0x4ED18C
BASE = HERE.parent/'gen1-4-lendas/manifest.json'
transform = run_path(str(HERE.parent/'gen1-4-sem-bases/montar.py'))['transform']


def install(data, edition):
    return transform(data, edition, False, HERE)


def parent(data, edition):
    return transform(data, edition, True, HERE)


def compile_code():
    with TemporaryDirectory() as tmp:
        obj, raw = Path(tmp)/'local.o', Path(tmp)/'local.bin'
        run(['arm-none-eabi-as', '-o', obj, HERE/'local.s'], check=True)
        run(['arm-none-eabi-objcopy', '-O', 'binary', '-j', '.text', obj, raw], check=True)
        code = raw.read_bytes()
        if len(code) > END - START:
            raise ValueError('O código alcançaria ReunionInfo')
        return code.ljust(END - START, b'\0')


def build(source, output):
    # Só a exportação do Porymap usa Pillow. A regressão #234 desfaz BPS com -BS.
    sys.path.insert(0, str(ROOT/'tools/porymap'))
    import migrar

    originals = migrar.pair(source)
    base = json.loads(BASE.read_bytes())
    code = compile_code()
    final = {}
    for ed, data in originals.items():
        if sha256(data).hexdigest() != base[ed]['rom_sha256']:
            raise ValueError(f'Base de {ed} diferente do #362')
        final[ed] = data[:START] + code + data[END:]
    with TemporaryDirectory() as tmp:
        old, new = Path(tmp)/'old', Path(tmp)/'new'
        migrar.export(old, originals)
        migrar.export(new, final)
        changes = migrar.differences(old, new)
        if changes:
            raise ValueError(f'Diferenças inesperadas no projeto: {changes}')
        migrar.save_pair(output, originals, final, changes, new)


if __name__ == '__main__':
    build(*map(Path, sys.argv[1:]))
