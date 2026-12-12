"""Reproduce the v11 gift failure, then recover at the original counters in mGBA."""

import argparse
import csv
import ctypes
import json
from pathlib import Path
import struct
import tempfile
from zipfile import ZipFile, ZIP_DEFLATED

from bilhetes import (
    EON,
    FIELD,
    PACK,
    PENDING,
    PERMIT,
    ROOT,
    SHOWN,
    Run,
    Services,
    apply,
    bag,
    collect,
    digest,
    distribution,
    family,
    fill,
    finish,
    gift_state,
    island,
    place,
    restore,
    sail,
    transfer,
    walk,
)

LOST = dict(pendente=0, autorizado=True, quantidade=0)
ISSUED = dict(pendente=0, autorizado=True, quantidade=1)
OLD = (2, 2)
GUARDS = {"sem_autorizacao": PERMIT, "apresentado": SHOWN, "nocaute": 0x1C8, "captura": 0x1C9}


def counters(rom):
    """Find the 17 actor references and their real staircase pairs from map headers."""
    raw = rom.read_bytes()

    def pointer(offset):
        return struct.unpack_from("<I", raw, offset)[0] - 0x08000000

    def events(mid):
        g, n = mid
        return pointer(pointer(pointer(0x1516C90 + 4 * g) + 4 * n) + 4)

    def door(mid, i):
        start = pointer(events(mid) + 8)
        x, y, _, warp, n, g = struct.unpack_from("<hhBBBB", raw, start + 8 * i)
        return x, y, warp, (g, n)

    table = ROOT / "Aqui/provas-gen1-4/ia3/fechamento/registro.tsv"
    with table.open() as stream:
        names = {
            (int(r["grupo"]), int(r["numero"])): r["mapa"] for r in csv.DictReader(stream, delimiter="\t")
        }
    result = []
    for mid, name in names.items():
        e = events(mid)
        for index in range(raw[e]):
            actor = pointer(e + 4) + 24 * index
            if pointer(actor + 16) != 0x39186D:
                continue
            assert raw[actor] == 4 and struct.unpack_from("<hh", raw, actor + 4) == (1, 2)
            x, y, i, lower = door(mid, 0)
            a, b, link, back = door(lower, i)
            assert (x, y, a) == (1, 6, 1) and link == 0 and back == mid
            result.append((name, lower, b, mid))
    assert len(result) == 17 and len(set(v[3] for v in result)) == 17
    return result


def up(run, upper=(2, 3)):
    transfer(run, 32, upper)
    run.c.frames(250, 0)
    finish(run)
    assert run.position() in ((2, 4), (2, 6)), (upper, run.position())
    walk(run, "UUL" if run.position() == (2, 6) else "L")
    assert run.position() == (1, 4)


def down(run, lower=OLD):
    walk(run, "RDD")
    transfer(run, 32, lower)
    run.c.frames(200, 0)
    finish(run)


def lose(c, source, seed, folder, color):
    run = Run(c, source, seed, folder, field_callback=FIELD)
    try:
        report = family(run, color, False)
        failed = distribution(run, False, True)
        assert failed["nova_tentativa"] == LOST and not run.flag(SHOWN)
        # Save both in front of the clerk and after going downstairs.
        down(run)
        outside = Services(run).save_and_continue(folder / "antes-1f.sav")
        assert gift_state(run) == LOST
        return dict(mae=report, falha=failed, save_1f=outside)
    finally:
        c.stop()


def replacement(c, rom, inside, folder, color):
    run = Run(c, rom, inside, folder, field_callback=FIELD)
    svc = Services(run)
    try:
        assert gift_state(run) == LOST and not run.flag(SHOWN)
        original = fill(run, EON)
        assert collect(run) and gift_state(run) == LOST
        restore(run, original)
        full = svc.save_and_continue(folder / "sem-espaco.sav")
        assert gift_state(run) == LOST and not collect(run) and gift_state(run) == ISSUED
        assert not collect(run) and gift_state(run) == ISSUED
        saved = svc.save_and_continue(folder / "recuperado.sav")
        assert gift_state(run) == ISSUED and not run.flag(SHOWN) and run.var(0x40D5) == color
        down(run)
        up(run)
        assert 4 not in run.visible() and gift_state(run) == ISSUED
        sail(run)
        assert run.flag(SHOWN) and bag(run)["Eon"] == 1
        ticket = svc.save_and_continue(folder / "ilha.sav")
        assert run.flag(SHOWN) and gift_state(run) == ISSUED
        dex = 380 if color else 381
        island(run, dex)
        return dict(
            save_sem_espaco=full,
            save_recuperado=saved,
            save_ilha=ticket,
            quantidade=1,
            atendente_apos_voltar=False,
            primeiro_embarque=True,
            especie=run.c.read16(0x02000460),
        )
    finally:
        c.stop()


def visit(c, rom, seed, folder, info):
    name, lower, y, upper = info
    run = Run(c, rom, seed, folder, field_callback=FIELD)
    try:
        if run.location() != lower:
            place(run, lower, (2, y))
        assert run.position() == (2, y) and gift_state(run) == LOST
        up(run, upper)
        assert 4 in run.visible() and gift_state(run) == LOST
        assert not collect(run) and gift_state(run) == ISSUED
        down(run, lower)
        assert run.location() == lower and gift_state(run) == ISSUED
        return dict(mapa=name, escada_1f=[2, y], retorno=run.position(), quantidade=1)
    finally:
        c.stop()


def guard(c, rom, seed, folder, kind):
    run = Run(c, rom, seed, folder, field_callback=FIELD)
    svc = Services(run)
    try:
        if kind in GUARDS:
            svc.native(0x0811E848 if kind == "sem_autorizacao" else 0x0811E630, GUARDS[kind])
        elif kind == "pc":
            assert svc.native(0x08168124, EON, 1)
        elif kind == "bolsa":
            assert svc.native(0x0816869C, EON, 1)
        else:
            raise ValueError(kind)

        def snapshot():
            return dict(
                bolsa=bag(run),
                pc=bool(svc.native(0x081680E4, EON, 1)),
                pendencia=run.var(PENDING),
                flags={hex(f): run.flag(f) for f in GUARDS.values()},
            )

        initial = snapshot()
        assert initial["pc"] == (kind == "pc") and initial["bolsa"]["Eon"] == int(kind == "bolsa")
        assert run.flag(PERMIT) == (kind != "sem_autorizacao")
        if kind in GUARDS and kind != "sem_autorizacao":
            assert run.flag(GUARDS[kind])
        # The object was saved on this floor. Exercise the dialogue guard before re-entering.
        assert 4 in run.visible() and not collect(run) and snapshot() == initial
        down(run)
        up(run)
        assert 4 not in run.visible() and snapshot() == initial
        return dict(caso=kind, estado_preservado=initial, atendente_apos_voltar=False)
    finally:
        c.stop()


def validate(c, ed, source, rom, folder, case):
    seed = ROOT / f"Aqui/provas-ia2-gen1-4/24-insignias/{ed.lower()}-24-insignias.sav"
    color = int(ed == "Hard")
    report = dict(v11=digest(source), candidata=digest(rom), campanha=digest(seed))
    report["perda"] = lose(c, source, seed, folder, color)
    inside = (folder / "pendente.sav").rename(folder / "perda.sav")
    assert digest(inside) == report["perda"]["falha"]["save_apos_falha"]
    if case in ("all", "viagem"):
        report["recuperacao"] = replacement(c, rom, inside, folder, color)
    if case in ("all", "controles"):
        report["controles"] = [guard(c, rom, inside, folder, k) for k in (*GUARDS, "pc", "bolsa")]
        run = Run(c, rom, seed, folder, field_callback=FIELD)
        try:
            report["distribuicao_regular"] = distribution(run, True, True)
        finally:
            c.stop()
    if case in ("all", "locais"):
        report["locais"] = []
        for info in counters(rom):
            report["locais"].append(visit(c, rom, folder / "antes-1f.sav", folder, info))
    return report


def main():
    if not __debug__:
        raise RuntimeError("Execute sem -O para manter os testes ativos")
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("edition", choices=["Normal", "Hard"])
    for key in ("v11", "bridge", "output"):
        p.add_argument(key, type=Path)
    p.add_argument("--case", choices=["all", "viagem", "controles", "locais"], default="all")
    a = p.parse_args()
    meta = json.loads((PACK / "recuperacao.json").read_bytes())[a.edition]
    patch = PACK / f"{a.edition}-recuperacao.bps"
    assert digest(a.v11) == meta["parent_sha256"] and digest(patch) == meta["patch_sha256"]
    c = ctypes.CDLL(str(a.bridge.resolve()))
    c.image.restype = ctypes.c_void_p
    with tempfile.TemporaryDirectory() as tmp:
        folder = Path(tmp)
        rom = folder / "candidata.gba"
        rom.write_bytes(apply(patch.read_bytes(), a.v11.read_bytes()))
        assert digest(rom) == meta["rom_sha256"]
        report = validate(c, a.edition, a.v11, rom, folder, a.case)
        if a.case == "all":
            with ZipFile(a.output.with_suffix(".zip"), "w", compression=ZIP_DEFLATED) as z:
                for name in ("perda", "antes-1f", "sem-espaco", "recuperado", "ilha"):
                    z.write(folder / f"{name}.sav", f"{a.edition}/{name}.sav")
        a.output.write_text(json.dumps(report, indent=2, ensure_ascii=False) + "\n")


if __name__ == "__main__":
    main()
