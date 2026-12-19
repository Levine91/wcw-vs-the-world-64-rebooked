"""Convert the menu buttons and paired animations from US World Tour revision 1."""
import hashlib
import math
import struct

SOURCE_SHA256 = '3711c8838b18374d1c7be0192ad824082d33978f00b886d145bc55a782325d4d'
# File IDs in the World Tour table, attacker then defender for each hold.
FRONT = (0xB78, 0xB79)
REAR = (0xB7C, 0xB7D)

# Parent, child, and shared joint in the original PS1 model coordinates.
# Fitted from the rotations and translations of the game's own poses.
JOINTS = (
    (0, 1, (0, -23, 0)), (1, 2, (0, -36, 1)),
    (2, 3, (0, -58, 0)), (3, 4, (0, -72, 0)),
    (0, 6, (9, -6, 0)), (6, 5, (0, 31, 0)), (5, 7, (9, 74, 0)),
    (2, 11, (23, -57, 0)), (11, 10, (24, -28, 0)),
    (10, 8, (24, -6, 0)), (8, 9, (24, 4, -5)),
    (0, 13, (-9, -6, 1)), (13, 12, (6, 31, 0)), (12, 14, (-9, 75, 0)),
    (2, 18, (-20, -57, 0)), (18, 15, (-24, -29, 0)),
    (15, 16, (-24, -7, 0)), (16, 17, (-24, 4, 9)),
)
SOLE = ((4, 88, -2), (5, 88, -21), (5, 88, 8), (12, 88, 8),
        (14, 88, -21), (15, 88, -3))


def rotate(point, angles):
    """PS1 RotMatrix uses Rx Ry Rz and 4096 units per turn."""
    x, y, z = point
    rx, ry, rz = (a * math.tau / 4096 for a in angles)
    c, s = math.cos(rz), math.sin(rz)
    x, y = x*c - y*s, x*s + y*c
    c, s = math.cos(ry), math.sin(ry)
    x, z = x*c + z*s, z*c - x*s
    c, s = math.cos(rx), math.sin(rx)
    return x, y*c - z*s, y*s + z*c


def signed(value, bits):
    magnitude = value & ((1 << bits) - 1)
    return -magnitude if value & (1 << bits) else magnitude


def convert_pose(frame, forward):
    angles = []
    position = None
    off = 0
    for part in range(19):
        word, = struct.unpack_from('>I', frame, off)
        off += 4
        # Ten bits per axis. Turn Y and Z around for the PS1 coordinate system.
        x, y, z = ((word >> bit & 1023) * 4 for bit in (0, 10, 20))
        angles.append((x, -y % 4096, -z % 4096))
        tag = word >> 30
        if part == 0 and tag == 2:
            root, = struct.unpack_from('>I', frame, off)
            position = (signed(root, 10), -signed(root >> 11, 10), forward - signed(root >> 22, 9))
            off += 4
        elif tag == 3:
            off += 3  # World Tour joint positions belong to its own models

    translations = grounded_positions(angles, position)
    return struct.pack('>114h', *(v for triple in angles + translations for v in triple))


def grounded_positions(angles, root):
    pos = [root] + [None] * 18
    # Every PS1 part rotates around the model origin. Translate each child
    # until its joint coincides with its parent's, then ground both boots.
    for parent, child, joint in JOINTS:
        p = rotate(joint, angles[parent])
        c = rotate(joint, angles[child])
        pos[child] = tuple(t + a - b for t, a, b in zip(pos[parent], p, c))
    floor = max(pos[i][1] + rotate((side*x, y, z), angles[i])[1]
                for i, side in ((7, 1), (14, -1)) for x, y, z in SOLE)
    return [(round(x), round(y - floor), round(z)) for x, y, z in pos]


def world_tour_rom(path):
    rom = path.read_bytes()
    if hashlib.sha256(rom).hexdigest() != SOURCE_SHA256:
        raise ValueError('expected the World Tour (U) revision 1 .z64 used by this project')
    return rom


def menu_buttons(rom):
    """Keep the original RGBA5551 palette and sample the 20x14 CI4 font cells."""
    data = bytearray(rom[0x35770:0x35790])
    # Retain both letter stems and the thin gaps at the two menu sizes.
    for ys, ab, z in (
        ((0, 1, 2, 3, 5, 6, 7, 8, 9, 11, 12, 13),
         (0, 2, 4, 6, 7, 9, 10, 12, 13, 15, 17, 19),
         (0, 3, 5, 7, 8, 9, 10, 11, 12, 14, 16, 19)),
        ((0, 1, 2, 4, 6, 7, 9, 11, 12, 13),
         (0, 3, 6, 7, 9, 10, 12, 13, 16, 19),
         (0, 3, 7, 8, 9, 10, 11, 12, 16, 19)),
    ):
        for offset, xs in ((0x3590c, ab), (0x35a0c, ab), (0x35d0c, z)):
            tile = bytearray(128)
            for row, y in enumerate(ys):
                start = offset + 16*y
                pixels = rom[start:start+10].hex()
                tile[row*8:row*8+len(xs)//2] = bytes.fromhex(''.join(pixels[x] for x in xs))
            data.extend(tile)
    return data


def lockup_poses(rom, breakaway=False):

    def pair(ids, ticks, spacing):
        # MAIN spaces both grips 80 units apart. Bring the waist lock models
        # 14 units closer each, including the first pose of the release.
        result = bytearray()
        keys = ticks // 2 + 1
        for file_id, forward in zip(ids, (spacing, -spacing)):
            start, end = struct.unpack_from('>II', rom, 0x7C1C70 + (file_id - 1)*4)
            clip = rom[0x39500 + start:0x39500 + end]
            if len(clip) != 4 + keys*98 or int.from_bytes(clip[2:4], 'big') != ticks:
                raise ValueError(f'unexpected World Tour animation {file_id:#x}')
            for key in range(keys):
                # Close only the idle loops. Preserve the release's final step.
                off = 4 + (0 if ticks == 30 and key == 15 else key)*98
                result.extend(convert_pose(clip[off:off+98], forward))
        return result

    poses = {0x802b0000: pair(FRONT, 30, 0) + pair(REAR, 30, 14)}
    if breakaway:
        poses[0x80174800] = pair((0xB7A, 0xB7B), 27, 0)
        poses[0x8016c000] = pair((0xB7E, 0xB7F), 39, 14)
    return poses


def buttons(wt):
    old = menu_buttons(wt)
    data = bytearray(old[:32])
    for base, ys, xs in (
        (32, (0,1,2,3,5,6,7,8,9,11,12,13), (0,2,4,6,7,9,10,12,13,15,17,19)),
        (416, (0,1,2,4,6,7,9,11,12,13), (0,3,6,7,9,10,12,13,16,19)),
    ):
        up = bytearray(96)
        for i, y in enumerate(ys):
            pos = 0x35f0c+16*y
            pixels = wt[pos:pos+10].hex()
            up[i*8:i*8+len(xs)//2] = bytes.fromhex(''.join(pixels[x] for x in xs))
        data.extend(old[base:base+96] + old[base+128:base+224])
        data.extend(up + old[base+256:base+352])
    return data
