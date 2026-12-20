from pathlib import Path
from struct import pack
from subprocess import run
from tempfile import TemporaryDirectory


def compile_hook(data, previous, src=None):
    with TemporaryDirectory() as tmp:
        tmp = Path(tmp)

        def build(*cmd):
            run(["arm-none-eabi-" + cmd[0], *cmd[1:]], cwd=tmp, check=True)

        src = src or Path(__file__).resolve().with_name("continuar.c")
        build(
            "gcc",
            "-Os",
            "-mthumb",
            "-mcpu=arm7tdmi",
            "-ffreestanding",
            "-S",
            src,
            "-o",
            "view.s",
        )
        build("as", "view.s", "-o", "view.o")
        (tmp / "entry.s").write_text(f""".syntax unified
.cpu arm7tdmi
.thumb
.global entry
.thumb_func
entry:
    push {{r0-r3,lr}}
    ldr r0, =0x030052cc
    ldr r0, [r0]
    ldr r1, ={0x8000000 + data}
    bl refresh
    pop {{r0-r3}}
    pop {{r3}}
    mov lr,r3
    ldr r3,={0x08000001 + previous}
    bx r3
.ltorg
""")
        build("as", "entry.s", "-o", "entry.o")
        build(
            "ld",
            "-e",
            "entry",
            "-Ttext=0x0846f400",
            "-o",
            "view.elf",
            "entry.o",
            "view.o",
        )
        build("objcopy", "-O", "binary", "-j", ".text", "view.elf", "view.bin")
        return (tmp / "view.bin").read_bytes()
