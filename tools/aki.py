"""Convert the World Tour and VPW64 animations and buttons used in Rebooked."""
import argparse
from hashlib import sha256
from pathlib import Path
from struct import pack, unpack_from

import numpy as np

import world_tour
from world_tour import rotate

VPW64 = '8b92d3c0c7a5c8a5fedd7b5fdede896eaf277e84af00d1e2b4995d1e9f9a0673'
# World Tour move 0x94 uses animation 0x118 in the wrestler's moveset.
TOUR = {'luger': 0x1546, 'flair': 0x1533, 'regal': 0x1545, 'giant': 0x1543}


def forward(pose, weight):
    if not weight:
        return pose
    parts = np.frombuffer(pose, '>i2').reshape(2, 19, 3).astype(int)
    rotation, position = parts
    # The port puts the face on part 3 and the neck on part 4.
    target = np.array([(2048, 0, 2048), rotation[3]])
    delta = (target - rotation[3:5] + 2048) % 4096 - 2048
    rotation[3:5] = (rotation[3:5] + np.rint(weight * delta)) % 4096
    for parent, child, pivot in ((2, 4, (0, -58, 0)), (4, 3, (0, -71, 0))):
        joint = position[parent] + rotate(pivot, rotation[parent])
        position[child] = np.rint(joint - rotate(pivot, rotation[child]))
    return parts.astype('>i2').tobytes()


def pose(key):
    values = list(unpack_from('>114h', world_tour.convert_pose(key, 0)))
    # Grounded poses use the port's shorter legs. Preserve flight when both
    # soles lift clear of the mat, accounting for the 90 vs 80 standing hip.
    y = -world_tour.signed(unpack_from('>I', key, 4)[0] >> 11, 10)
    lift = max(0, values[58] - y - 10)
    for i in range(58, 114, 3):
        values[i] -= lift
    return pack('>114h', *values)


def animation(source, number):
    start, end = unpack_from('>II', source, 0xc7b578 + 4*(number-1))
    if start & 1:
        raise ValueError('unexpected VPW64 file format')
    clip = source[0x4ad00+start:0x4ad00+(end & ~1)]
    ticks, = unpack_from('>H', clip, 2)
    count = ticks // 2 + 1
    if len(clip) not in (4+98*count, 4+98*(count+1)):
        raise ValueError('unexpected VPW64 key count')
    return ticks, b''.join(pose(clip[i:i+98]) for i in range(4, 4+98*count, 98))


def poses(source, number):
    start, end = unpack_from('>II', source, 0x7c1c70 + 4*(number-1))
    clip = source[0x39500+start:0x39500+(end & ~1)]
    ticks, = unpack_from('>H', clip, 2)
    if start & 1 or len(clip) != 4 + 98*(ticks//2 + 1):
        raise ValueError('unexpected World Tour taunt format')
    keys = np.array([unpack_from('>114h', world_tour.convert_pose(clip[i:i+98], 0))
                     for i in range(4, len(clip), 98)])
    frames = keys[np.arange(ticks)//2]
    frames[1::2] += ((np.diff(keys, axis=0)+2048) % 4096 - 2048) // 2
    # Fit all joints to the port's 9-bit rotations, including the in-between poses.
    for frame in frames.reshape(-1, 2, 19, 3):
        angles, pos = frame
        angles[:] = (angles+4) % 4096 // 8 * 8
        pos[:] = world_tour.grounded_positions(angles, pos[0])
        # World Tour orders neck then head. WCW's face mesh is part 3.
        frame[:, [3, 4]] = frame[:, [4, 3]]
    return frames


def encode(frames):
    """MAIN's stream has a 7-byte initial pose per part, then signed deltas."""
    parts = frames.reshape(-1, 2, 19, 3).transpose(0, 2, 1, 3).reshape(-1, 19, 6).copy()
    parts[:, :, :3] //= 8
    delta = np.diff(parts, axis=0)
    delta[:, :, :3] = (delta[:, :, :3]+256) % 512 - 256
    delta = delta.reshape(len(delta), 114)
    peak = np.maximum(delta.max(0), -1-delta.min(0))
    widths = [max(2, int(x).bit_length()+1) for x in peak]
    if max(widths) > 9:
        raise ValueError('animation delta exceeds 9 bits')
    # No per-axis bias. Widths and deltas both follow XYZ angles, XYZ position.
    out = bytearray(pack('<H', len(frames)) + bytes(15))
    out.extend(a*16+b for a, b in zip(widths[::2], widths[1::2]))
    for ax, ay, az, x, y, z in parts[0].tolist():
        if abs(x) >= 256 or max(abs(y), abs(z)) >= 512:
            raise ValueError('initial pose exceeds position field')
        word = az << 47 | ay << 38 | ax << 29
        word |= abs(x) | (x < 0) << 8 | abs(y) << 9 | (y < 0) << 18
        word |= abs(z) << 19 | (z < 0) << 28
        out.extend(word.to_bytes(7, 'big'))
    bits = [(delta[:, i, None] >> np.arange(n-1, -1, -1)) & 1 for i, n in enumerate(widths)]
    out.extend(np.packbits(np.column_stack(bits)).tobytes())
    return bytes(out)


def convert(rom):
    digest = sha256(rom).hexdigest()
    if digest == VPW64:
        for number in range(0x2011, 0x201B):
            ticks, keys = animation(rom, number)
            yield f'strike-{number:x}-{ticks}ticks.bin', keys
    elif digest == world_tour.SOURCE_SHA256:
        yield 'buttons.bin', world_tour.buttons(rom)
        lock = world_tour.lockup_poses(rom, breakaway=True)
        yield 'lockup.bin', lock[0x802B0000]
        yield 'release-front.bin', lock[0x80174800]
        yield 'release-rear.bin', lock[0x8016C000]
        for label, number, ticks in (('guard', 0xBEE, 24), ('rise', 0xBE6, 10)):
            offset, end = unpack_from('>II', rom, 0x7C1C70 + 4*(number-1))
            clip = rom[0x39500+offset:0x39500+end]
            keys = []
            for i in range(ticks//2+1):
                frame = clip[4+i*98:4+(i+1)*98]
                weight = 1 if label == 'guard' else 1-i/5
                keys.append(forward(world_tour.convert_pose(frame, 0), weight))
            yield f'{label}.bin', b''.join(keys)
        for name, number in TOUR.items():
            yield f'taunt-{name}.bin', encode(poses(rom, number))
    else:
        raise ValueError('expected World Tour (USA, revision 1) or VPW64. See README for SHA-256')


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('rom', type=Path)
    parser.add_argument('output', type=Path, help='a new directory for converted files')
    args = parser.parse_args()
    try:
        files = dict(convert(args.rom.read_bytes()))
        args.output.mkdir()
        for name, data in files.items():
            with (args.output / name).open('xb') as out:
                out.write(data)
            print(name, len(data))
    except (OSError, ValueError) as exc:
        parser.error(str(exc))


if __name__ == '__main__':
    main()
