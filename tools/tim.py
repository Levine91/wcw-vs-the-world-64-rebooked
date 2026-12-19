"""Inspect and swap indexed TIMs in WCW and Virtual Pro Wrestling PS1 files."""
import argparse
import re
from pathlib import Path
from struct import iter_unpack, unpack_from

from PIL import Image

MAGIC = re.compile(rb'\x10\0\0\0[\x08\x09]\0\0\0')
PORTRAIT_SIZE = 0x1C24


def layout(tim):
    """Return palette size, count, pixel offset, width and height."""
    if len(tim) < 32 or not MAGIC.match(tim):
        raise ValueError('expected a 4-bit or 8-bit indexed TIM')
    colors = 16 if tim[4] == 8 else 256
    length, width, rows = unpack_from('<I4xHH', tim, 8)
    if width != colors or not rows or length != 12 + 2*width*rows or len(tim) < 20+length:
        raise ValueError('invalid TIM palette')
    size, words, height = unpack_from('<I4xHH', tim, 8+length)
    # Attire pages sometimes sign-extend the length 0x800C to 0xFFFF800C.
    if size == 0xFFFF800C:
        size = 0x800C
    if not words or not height or size != 12 + words*height*2 or len(tim) < 8+length+size:
        raise ValueError('invalid TIM image size')
    return colors, rows, 20+length, words*(4 if colors == 16 else 2), height


def images(data):
    end = 0
    for match in MAGIC.finditer(data):
        start = match.start()
        if start < end:
            continue
        try:
            colors, _, pixels, width, height = layout(memoryview(data)[start:])
        except ValueError:
            continue
        end = start + pixels + width*height//(2 if colors == 16 else 1)
        yield start, data[start:end]


def portrait(data, offset):
    # The original 13 spare TIMs follow the profile cards. Rebooked uses
    # some of that space for extra cards and the last five for IDs 61-65.
    bases = {0x124450: (0x68B80, 0x10D67C), 0x112DD0: (0x57500, 0xFBFFC)}
    if len(data) in bases and data[offset:offset+8] == b'\x10\0\0\0\x09\0\0\0':
        for base, count, prefix in zip(bases[len(data)], (61, 13), ('p', 'extra')):
            index, remainder = divmod(offset-base, PORTRAIT_SIZE)
            if not remainder and 0 <= index < count:
                return prefix + str(index if prefix == 'p' else index+1)
    return ''


def locate(data, selector):
    for off, tim in images(data):
        if selector.lower() in (hex(off), str(off), portrait(data, off)) and selector:
            return off, tim
    raise ValueError(f'no indexed TIM at {selector}. Run list to see available entries')


def preview(tim, row):
    colors, rows, pixels, width, height = layout(tim)
    if not 0 <= row < rows:
        raise ValueError(f'palette row must be 0 through {rows-1}')
    start = 20 + row*colors*2
    palette = []
    for (word,) in iter_unpack('<H', tim[start:start+colors*2]):
        palette.extend(round(((word >> shift) & 31) * 255/31) for shift in (0, 5, 10))
    indices = tim[pixels:]
    if colors == 16:
        indices = bytes(i for b in indices for i in (b & 15, b >> 4))
    image = Image.frombytes('P', (width, height), indices)
    image.putpalette(palette)
    return image


def replace(data, selector, donor):
    off, old = locate(data, selector)
    if layout(old) != layout(donor) or len(donor) != len(old):
        raise ValueError('the image dimensions, bit depth and palette count must match')
    pixels = layout(old)[2]
    # Keep both destination VRAM coordinates and the original length fields.
    result = bytearray(data)
    result[off+20:off+pixels-12] = donor[20:pixels-12]
    result[off+pixels:off+len(old)] = donor[pixels:]
    return result


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    commands = parser.add_subparsers(dest='command', required=True)
    for cmd in ('list', 'extract', 'dump', 'replace'):
        sub = commands.add_parser(cmd)
        sub.add_argument('source', type=Path)
        if cmd in ('extract', 'replace'):
            sub.add_argument('entry', help='offset from list or a portrait such as p30 or extra9')
        if cmd == 'replace':
            sub.add_argument('donor', type=Path, help='one complete .tim file')
        if cmd != 'list':
            sub.add_argument('output', type=Path)
        if cmd == 'extract':
            sub.add_argument('--palette', type=int, default=0, help='palette row for .png preview')
    args = parser.parse_args()
    try:
        data = args.source.read_bytes()
        if args.command == 'list':
            print('Offset\tPortrait\tSize\tColors\tPalettes')
            for off, tim in images(data):
                colors, rows, _, width, height = layout(tim)
                print(f'{off:#x}\t{portrait(data, off)}\t{width}x{height}\t{colors}\t{rows}')
        elif args.command == 'dump':
            args.output.mkdir()
            for off, tim in images(data):
                name = portrait(data, off) or hex(off)
                with (args.output / (name+'.tim')).open('xb') as out:
                    out.write(tim)
                with (args.output / (name+'.png')).open('xb') as out:
                    preview(tim, 0).save(out, format='PNG')
        elif args.command == 'replace':
            result = replace(data, args.entry, args.donor.read_bytes())
            with args.output.open('xb') as out:
                out.write(result)
        else:
            _, tim = locate(data, args.entry)
            if args.output.suffix.lower() == '.png':
                image = preview(tim, args.palette)
                with args.output.open('xb') as out:
                    image.save(out, format='PNG')
            else:
                with args.output.open('xb') as out:
                    out.write(tim)
    except (OSError, ValueError) as exc:
        parser.error(str(exc))


if __name__ == '__main__':
    main()
