"""Instalação local reproduzível no Linux. Não requer acesso de administrador."""

import argparse
import gzip
import hashlib
import json
import os
import shutil
import subprocess
import tempfile
from pathlib import Path

from testar import check

HERE = Path(__file__).resolve().parent
VERSION = "6.3.1"
REV = "139eda92b3b06a5fd675a9825a07ac62e98c1566"
SHA = "1f233be9da9a4db8675d9e579d7d0ddf736f368fbab20f94ebb8f70d396b37eb"
BIN_SHA = "6596e4d30a3ce11d6a9231890bb79396322841f401b5c2d70963e2b1e612fb88"
LOCAL = Path.home() / ".local"
DEST = LOCAL / "opt" / f"journey-porymap-{VERSION}"


def run(*args, **kwargs):
    subprocess.run(args, check=True, **kwargs)


def download(url, dest, sha):
    run("curl", "-fsSL", "--retry", "3", "--proto", "=https", url, "-o", dest)
    if hashlib.sha256(dest.read_bytes()).hexdigest() != sha:
        raise ValueError(f"SHA-256 inválido para {url}")


def debian13():
    release = Path("/etc/debian_version")
    return (
        release.is_file()
        and release.read_text().startswith("13.")
        and os.uname().machine == "x86_64"
    )


def qt_debian(tmp, charts_only=False):
    # Imagem Debian 13 amd64 do Cloud. Usar as bibliotecas Qt de execução
    # já instaladas e extrair os cabeçalhos e utilitários só nesta compilação.
    if not debian13():
        raise RuntimeError(
            "Instale qmake6, qt6-base-dev, qt6-declarative-dev e qt6-charts-dev"
        )
    packages = json.loads((HERE / "debian13-amd64.json").read_text())
    prefix = tmp / "qt/usr"
    for url, sha in packages.items():
        if charts_only and "/libqt6charts6_" not in url:
            continue
        dest = tmp / Path(url).name
        download("https://deb.debian.org/debian/" + url, dest, sha)
        run("dpkg-deb", "-x", dest, tmp / "qt")
    if charts_only:
        return None, prefix
    lib = prefix / "lib/x86_64-linux-gnu"
    for link in lib.glob("*.so"):
        if link.is_symlink() and not link.exists():
            target = link.readlink().name
            base = Path("/usr/lib/x86_64-linux-gnu") / target
            if base.exists():
                (lib / target).symlink_to(base)
    bindir = prefix / "lib/qt6/bin"
    (bindir / "qt.conf").write_text(f"""[Paths]
Prefix={prefix}
ArchData=lib/x86_64-linux-gnu/qt6
Data=share/qt6
Headers=include/x86_64-linux-gnu/qt6
Libraries=lib/x86_64-linux-gnu
Binaries=lib/qt6/bin
LibraryExecutables=lib/qt6/libexec
HostData=lib/x86_64-linux-gnu/qt6
HostBinaries=lib/qt6/bin
HostLibraryExecutables=lib/qt6/libexec
HostLibraries=lib/x86_64-linux-gnu
""")
    return bindir / "qmake6", prefix


def build(tmp, stage):
    archive = HERE / f"porymap-{VERSION}-source.tar.gz"
    if hashlib.sha256(archive.read_bytes()).hexdigest() != SHA:
        raise ValueError("Verifique o pacote-fonte do Porymap")
    src = tmp / "src"
    src.mkdir()
    run(
        "tar",
        "-xzf",
        archive,
        "-C",
        src,
        "--strip-components=1",
        "--exclude=*/docs",
        "--exclude=*/docsrc",
    )
    obj = tmp / "obj"
    obj.mkdir()
    env = dict(os.environ, GIT_CEILING_DIRECTORIES=str(tmp))
    qmake = shutil.which("qmake6")
    flags = []
    if not qmake:
        qmake, prefix = qt_debian(tmp)
        lib = prefix / "lib/x86_64-linux-gnu"
        env["LIBRARY_PATH"] = str(lib)
        flags.append(f"INCLUDEPATH+={prefix}/include")
        copy_charts(prefix, stage)
    pch = obj / "qtbase.h"
    pch.write_text("#ifdef __cplusplus\n#include <QtWidgets>\n#endif\n")
    run(
        qmake,
        src / "porymap.pro",
        *flags,
        "CONFIG+=release precompile_header",
        f"PRECOMPILED_HEADER={pch}",
        "QMAKE_CXXFLAGS_RELEASE=-O1 -DNDEBUG",
        cwd=obj,
        env=env,
    )
    run("make", "-s", "-j2", cwd=obj, env=env)
    shutil.copy2(obj / "porymap", stage / "bin/porymap")


def copy_charts(prefix, stage):
    shutil.copyfile(
        prefix / "lib/x86_64-linux-gnu/libQt6Charts.so.6",
        stage / "lib/libQt6Charts.so.6",
    )
    shutil.copyfile(
        prefix / "share/doc/libqt6charts6/copyright", stage / "QtCharts-copyright"
    )


def unpack(tmp, stage):
    raw = (HERE / f"porymap-{VERSION}-linux-amd64.gz").read_bytes()
    if hashlib.sha256(raw).hexdigest() != BIN_SHA:
        raise ValueError("Pacote Linux alterado")
    executable = stage / "bin/porymap"
    executable.write_bytes(gzip.decompress(raw))
    executable.chmod(0o755)
    if not Path("/usr/lib/x86_64-linux-gnu/libQt6Charts.so.6").exists():
        _, prefix = qt_debian(tmp, charts_only=True)
        copy_charts(prefix, stage)


def install(compile_source=False):
    link = LOCAL / "bin/porymap"
    link.parent.mkdir(exist_ok=True, parents=True)
    if (link.is_symlink() or link.exists()) and link.resolve() != DEST / "porymap":
        raise RuntimeError(f"Outro programa já ocupa {link}")
    DEST.parent.mkdir(exist_ok=True, parents=True)
    with tempfile.TemporaryDirectory(dir=DEST.parent) as name:
        stage = Path(name)
        if DEST.exists() and not compile_source:
            shutil.copytree(DEST, stage, dirs_exist_ok=True)
        else:
            (stage / "bin").mkdir()
            (stage / "lib").mkdir()
            with tempfile.TemporaryDirectory(prefix="pory-build-") as temp:
                if debian13() and not compile_source:
                    unpack(Path(temp), stage)
                else:
                    build(Path(temp), stage)
            shutil.copy2(HERE / "LICENSE.md", stage / "LICENSE.md")
            (stage / "VERSION").write_text(f"Porymap {VERSION} ({REV})\n")
        for file in ("porymap", "perfil.cfg"):
            shutil.copy2(HERE / file, stage / file)
        (stage / "porymap").chmod(0o755)
        check(stage / "porymap")
        if DEST.exists():
            for file in stage.rglob("*"):
                if file.is_file():
                    file.replace(DEST / file.relative_to(stage))
        else:
            stage.rename(DEST)
    if not link.is_symlink():
        link.symlink_to(DEST / "porymap")
    desktop = LOCAL / "share/applications/journey-porymap.desktop"
    desktop.parent.mkdir(exist_ok=True, parents=True)
    desktop.write_text(f"""[Desktop Entry]
Type=Application
Name=Porymap {VERSION}
Exec="{link}"
Icon=applications-development
Terminal=false
Categories=Development;Graphics;
""")
    print(link)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--compilar",
        action="store_true",
        help="Recompilar a partir das fontes incluídas",
    )
    install(parser.parse_args().compilar)
