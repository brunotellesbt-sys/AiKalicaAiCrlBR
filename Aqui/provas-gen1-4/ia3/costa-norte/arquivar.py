"""Pack the separate controller runs without modifying their evidence."""
from pathlib import Path
import sys
from zipfile import ZipFile, ZIP_DEFLATED, ZipInfo


def pack(root, out):
    with ZipFile(out, 'x', ZIP_DEFLATED) as z:
        for folder in ('campo', 'ports', 'path', 'cross', 'replay', 'west', 'maps'):
            files = sorted(p for p in (root/folder).rglob('*') if p.is_file())
            if not files:
                raise ValueError(folder)
            for path in files:
                if path.is_symlink() or path.suffix not in ('.png', '.sav', '.json'):
                    raise ValueError(path)
                z.writestr(ZipInfo(path.relative_to(root).as_posix()), path.read_bytes(),
                           compress_type=ZIP_DEFLATED, compresslevel=9)
        z.writestr(ZipInfo('west.log'), (root/'west.log').read_bytes(), compress_type=ZIP_DEFLATED)


if __name__ == '__main__':
    pack(*map(Path, sys.argv[1:]))
