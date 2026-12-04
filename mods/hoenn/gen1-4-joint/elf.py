"""Keep the linker symbols and map the edition's exact cartridge into an ARM ELF."""
from hashlib import sha256
import lzma
from pathlib import Path
import struct

HERE = Path(__file__).resolve().parent
TEMPLATE = HERE / 'symbols.xz'
ROM_BASE = 0x08000000
PROGRAM = struct.Struct('<8I')
SECTION = struct.Struct('<10I')


def headers(data):
    program_offset, section_offset = struct.unpack_from('<II', data, 28)
    ph_size, ph_count, sh_size, sh_count, names_index = struct.unpack_from('<5H', data, 42)
    if (data[:7] != b'\x7fELF\x01\x01\x01' or (ph_size, sh_size) != (PROGRAM.size, SECTION.size)
            or struct.unpack_from('<H', data, 18)[0] != 40):
        raise ValueError('Expected the 32-bit little-endian ARM executable')
    programs = [PROGRAM.unpack_from(data, program_offset + i * ph_size) for i in range(ph_count)]
    sections = [list(SECTION.unpack_from(data, section_offset + i * sh_size)) for i in range(sh_count)]
    return program_offset, programs, sections, names_index


def rom_loads(programs):
    for kind, offset, _, physical, size, *_ in programs:
        if kind == 1 and size:
            yield offset, physical - ROM_BASE, size


def make_template(source):
    # Authenticate the native linker output before removing the ROM bytes.
    import json
    base = json.loads((HERE.parent / 'persistent-avatar/validation.json').read_bytes())
    if sha256(source).hexdigest() != base['elf_sha256']:
        raise ValueError('The input ELF differs from the persistent-avatar link')
    data = bytearray(source)
    for offset, _, size in rom_loads(headers(data)[1]):
        data[offset:offset + size] = bytes(size)
    return lzma.compress(data)


def reference_elf(template, rom):
    data = bytearray(lzma.decompress(template))
    program_offset, programs, sections, names_index = headers(data)
    end = 0
    for offset, start, size in rom_loads(programs):
        if start != end or start + size > len(rom):
            raise ValueError('Discontinuous ROM load addresses')
        end = start + size
        data[offset:offset + size] = rom[start:end]

    # The original link ends after the initialized RAM images. Expose all
    # subsequent cartridge bytes (reefs, lighting, chapter, postgame) to GDB.
    address = ROM_BASE + end
    length = len(rom) - end
    tail = len(data)
    if tail % 4 or end % 4 or not length:
        raise ValueError('Invalid extension address')
    ph = program_offset + len(programs) * PROGRAM.size
    if data[ph:ph + PROGRAM.size] != bytes(PROGRAM.size):
        raise ValueError('No header space for the cartridge extension')
    PROGRAM.pack_into(data, ph, 1, tail, address, address, length, length, 5, 4)
    struct.pack_into('<H', data, 44, len(programs) + 1)
    data.extend(rom[end:])

    names = sections[names_index]
    start, size = names[4:6]
    new_names = data[start:start + size] + b'.journey.final\0'
    names[4:6] = len(data), len(new_names)
    data.extend(new_names)
    data.extend(bytes(-len(data) % 4))
    sections.append([size, 1, 6, address, tail, length, 0, 0, 4, 0])
    struct.pack_into('<I', data, 32, len(data))
    struct.pack_into('<H', data, 48, len(sections))
    for section in sections:
        data.extend(SECTION.pack(*section))
    return data
