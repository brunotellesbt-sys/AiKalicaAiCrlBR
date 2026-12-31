#!/bin/sh
# Reproduzir a rotina Thumb a partir da fonte usando GNU binutils.
set -eu
cd "$(dirname "$0")"
tmp=$(mktemp -d)
trap 'rm -rf "$tmp"' EXIT
arm-none-eabi-as -mcpu=arm7tdmi -mthumb pesca.s -o "$tmp/pesca.o"
arm-none-eabi-ld -Ttext=0x0817959c -e 0x0817959d "$tmp/pesca.o" -o "$tmp/pesca.elf"
arm-none-eabi-objcopy -O binary -j .text "$tmp/pesca.elf" "$tmp/pesca.bin"
python3 -c 'import pathlib, sys; print(pathlib.Path(sys.argv[1]).read_bytes().hex())' "$tmp/pesca.bin"
