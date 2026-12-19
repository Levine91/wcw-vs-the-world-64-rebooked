"""List, extract and replace the WCW 64 port's embedded PlayStation files."""
import argparse
from pathlib import Path
from struct import pack, pack_into, unpack_from

from lz4.block import LZ4BlockError, compress, decompress

DFS = 0x3AA8D0
INDEX = 0x3D206F0
COUNT = 461
WINDOW = 8192
LIMIT = 64 * 1024 * 1024


def directory(rom):
    if not (INDEX + COUNT*16 <= len(rom) <= LIMIT and rom[:4] == b'\x80\x37\x12\x40'
            and rom[DFS+8:DFS+20] == b'DragonFS 2.0'):
        raise ValueError('expected WCW vs the World 64 or Rebooked in .z64 byte order')
    # Cross-check the linked DragonFS directory and the fast lookup table.
    entry = 0x153BDD0
    entries = []
    for n in range(COUNT):
        if not DFS <= entry <= len(rom)-256:
            raise ValueError('bad DragonFS directory link')
        link, size, name = unpack_from('>II5s', rom, entry)
        addr = DFS + unpack_from('>I', rom, entry+252)[0]
        if (name != f'f{n:03}\0'.encode() or not 20 <= size <= len(rom)-addr
                or unpack_from('>II', rom, INDEX+16*n) != (addr-DFS, size)
                or rom[addr:addr+8] not in (b'DCA3\0\1\1\1', b'DCA3\0\1\1\3')):
            raise ValueError(f'inconsistent file table at f{n:03}')
        length, raw_size = unpack_from('>II', rom, addr+8)
        if length != size-20 or not 0 < raw_size <= 8*1024*1024:
            raise ValueError(f'invalid DCA3 size at f{n:03}')
        entries.append((entry, addr, size))
        entry = DFS + link
    return entries


def filename(rom, n):
    pointer = unpack_from('>I', rom, 0x2DE210 + 12*n)[0]
    start = pointer - 0x80000000 + 0x3D00
    return rom[start:start+64].split(b'\0')[0].decode('ascii')


def unpack(blob):
    size = unpack_from('>I', blob, 12)[0]
    raw = decompress(blob[20:], uncompressed_size=size)
    if len(raw) != size:
        raise ValueError('decoded size differs from the DCA3 header')
    return raw


def matches(block):
    """Read LZ4 match positions so edits can reuse intact references."""
    i = pos = 0

    def length(n):
        nonlocal i
        if n == 15:
            while block[i] == 255:
                i += 1
                n += 255
            n += block[i]
            i += 1
        return n

    while i < len(block):
        token = block[i]
        i += 1
        literals = length(token >> 4)
        pos += literals
        i += literals
        if i == len(block):
            break
        back = unpack_from('<H', block, i)[0]
        i += 2
        count = 4 + length(token & 15)
        if not 0 < back <= min(pos, WINDOW):
            raise ValueError('match outside the 8 KiB window')
        yield pos, back, count
        pos += count


def fresh_matches(data):
    # Independent chunks keep even the longest references within 8 KiB.
    # encode() merges each chunk's final literals into the next sequence.
    for start in range(0, len(data), WINDOW):
        chunk = data[start:start+WINDOW]
        block = compress(chunk, mode='high_compression', compression=12, store_size=False)
        for pos, back, count in matches(block):
            yield start+pos, back, count


def encode(data, references):
    def extra(n):
        if n < 15:
            return b''
        return b'\xff' * ((n-15)//255) + bytes([(n-15) % 255])

    out = bytearray()
    pending = 0
    for pos, back, count in references:
        if data[pos:pos+count] != data[pos-back:pos-back+count]:
            continue
        size = pos-pending
        out.append(min(15, size)*16 + min(15, count-4))
        out += extra(size) + data[pending:pos] + pack('<H', back) + extra(count-4)
        pending = pos+count
    size = len(data)-pending
    out.append(min(15, size)*16)
    out += extra(size) + data[pending:]
    return out


def replace(rom, n, data):
    if not 0 <= n < COUNT:
        raise ValueError('file ID must be 0 through 460')
    entry, addr, size = directory(rom)[n]
    old = rom[addr:addr+size]
    before = unpack(old)
    if len(data) != len(before):
        raise ValueError(f'f{n:03} needs exactly {len(before)} unpacked bytes')
    if data == before:
        return rom
    block = encode(data, matches(old[20:]))
    if len(block)+20 > size:
        block = min(block, encode(data, fresh_matches(data)), key=len)
    blob = old[:8] + pack('>III', len(block), len(data), 32 + len(block)//256) + block
    if unpack(blob) != data:
        raise ValueError('recompression did not round-trip')

    # Do not reclaim old copies or guess which zero-filled gaps are free.
    if len(blob) > size:
        addr = len(rom) + (DFS-len(rom)) % 256
        end = (addr+len(blob)+4095) & -4096
        if end > LIMIT:
            raise ValueError(f'f{n:03} needs {len(blob)} packed bytes, only {size} available')
        rom.extend(bytes(end-len(rom)))
    rom[addr:addr+len(blob)] = blob
    pack_into('>I', rom, entry+4, len(blob))
    pack_into('>I', rom, entry+252, addr-DFS)
    pack_into('>II', rom, INDEX+16*n, addr-DFS, len(blob))
    directory(rom)
    return rom


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    commands = parser.add_subparsers(dest='command', required=True)
    for cmd in ('list', 'extract', 'dump', 'replace'):
        sub = commands.add_parser(cmd)
        sub.add_argument('rom', type=Path)
        if cmd in ('extract', 'replace'):
            sub.add_argument('id', type=int, help='file number, 0 through 460')
        if cmd == 'replace':
            sub.add_argument('replacement', type=Path)
        if cmd != 'list':
            sub.add_argument('output', type=Path)
    args = parser.parse_args()
    try:
        rom = bytearray(args.rom.read_bytes())
        entries = directory(rom)
        if args.command == 'list':
            print('ID\tOffset\tPacked\tUnpacked\tPS1 file')
            for n, (_, addr, size) in enumerate(entries):
                raw_size = unpack_from('>I', rom, addr+12)[0]
                print(f'{n:03}\t{addr:#010x}\t{size}\t{raw_size}\t{filename(rom, n)}')
        elif args.command == 'dump':
            args.output.mkdir()
            for n, (_, addr, size) in enumerate(entries):
                with (args.output / f'f{n:03}.bin').open('xb') as out:
                    out.write(unpack(rom[addr:addr+size]))
        else:
            if not 0 <= args.id < COUNT:
                parser.error('file ID must be 0 through 460')
            _, addr, size = entries[args.id]
            if args.command == 'extract':
                result = unpack(rom[addr:addr+size])
            else:
                result = replace(rom, args.id, args.replacement.read_bytes())
            with args.output.open('xb') as out:
                out.write(result)
    except (OSError, ValueError, LZ4BlockError) as exc:
        parser.error(str(exc))


if __name__ == '__main__':
    main()
