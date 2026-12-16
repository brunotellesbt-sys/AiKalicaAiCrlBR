"""Ever Grande sul → norte → sul por Victory Road, sem reposicionamento entre portas."""

import ctypes
import json
import struct
import sys
from hashlib import sha256
from pathlib import Path
from tempfile import TemporaryDirectory

from triagem import ROMS
from voltas import MANIFEST, MOVES, SEED, Run, act, capture, place_outside, prepare

# Cada trecho termina na coordenada indicada. A letra após o percurso em terra
# aciona a escada ou a porta. Surf e Waterfall são usados pelo menu do campo.
IDA = [
    ("porta", "N", 43, 15, 40),
    ("andar", "ONNNNNNNNNONNNNNOOOOOOOOOONNNNNNNLNNNLNNLLL", 43, 8, 14),
    ("porta", "L", 44, 8, 3),
    (
        "andar",
        "LSSSSSSSSSSLLLLLLNLLLLLLNNNLLLLLLLLLLLSSSLLLLSLSSSSSSSSOSSSSSOOOOOO",
        44,
        30,
        26,
    ),
    ("porta", "N", 45, 30, 25),
    ("andar", "LLLNNNNNNNN", 45, 33, 17),
    ("surf", "N", 45, 33, 16),
    ("nadar", "NOOOOOOONNN", 45, 26, 12),
    ("subir", "N", 45, 26, 8),
    ("nadar", "NNNNOOOOOOOOOOOOOOOOOOSSSSSS", 45, 8, 10),
    ("descer", "S", 45, 8, 14),
    ("nadar", "SLLLLLLLLLLL", 45, 19, 15),
    ("sair", "NN", 45, 19, 13),
    ("porta", "N", 44, 17, 16),
    ("andar", "SOOSSSSSSSSLLLLLLLNNNNO", 44, 21, 21),
    ("porta", "O", 43, 21, 32),
    (
        "andar",
        "NNNNLLLLLLLLLLLLSSSLLLNNNNNNOOOOONNNNNNNNNLNNNNNNNNNNNLLLLLLNLS",
        43,
        39,
        5,
    ),
    ("porta", "S", 8, 18, 28),
]
VOLTA = [
    ("porta", "N", 43, 39, 5),
    (
        "andar",
        "OOOOOOOSSSSSOSSSSSSSSLSSSSSLLSLLSSSSSSSOOONNNOOOOOOOOOOOOSSS",
        43,
        21,
        31,
    ),
    ("porta", "S", 44, 20, 21),
    ("andar", "LLSSSSOOOOOOONNNNNLNNNL", 44, 17, 17),
    ("porta", "N", 45, 19, 12),
    ("andar", "S", 45, 19, 13),
    ("surf", "S", 45, 19, 14),
    ("nadar", "SOOOOOOOOOOO", 45, 8, 15),
    ("subir", "N", 45, 8, 10),
    ("nadar", "NNNNNNLLLLLLLLLLLLLLLLLLSSSS", 45, 26, 8),
    ("descer", "S", 45, 26, 12),
    ("nadar", "SSSLLLLLLL", 45, 33, 15),
    ("sair", "SS", 45, 33, 17),
    ("andar", "SSSSSSOSSO", 45, 31, 25),
    ("porta", "O", 44, 30, 25),
    (
        "andar",
        "LSLLLLLLNNNNNNNNNNNNNOOONOONNNOOOOOOOOOOOSSSOOOOOOSOOOOOONNNNNNNNNO",
        44,
        8,
        4,
    ),
    ("porta", "N", 43, 9, 14),
    ("andar", "OOOOOOSSSSSSSSSSSLLLLLLLLLLSSSSLLSSSSSSSSSSS", 43, 15, 40),
    ("porta", "S", 8, 18, 42),
]


def waterfall(core):
    # A mesma cópia de 24 insígnias já traz Surf. Trocar somente o primeiro
    # movimento por Waterfall na RAM da cópia, preservando ordem e checksum.
    ptr = 0x020365CC
    data = bytes(core.read8(ptr + i) for i in range(100))
    pid, owner = struct.unpack_from("<II", data)

    def xor(buf, mask):
        return bytearray(
            struct.pack("<12I", *(i ^ mask for i in struct.unpack("<12I", buf)))
        )

    def checksum(body):
        return sum(struct.unpack("<24H", body)) & 65535

    for mask in (pid ^ owner, 0):
        body = xor(data[32:80], mask)
        if checksum(body) == struct.unpack_from("<H", data, 28)[0]:
            break
    else:
        raise ValueError("Checksum da equipe")
    off = 12 * int("112323000000231132231132"[pid % 24])
    assert struct.unpack_from("<4H", body, off) == (89, 58, 57, 249)
    struct.pack_into("<H", body, off, 127)
    body[off + 8] = 15
    core.write16(ptr + 28, checksum(body))
    for i, v in enumerate(xor(body, mask)):
        core.write8(ptr + 32 + i, v)


def setup(g):
    prepare(g)
    # Estado posterior ao encontro de 24.43 em (2,23) e (3,23).
    origin = g.c.read32(0x030052CC)
    g.c.write16(origin + 0x2198 + 2 * 0xC3, 1)
    g.c.write16(origin + 0x2198 + 2 * 0x21, 900)
    assert g.var(0x40C3) == 1 and g.var(0x4021) == 900
    waterfall(g.c)


def state(g):
    return [
        *g.location(),
        *g.position(),
        g.c.read8(0x0200159B) & 15,
        g.c.read8(0x02001560) & 9,
    ]


def keypress(g, key, extra=0):
    before = state(g)[:4]
    for _ in range(2):
        for _ in range(6):
            g.c.frames(4, key)
            if state(g)[:4] != before:
                break
        g.c.frames(28 + extra, 0)
        if not g.unlocked():
            g.c.frames(200, 0)
        if state(g)[:4] != before:
            break


def leg(g, path, label, dest):
    events = []
    for i, (action, keys, n, x, y) in enumerate(path):
        tag = f"{label}-{i:02}-{action}"
        steps = []
        for letter in keys:
            dx, dy, key = MOVES[letter]
            old = state(g)
            if action in ("surf", "subir"):
                if action == "subir":
                    g.press(key, hold=2, wait=40)
                act(g, key)
            else:
                keypress(
                    g,
                    key,
                    300 if action == "porta" else 240 if action == "descer" else 0,
                )
            if action in ("descer", "subir"):
                g.c.frames(200, 0)
            new = state(g)
            assert g.unlocked() and g.var(0x40C3) == 1 and g.var(0x4021) > 0, (tag, new)
            if action not in ("porta", "subir", "descer"):
                assert old[:2] == new[:2] and new[2:4] == [old[2] + dx, old[3] + dy], (
                    tag,
                    len(steps),
                    old,
                    letter,
                    new,
                )
            steps.append(new)
        assert new[:4] == [0 if n == 8 else 24, n, x, y], (tag, new)
        assert new[-1] == (
            8 if action in ("surf", "subir", "descer", "nadar") else 1
        ), (tag, new)
        events.append({"trecho": tag, "botoes": keys, "observado": steps})
        capture(g.c).save(dest / f"{tag}.png")
        print(tag, new, flush=True)
    return events


def travel(ed, lib, output):
    core = ctypes.CDLL(lib)
    core.image.restype = ctypes.c_void_p
    dest = Path(output) / ed / "travessia"
    dest.mkdir(parents=True, exist_ok=True)
    rom = (ROMS / f"Pokemon-Journey-Gen1-4-{ed}.gba").resolve()
    seed = SEED / f"{ed.lower()}-24-insignias.sav"
    sha = sha256(rom.read_bytes()).hexdigest()
    assert sha == json.loads(MANIFEST.read_bytes())[ed]["rom_sha256"]
    rec = {"edicao": ed, "rom": sha, "semente": sha256(seed.read_bytes()).hexdigest()}
    with TemporaryDirectory() as td:
        g = Run(core, rom, seed, Path(td), 0x081A7A31)
        try:
            setup(g)
            place_outside(g, (0, 8), 18, 42)
            g.c.frames(60, 0)
            rec["inicio"] = state(g)
            assert rec["inicio"][:4] == [0, 8, 18, 42]
            capture(core).save(dest / "inicio.png")
            rec["ida"] = leg(g, IDA, "ida", dest)
            rec["volta"] = leg(g, VOLTA, "volta", dest)
            assert state(g) == rec["inicio"]
            rec["bateria"] = g.save_continue(dest / "sul.sav")
            rec["continue"] = state(g)
            assert g.unlocked() and rec["continue"] == rec["inicio"]
            capture(core).save(dest / "continue.png")
            (dest / "percurso.json").write_text(
                json.dumps(rec, ensure_ascii=False) + "\n"
            )
        except Exception:
            capture(core).save(dest / "erro.png")
            raise
        finally:
            core.stop()


if __name__ == "__main__":
    if not __debug__:
        raise SystemExit("Use sem -O")
    travel(*sys.argv[1:])
