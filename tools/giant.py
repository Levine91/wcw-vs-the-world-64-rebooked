"""Recreate The Giant's two texture sets and four TMDs from the original ROMs."""
import argparse
from hashlib import sha256
from pathlib import Path
from struct import unpack_from

import numpy as np

import wcw
from world_tour import world_tour_rom

WCW = 'b6bc1c0c17ca66e18f3214e9189f4fb40ce3b3341852d34dc1a226a746d29f93'
HEAD = 3
PAGE = 0x8060
FACE = 5 * PAGE


def tour_file(rom, number):
    start, end = unpack_from('>II', rom, 0x7c1c70 + 4*(number-1))
    src = rom[0x39500+start:0x39500+end]
    if src[0]:
        return src
    # World Tour LZSS starts its 4096-byte dictionary at 0xfee. These three
    # short records reference only bytes already emitted by the same record.
    size = int.from_bytes(src[1:3], 'big')
    out = bytearray()
    pos = 3
    while len(out) < size:
        flags = src[pos]
        pos += 1
        for bit in range(8):
            if flags & (1 << bit):
                out.append(src[pos])
                pos += 1
            else:
                lo, hi = src[pos:pos+2]
                pos += 2
                at = (lo + ((hi & 0xf0) << 4) + 18) & 0xfff
                for i in range(3 + (hi & 15)):
                    out.append(out[at+i])
            if len(out) >= size:
                break
    assert len(out) == size
    return out


def head_texture(rom):
    # Giant is entry 12. His face is one mirrored 32x64 CI8 half. The
    # separate long hair is a 64x32 CI4 texture with its own palette.
    assert unpack_from('>7H', rom, 0x2f5c4) == (0x568, 0x56b, 0, 0x567, 0x569, 0x56a, 0x56c)
    face = np.frombuffer(tour_file(rom, 0x56c), 'u1', offset=8).reshape(64, 32)
    hair = np.frombuffer(tour_file(rom, 0x569), 'u1', offset=8)
    hair = np.stack([hair >> 4, hair & 15], axis=1).reshape(32, 64)
    colors = np.concatenate([np.frombuffer(tour_file(rom, n), '>u2') for n in (0x56a, 0x567)])
    rgb = np.stack([(colors >> shift) & 31 for shift in (11, 6, 1)], axis=1).astype(int)
    # Sample the donor palette from highlights to shadows, keeping the dark
    # hair and beard shades distinct in the port's single 16-color CLUT.
    pal = rgb[[0, 24, 8, 16, 36, 48, 68, 80, 96, 116, 136, 160, 176, 188, 196, 271]]
    nearest = ((rgb[:, None] - pal)**2).sum(axis=2).argmin(axis=1)
    pixels = np.full((128, 256), 14, dtype='u1')
    mirrored = np.hstack([face, face[:, ::-1]])
    pixels[:, 64:192] = nearest[mirrored].repeat(2, 0).repeat(2, 1)
    pixels[:32, :64] = nearest[256:][hair]
    clut = pal @ [1, 32, 1024]
    clut[clut == 0] = 0x8000  # opaque black
    return clut.astype('<u2').tobytes(), (pixels[:, ::2] | pixels[:, 1::2] << 4).tobytes()


def texture(original, alternate, head, standard):
    data = bytearray(original)
    if standard:
        data[:PAGE] = alternate[:PAGE]
        # The lower 64 rows of the face page hold the hips on a second CLUT.
        data[FACE+52:FACE+84] = alternate[FACE+52:FACE+84]
        data[FACE+0x4060:FACE+0x6060] = alternate[FACE+0x4060:FACE+0x6060]
        # Recolor both torso palettes and the hip palette, including the
        # blended pixels at the shoulder. Leave leg and boot pages intact.
        shades = {0x5441: 3, 0x5862: 4, 0x4c20: 2, 0x4420: 2, 0x4020: 2,
                  0x3000: 1, 0x5420: 3, 0x5421: 3, 0x3820: 2, 0x3420: 1,
                  0x2c00: 1, 0x2400: 1, 0x1c00: 1, 0x1800: 1, 0x1400: 1, 0x1000: 1}
        black = {k: v*0x421 for k, v in shades.items()}
        black.update({0x3971: 0x214f, 0x48a7: 0x10a6, 0x4257: 0x3196})
        for start in (20, 52, FACE+52):
            palette = np.frombuffer(data, '<u2', 16, start)
            palette[:] = [black.get(c, c) for c in palette]
    palette, indices = head
    data[FACE+20:FACE+52] = palette
    data[FACE+96:FACE+96+len(indices)] = indices
    return data


def objects(tmd):
    assert unpack_from('<3I', tmd) == (65, 0, 19)
    return np.frombuffer(tmd, '<u4', 19*7, 12).reshape(19, 7)


def triangles(tmd, part):
    obj = objects(tmd)[part]
    pos = 12 + int(obj[4])
    for _ in range(obj[5]):
        size = 4 + tmd[pos+1]*4
        yield pos, tmd[pos:pos+size]
        pos += size


def model(original, alternate, sabu, standard):
    data = bytearray(original)
    table = objects(data)
    if standard:
        # Same body vertices, different primitive layout for the singlet.
        alt = objects(alternate)
        table[:3, 4:6] = alt[:3, 4:6]
        table[HEAD, 4] = alt[HEAD, 4]
        begin, end = 12+int(table[0, 4]), 12+int(table[HEAD, 4])
        data[begin:end] = alternate[begin:end]
        old, new = int(table[1, 2])+12, int(alt[1, 2])+12
        count = int(alt[1, 3])*8
        data[old:old+count] = alternate[new:new+count]
        for i in (0, 2):
            for pos, tri in triangles(data, i):
                if tri[1] == 4:
                    tone = 8 if tri[4:7] == bytes.fromhex('00004a') else 24
                    data[pos+4:pos+7] = bytes([tone])*3

    obj, donor = table[HEAD], objects(sabu)[HEAD]
    for k in (0, 2):
        start, source = int(obj[k])+12, int(donor[k])+12
        n = int(donor[k+1])
        assert n <= obj[k+1]
        obj[k+1] = n
        data[start:start+n*8] = sabu[source:source+n*8]
    # Uniform scale preserves Sabu's normals. Align his neck with Giant's.
    xyz = np.frombuffer(data, '<i2', 4*int(obj[1]), 12+int(obj[0])).reshape(-1, 4)[:, :3]
    donor_xyz = xyz.copy()
    xyz[:] = np.rint((xyz + [0, 72, 0])*1.15 - [0, 81, 0])
    obj[5] = donor[5]
    pos = 12 + int(obj[4])
    template = next(tri for _, tri in triangles(sabu, HEAD) if tri[1] == 6)
    for _, tri in triangles(sabu, HEAD):
        packet = bytearray(tri)
        if tri[1] == 6:
            for u in (4, 8, 12):
                packet[u] = 64 + tri[u]//2
        elif set(tri[10::4]) in ({0, 4, 5}, {0, 1, 4}):
            # Two interior triangles under the neck retain flat shading.
            packet[4:7] = bytes((41, 16, 8))
        else:
            # Convert the solid back of Sabu's head to textured triangles.
            packet = bytearray(template[:16] + tri[8:])
            for k, vertex in enumerate(tri[10::4]):
                x, y, z = map(int, donor_xyz[vertex])
                packet[4+4*k] = 16 + x
                packet[5+4*k] = min(31, max(0, round((y+89)*0.7 + z*0.25)))
        assert pos+len(packet) <= 12+table[4, 4]
        data[pos:pos+len(packet)] = packet
        pos += len(packet)
    return data


def copy_boots(blue, black):
    # Boot shafts start at row 170. Keep the alternate skin palette above
    # them and map the standard boot and lace colors into compatible slots.
    slots = np.array([0, 1, 2, 3, 5, 6, 8, 9, 10, 11, 13, 14])
    remap = np.zeros(16, dtype='u1')
    remap[slots] = [3, 7, 0, 2, 8, 5, 9, 10, 11, 12, 14, 13]
    for page in (3*PAGE, 4*PAGE):
        for offset in (page+20, page+52):
            palette = np.frombuffer(blue, '<u2', 16, offset)
            palette[remap[slots]] = np.frombuffer(black, '<u2', 16, offset)[slots]
        start = page + 96 + 170*128
        pixels = np.frombuffer(black, 'u1', (256-170)*128, start)
        blue[start:page+PAGE] = (remap[pixels & 15] | remap[pixels >> 4] << 4).tobytes()


def convert(rom, tour):
    if sha256(rom).hexdigest() != WCW:
        raise ValueError('expected the original untouched WCW vs the World 64.z64')
    head = head_texture(tour)
    files = wcw.directory(rom)

    def source(n):
        _, addr, size = files[n]
        return wcw.unpack(rom[addr:addr+size])

    black = texture(source(190), source(220), head, True)
    blue = texture(source(220), source(220), head, False)
    copy_boots(blue, black)
    yield 190, black
    yield 220, blue
    for i in (370, 400, 430, 460):
        # Models are grouped by player and outfit. Sabu is 36, Giant is 60.
        standard = i < 430
        original = source(i)
        alternate = source(i+60) if standard else original
        body = model(original, alternate, source(i-24), standard)
        if not standard:
            # The two feet use solid polygons, separate from the boot shafts.
            for part in (7, 14):
                for pos, tri in triangles(body, part):
                    if tri[1] == 4 and tri[4:7] == b'\xc7\0\0':
                        body[pos+4:pos+7] = bytes(3)
        yield i, body


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('wcw', type=Path)
    parser.add_argument('tour', type=Path)
    parser.add_argument('output', type=Path, help='a new directory for the six files')
    args = parser.parse_args()
    try:
        assets = dict(convert(args.wcw.read_bytes(), world_tour_rom(args.tour)))
        args.output.mkdir()
        for n, data in assets.items():
            name = f'f{n:03}.' + ('tmd' if n > 220 else 'dat')
            with (args.output / name).open('xb') as out:
                out.write(data)
            print(name, len(data))
    except (ValueError, OSError) as exc:
        parser.error(str(exc))


if __name__ == '__main__':
    main()
