"""Montagem do circuito e da Rota 97 sobre a edição do PR #306."""

from pathlib import Path
from runpy import run_path
from struct import pack, unpack_from
from tempfile import TemporaryDirectory
from hashlib import sha256
import json, sys, subprocess

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
sys.path[:0] = [str(HERE), str(ROOT / "tools/hoenn")]
import casas, canal
from build_gen1_4_good_rod import address, pointer, map_header

common = run_path(str(HERE.parent / "gen1-4-sem-bases/montar.py"))
routes = run_path(str(HERE.parent / "gen1-4-rotas-surf/montar.py"))
call = common["call"]


def install(data, edition):
    return common["transform"](data, edition, False, HERE)


def parent(data, edition):
    return common["transform"](data, edition, True, HERE)


def gps():
    with TemporaryDirectory() as tmp:
        obj = Path(tmp) / "gps.o"
        out = obj.with_suffix(".bin")
        subprocess.run(["arm-none-eabi-as", HERE / "gps.s", "-o", obj], check=True)
        subprocess.run(
            ["arm-none-eabi-objcopy", "-O", "binary", "-j", ".text", obj, out],
            check=True,
        )
        return out.read_bytes()


def prepare(raw, ed, code):
    import atlas_journey as atlas

    src = casas.install(raw, ed == "Hard", code)
    out = bytearray(src)
    at = 0x51E0C0

    def write(p, old, new):
        if len(old) != len(new) or out[p : p + len(old)] != old:
            raise ValueError(f"Área ocupada ou origem inesperada em {p:#x}")
        out[p : p + len(old)] = new

    def put(p, b):
        write(p, bytes(len(b)), b)

    def add(b):
        nonlocal at
        p = at
        put(p, b)
        at += (len(b) + 3) & ~3
        assert at <= 0x51EB00
        return p

    def links(rows, old=b""):
        entries = old + b"".join(pack("<IiBBxx", *row) for row in rows)
        return add(pack("<I", len(entries) // 12) + address(add(entries)))

    # Nenhuma ligação preexistente é removida, inclusive a subida para a Rota 17.
    for mid, row in ((0x6009, (1, -48, 96, 12)), (0x2524, (2, 32, 96, 12))):
        p = map_header(src, mid) + 12
        prev = pointer(src, p)
        n = unpack_from("<I", src, prev)[0]
        off = pointer(src, prev + 4)
        assert n == 2
        write(p, address(prev), address(links([row], src[off : off + 12 * n])))
    grid = 0x51B000
    put(grid, pack("<H", canal.SEA) * (canal.W * canal.H))
    base = map_header(src, 0x6009)
    lay = pointer(src, base)
    new = add(
        pack("<II", canal.W, canal.H)
        + src[lay + 8 : lay + 12]
        + address(grid)
        + src[lay + 16 : lay + 28]
    )
    # A seção 94, o script de mar e o par de bancos são os mesmos da 26.
    obj = add(bytes(20))
    head = add(
        address(new)
        + address(obj)
        + src[base + 8 : base + 12]
        + address(links([(2, 48, 96, 9), (1, -32, 37, 36)]))
        + src[base + 16 : base + 18]
        + pack("<H", 1837)
        + src[base + 20 : base + 28]
    )
    table = 0x51E080
    put(table, src[0x38F4AC:0x38F4DC] + address(head))
    write(0x1516C90 + 96 * 4, address(0x38F4AC), address(table))
    assert pointer(src, 0x9B5EC) == 0x9E8B00 and address(0x9EA7B0) not in src
    write(0x9EA7B0, bytes.fromhex("0f623f00"), address(new))
    owner = pointer(src, 0x89F928)
    write(
        0x89F928,
        address(owner) + pack("<I", 12),
        address(add(src[owner : owner + 24] + pack("<H", 94))) + pack("<I", 13),
    )
    # Abrir espaço para o ponto 1224 deslocando o leitor de versão relocável.
    end = 0x4E5E1C
    put(0x51EB00, src[end : end + 72])
    write(0x188D34, call(end, 0x188D34), call(0x51EB00, 0x188D34))
    name = add(routes["encoded"]("ROUTE 97"))
    write(
        end,
        src[end : end + 72],
        pack("<HHBBxxI", 0x600C, 94, 65, 45, 0x8000000 + name) + bytes(60),
    )
    for p in (0x17AA24, 0x17AEEC, 0x17AF60):
        write(p, pack("<I", 1223), pack("<I", 1224))
    put(0x51EB80, gps())
    write(0x17AF96, call(0x46E000, 0x17AF96), call(0x51EB80, 0x17AF96))
    write(routes["INDEX"] + 6 * 128 + 12, b"\0", bytes([97]))
    for scale in (1, 2):
        pixels = atlas.read(src, scale)
        for y in range(40, 50):
            x = 65 if y < 48 else 64
            for i in range(scale):
                for j in range(scale):
                    pixels[(y * scale + j) * 224 * scale + x * scale + i] = 2
        atlas.encode(out, pixels, scale)
    return bytes(out)


def build(base, out):
    sys.path.insert(0, str(ROOT / "tools/porymap"))
    import migrar
    from aplicar_edicoes import patch
    from editar_canal import edit

    orig = migrar.pair(base)
    ref = json.loads((HERE.parent / "gen1-4-surf-122-sevii/manifest.json").read_bytes())
    for ed, d in orig.items():
        if sha256(d).hexdigest() != ref[ed]["rom_sha256"]:
            raise ValueError("Usar o par do PR #306")
    runtime = casas.compile_code()
    initial = {ed: prepare(d, ed, runtime) for ed, d in orig.items()}
    with TemporaryDirectory() as tmp:
        root = Path(tmp)
        folder = root / "projeto"
        migrar.export(folder, initial)
        changes = edit(root, folder)
        final = {ed: patch(d, folder, changes) for ed, d in initial.items()}
        rebuilt = root / "final"
        migrar.export(rebuilt, final)
        if migrar.differences(rebuilt, folder):
            raise ValueError("A edição do Porymap difere da ROM")
        migrar.export(root / "base", orig)
        before, after = migrar.files(root / "base"), migrar.files(rebuilt)
        assert before.keys() <= after.keys()
        paths = {
            k
            for k in after
            if k not in before or before[k].read_bytes() != after[k].read_bytes()
        }
        migrar.save_pair(out, orig, final, paths, rebuilt)
        from atlas_journey import chart

        artwork = chart(final["Normal"])
        assert artwork == chart(final["Hard"])
        (out / "montagem/atlas.png").write_bytes(artwork)
        path = out / "montagem/manifest.json"
        info = json.loads(path.read_bytes())
        for ed in final:
            info[ed]["atlas_sha256"] = sha256(artwork).hexdigest()
        path.write_text(json.dumps(info, indent=2) + "\n")


if __name__ == "__main__":
    build(*map(Path, sys.argv[1:]))
