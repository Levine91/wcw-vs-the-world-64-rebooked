"""Extract or replace Rebooked's extra VPW files, including the five added wrestlers."""
import argparse
from array import array
from pathlib import Path
from struct import pack_into, unpack_from

from lz4.block import LZ4BlockError, compress, decompress

import wcw

# Raw sector-padded requests. Vader's alternate VPW outfit is the default.
# Each entry gives the VPW file number and the unpadded PlayStation size.
RAW = {45: (53, 351501), 205: (175, 198784), 175: (205, 198784),
       415: (355, 35200), 445: (385, 35200), 355: (415, 35112), 385: (445, 35112)}
NAMES = {50: 'Dynamite Kid', 61: 'Vader', 62: 'Taue', 63: 'Suzuki', 64: 'Volk Han', 65: 'Andre'}


def swap(data):
    words = array('I', data)
    words.byteswap()
    return words.tobytes()


def assets(rom):
    files = wcw.directory(rom)
    ranges = [(addr, addr+size, f'f{n:03}') for n, (_, addr, size) in enumerate(files)]
    rows = {}
    for i in range(10):
        n, _, _, who, addr, length = unpack_from('>6I', rom, 0x40A00+24*i)
        if n not in RAW or who != (50 if n == 45 else 61) or length != ((RAW[n][1]+2047) & -2048):
            raise ValueError('expected the Rebooked VPW request tables')
        rows[who, n, addr, length] = []  # Fixed sector count for raw transfers.
    for i in range(32):
        at = 0x40B00+16*i
        key, _, addr, length = unpack_from('>4I', rom, at)
        who, n = divmod(key, 65536)
        if who != 62+i//8 or not 100 < n <= 460:
            raise ValueError('unexpected compressed VPW request')
        rows.setdefault((who, n, addr, length), []).append(at+12)

    result = {}
    for (who, n, addr, length), fields in rows.items():
        source = n if fields else RAW[n][0]
        label = f'{who}-{n:03}'
        if (not 0x101000 <= addr < addr+length <= len(rom) or label in result
                or len(fields) != (0 if who < 62 else 2 if n <= 220 else 1)):
            raise ValueError(f'invalid VPW entry {label}')
        ranges.append((addr, addr+length, label))
        result[label] = (source, addr, length, fields)
    if len(result) != 31:
        raise ValueError('incomplete VPW table')
    ranges.sort()
    for left, right in zip(ranges, ranges[1:]):
        if left[1] > right[0]:
            raise ValueError(f'{left[2]} overlaps {right[2]} by {left[1]-right[0]} bytes. '
                             'Apply the updated Rebooked patch to a clean ROM')
    return result


def extract(rom, label, entry):
    _, addr, length, fields = entry
    blob = rom[addr:addr+length]
    n = int(label.split('-')[1])
    if fields:
        capacity = 0x31000 if n <= 220 else 0x9000
        return swap(decompress(blob, uncompressed_size=capacity))
    return swap(blob)[:RAW[n][1]]


def replace(rom, label, donor):
    table = assets(rom)
    if label not in table:
        raise ValueError('unknown asset. Run list for the player and request IDs')
    entry = table[label]
    _, addr, size, fields = entry
    before = extract(rom, label, entry)
    if len(before) != len(donor):
        raise ValueError(f'{label} needs {len(before)} bytes')
    if before == donor:
        return rom
    if fields:
        blob = compress(swap(donor), mode='high_compression', compression=12, store_size=False)
        if len(blob) > size:
            raise ValueError(f'{label} needs {len(blob)} packed bytes, only {size} available')
        for field in fields:
            pack_into('>I', rom, field, len(blob))
    else:
        blob = swap(donor.ljust(size, b'\0'))
    rom[addr:addr+len(blob)] = blob
    if extract(rom, label, assets(rom)[label]) != donor:
        raise ValueError('replacement did not round-trip')
    return rom


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    commands = parser.add_subparsers(dest='command', required=True)
    for cmd in ('list', 'dump', 'replace', 'verify'):
        sub = commands.add_parser(cmd)
        sub.add_argument('rom', type=Path)
        if cmd == 'replace':
            sub.add_argument('label', help='player and request IDs from list, e.g. 64-309')
            sub.add_argument('donor', type=Path)
        if cmd in ('dump', 'replace'):
            sub.add_argument('output', type=Path)
        if cmd == 'verify':
            sub.add_argument('vpw', type=Path, help='root of your extracted PS1 VPW files')
    args = parser.parse_args()
    try:
        rom = bytearray(args.rom.read_bytes())
        if args.command == 'replace':
            result = replace(rom, args.label, args.donor.read_bytes())
            with args.output.open('xb') as out:
                out.write(result)
            return
        table = assets(rom)
        if args.command == 'dump':
            args.output.mkdir()
        for label, entry in table.items():
            path = wcw.filename(rom, entry[0])
            data = extract(rom, label, entry)
            if args.command == 'list':
                print(label, NAMES[int(label[:2])], path, len(data), sep='\t')
            elif args.command == 'dump':
                with (args.output / (label + '.bin')).open('xb') as out:
                    out.write(data)
            else:
                donor = (args.vpw / path).resolve()
                if not donor.is_relative_to(args.vpw.resolve()) or donor.read_bytes() != data:
                    raise ValueError(f'{label} differs from the supplied VPW files')
        if args.command == 'verify':
            print(f'All {len(table)} extra files match VPW.')
    except (ValueError, OSError, LZ4BlockError) as exc:
        parser.error(str(exc))


if __name__ == '__main__':
    main()
