"""Pack both mGBA runs and the independent before/after layout audits."""
import argparse
from pathlib import Path
from zipfile import ZipFile, ZipInfo, ZIP_DEFLATED


def pack(data, before, after, target):
    if before.read_bytes() != after.read_bytes():
        raise ValueError('Connected layouts changed. Review before packing.')
    files = {'antes.json': before, 'depois.json': after}
    for edition in ('Normal', 'Hard'):
        report = data/edition/'percurso.json'
        if not report.is_file():
            raise FileNotFoundError(report)
        for item in report.parent.rglob('*'):
            if item.is_file():
                files[item.relative_to(data).as_posix()] = item
    with ZipFile(target, 'x') as archive:
        for name, path in sorted(files.items()):
            archive.writestr(ZipInfo(name), path.read_bytes(), compress_type=ZIP_DEFLATED)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    for arg in ('data', 'before', 'after', 'target'):
        parser.add_argument(arg, type=Path)
    pack(**vars(parser.parse_args()))
