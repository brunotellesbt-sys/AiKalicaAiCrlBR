"""Corrigir a ligação física da 36 e os mapas de Cinnabar sobre o #406."""
from hashlib import sha256
import json
from pathlib import Path
from runpy import run_path
from struct import pack, pack_into, unpack_from
import subprocess
import sys
from tempfile import TemporaryDirectory

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
BASE = HERE.parent / "gen1-4-big-map-114/manifest.json"
common = run_path(str(HERE.parent / "gen1-4-sem-bases/montar.py"))
GPS, RESUME = 0x4F1FC0, 0x1545E20


def install(data, edition):
    return common["transform"](data, edition, False, HERE)


def parent(data, edition):
    return common["transform"](data, edition, True, HERE)


def compile_code(tmp):
    def arm(cmd, *args):
        subprocess.run(["arm-none-eabi-" + cmd, *args], cwd=tmp, check=True)

    arm("as", HERE / "gps.s", "-o", "gps.o")
    arm("gcc", "-Os", "-mthumb", "-mcpu=arm7tdmi", "-ffreestanding",
        "-fno-jump-tables", "-c", HERE / "retomar.c", "-o", "save.o")
    arm("ld", "-e", "resume", f"-Ttext={RESUME + 0x08000000:#x}", "save.o", "-o", "save.elf")
    for file in ("gps.o", "save.elf"):
        arm("objcopy", "-O", "binary", "-j", ".text", file, file + ".bin")
    return (tmp / "gps.o.bin").read_bytes(), (tmp / "save.elf.bin").read_bytes()


def prepare(data, ed, code):
    from campanha import Campaign
    if sha256(data).hexdigest() != json.loads(BASE.read_bytes())[ed]["rom_sha256"]:
        raise ValueError(f"Base do #406 divergente em {ed}")
    game = Campaign(data)
    buf = bytearray(data)
    run_path(str(HERE / "tapetes.py"))["install_floor"](buf, game)
    gps, resume = code
    if len(gps) > 52 or RESUME + len(resume) > 0x1546000 or any(data[RESUME:RESUME+len(resume)]):
        raise ValueError("Rever reserva da mansão ou do GPS")
    buf[GPS:GPS+52] = gps.ljust(52, b"\0")
    buf[RESUME:RESUME+len(resume)] = resume
    assert unpack_from("<I", data, 0x51EE28)[0] == 0x0846DC91
    pack_into("<I", buf, 0x51EE28, 0x08000001 + RESUME)

    # Retomar a tabela original da Sea211. A tabela de três posições
    # liberada recebe as duas ligações da Sea202 e a saída para a 114.
    assert data[0x151DB14:0x151DB2C] == data[0x4F1E3C:0x4F1E54]
    pack_into("<II", buf, 0x151DB2C, 2, 0x0951DB14)
    buf[0x4F1E3C:0x4F1E54] = data[0x151A6B4:0x151A6CC]
    pack_into("<IiBBxx", buf, 0x4F1E54, 1, -31, 96, 7)
    pack_into("<II", buf, 0x151A6CC, 3, 0x084F1E3C)
    pack_into("<IiBBxx", buf, 0x4F1E18, 2, 31, 92, 2)
    # A Sea236 não é mais diagonal da foz. Remover a projeção de J1834
    # fora da grade na câmera sul, preservando os demais casos do #401.
    assert unpack_from("<I", data, 0x4F1F88)[0] == 0x094AD430
    pack_into("<I", buf, 0x4F1F88, 0)
    return bytes(buf)


def build(base, out):
    sys.path[:0] = [str(ROOT / "tools" / n) for n in ("porymap", "hoenn")]
    from campanha import Campaign, pointer
    from mapa import edits
    import migrar
    terrain = run_path(str(HERE / "terreno.py"))
    edit = run_path(str(HERE.parent / "gen1-4-atlas-oeste/terreno.py"))["edit"]
    raw = migrar.pair(base)
    with TemporaryDirectory() as tmp:
        folder = Path(tmp)
        before, editor, after = (folder / n for n in ("antes", "oficina", "final"))
        binary = compile_code(folder)
        migrar.export(before, raw)
        migrar.check_archive(before, base / migrar.ARCHIVE.name)
        prepared = {ed: prepare(data, ed, binary) for ed, data in raw.items()}
        game, other = migrar.common(prepared)
        # O editor exporta o banco residencial até o último índice usado.
        # Declarar os nove blocos locais na oficina antes de pintar os vasos.
        for g in (game, other):
            assert g.limits[771][:2] == (640, 640)
        seed = {}
        for ed, data in prepared.items():
            copy = bytearray(data)
            start = pointer(data, game.layouts[771] + 12)
            pack_into("<H", copy, start + 2*(6*15+14), 0x3288)
            seed[ed] = bytes(copy)
        migrar.export(editor, seed)
        final = {ed: bytearray(data) for ed, data in prepared.items()}
        report = ["mapa\tx\ty\tantes\tdepois\n"]
        for key, rows in terrain["maps"](game):
            w, h = len(rows[0]), len(rows)
            lid = game.lids[key]
            words = [v for row in rows for v in row]
            blocks = edit(editor, game.names[key], w, h, words)
            if blocks != pack(f"<{w*h}H", *words):
                raise ValueError(f"Leitura divergente em {key}")
            old = game.layout(lid)[1]
            assert old == other.layout(lid)[1] and list(game.lids.values()).count(lid) == 1
            cut, primary, secondary = game.limits[lid]
            for p in edits(old, blocks, w, cut, (primary, 9 if lid in (770,771) else secondary)):
                report.append(f"{key[0]}.{key[1]}\t{p['x']}\t{p['y']}\t{p['antes']:04x}\t{p['depois']:04x}\n")
            for buf in final.values():
                offset = pointer(buf, game.layouts[lid] + 12)
                assert buf[offset:offset+len(blocks)] == old
                buf[offset:offset+len(blocks)] = blocks
        final = {ed: bytes(data) for ed, data in final.items()}
        migrar.export(after, final)
        migrar.save_pair(out, raw, final, migrar.differences(before, after), after)
        (out / "montagem/grade.tsv").write_text("".join(report))


if __name__ == "__main__":
    build(*map(Path, sys.argv[1:]))
