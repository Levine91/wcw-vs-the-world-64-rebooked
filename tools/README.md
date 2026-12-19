# Rebooked modding tools

These are portable versions of the Python scripts used to make Rebooked. Use them to study a file, transfer a portrait, or rebuild specific assets with your own game files. Installing a release patch requires none of these tools.

| Script | What it does |
| --- | --- |
| [wcw.py](wcw.py) | Lists, extracts and replaces the 461 PlayStation files embedded in the original N64 port and both Rebooked editions. |
| [tim.py](tim.py) | Finds 4-bit and 8-bit indexed PlayStation TIMs in menus and attire files. Exports TIMs and PNG previews and imports matching TIMs. |
| [extras.py](extras.py) | Exports, checks and replaces Rebooked’s 31 separate VPW files. These include Dynamite Kid’s move bank and the models and textures of Vader, Taue, Suzuki, Volk Han and André. |
| [giant.py](giant.py) | Rebuilds The Giant’s two texture sets and four model files using WCW and World Tour. |
| [aki.py](aki.py) and [world_tour.py](world_tour.py) | Convert World Tour buttons, lock-ups, releases, crouch guard, rising animation and taunts, plus the ten VPW64 crouch strikes. |

## Setup

Use Python 3.10 or later. Keep the scripts together and run these commands from their directory. A virtual environment is optional.

```sh
python -m pip install -r requirements.txt
python wcw.py --help
```

Substitute the paths to your own files. The examples use `original.z64` for the unmodified WCW port (CRC32 `A6FFA7A0`), `rebooked.z64` for either current edition, and `vpw/` for the extracted PlayStation *Virtual Pro Wrestling* disc. Only supply the games needed for the command you run.

The v1.1 port has a different file layout. For the archive examples, use the original port or either patched edition. The Giant conversion requires the original port.

**Keep a clean source.** Outputs must be new files or directories. Each import writes a copy. To make several changes, use the previous output as the next input. Keep game files, save data and extracted assets outside the repository.

## Example — import Ken Shamrock’s VPW portrait

```sh
python wcw.py extract original.z64 94 menu.bin
python tim.py extract vpw/SHINKOU.BIN p30 shamrock.tim
python tim.py replace menu.bin p26 shamrock.tim edited.bin
python wcw.py replace original.z64 94 edited.bin custom.z64
python wcw.py extract custom.z64 94 check.bin
python tim.py extract check.bin p26 check.png
```

Open `check.png` to see the portrait read back from the new ROM. Rebooked already includes this swap. To edit Rebooked, extract its own menu first so you keep the new names, profiles and graphics.

| Portrait | VPW PS1 source | WCW destination |
| --- | --- | --- |
| Ken Shamrock | `p30` | `p26` |
| Terry Funk | `p55` | `p56` |
| Vader | WCW’s original `extra9` at `0x11b79c` | `extra9` |
| Akira Taue | `p18` | `extra10` |
| Minoru Suzuki | `p25` | `extra11` |
| Volk Han | `p29` | `extra12` |
| André the Giant | `p60` | `extra13` |

The last five slots become playable through Rebooked’s roster code. Swapping a portrait alone changes the picture. The games use different roster orders. Use `list` to see the actual offsets and available entries.

## Browse menus and attires

```sh
python wcw.py list rebooked.z64
python wcw.py dump rebooked.z64 archive
python tim.py list archive/f094.bin
python tim.py dump archive/f094.bin menu-art
python tim.py extract archive/f190.bin 0x0 torso.png --palette 1
```

`wcw.py dump` writes `f000.bin` through `f460.bin`. Use the ID in `list` to look up each original filename. Useful entries include the move banks (1–60), MAIN.EXE (62), RESULT.BIN (64), ring data (66–90), SHINKOU.BIN (94), attire texture banks (101–220) and TMD models (221–460). A file ID and a wrestler’s roster ID can differ.

`tim.py` works on extracted files from either PS1 game or the port. Use the offset printed by `list` for any indexed TIM. PNG previews show one palette row at a time, starting at zero. They omit PlayStation blending. Use the full `.tim` for import. The new image must match the existing dimensions, bit depth and palette count. The importer preserves the destination’s VRAM coordinates.

## Rebooked’s extra models, textures and moves

```sh
python extras.py list rebooked.z64
python extras.py dump rebooked.z64 extra-files
python extras.py verify rebooked.z64 vpw
python extras.py replace rebooked.z64 64-309 vpw/TMD/TMD30_3/29_3M.TMD han.z64
```

The label pairs a roster ID with the file number requested by the game. For example, `64-309` selects Volk Han’s Player 1 alternate model. The example uses the original VPW file, so a current unedited release produces an identical copy. Substitute a compatible edited model to make a change.

The verifier compares all 31 files with their VPW originals. It accounts for Vader’s outfit swap, byte order, sector padding and compressed data. A report of an overlap between `f064` and `64-309` identifies an older build. Apply the current patch to the original port before editing.

## Recreate specific conversions

```sh
python giant.py original.z64 tour.z64 giant-files
python aki.py tour.z64 tour-files
python aki.py vpw64.z64 strike-files
```

The converters verify the exact input revisions. Use big-endian `.z64` files.

| Input | SHA-256 |
| --- | --- |
| WCW vs the World 64 | `b6bc1c0c17ca66e18f3214e9189f4fb40ce3b3341852d34dc1a226a746d29f93` |
| WCW vs. nWo World Tour (USA, revision 1) | `3711c8838b18374d1c7be0192ad824082d33978f00b886d145bc55a782325d4d` |
| Virtual Pro Wrestling 64 | `8b92d3c0c7a5c8a5fedd7b5fdede896eaf277e84af00d1e2b4995d1e9f9a0673` |

- The Giant’s outputs use WCW file IDs. Files 190 and 220 contain textures. Files 370, 400, 430 and 460 contain the two player models for each outfit. Import each with `wcw.py replace`.
- A pose key contains 114 big-endian signed 16-bit values. The first 57 are XYZ rotations for 19 parts, followed by 57 XYZ translations. One turn is 4096 units. Strike filenames include the VPW64 animation ID and tick count.
- The four taunts are WCW delta streams for Luger, Flair, Regal and The Giant. The button sheet holds a 32-byte RGBA5551 palette followed by eight 96-byte CI4 cells in A, B, C-Up, Z order at two sizes. These conversions require the corresponding game code to play or draw them. They are intermediate files for modders.

## Import limits

Replacements must match the original unpacked size. The archive importer keeps both DragonFS references synchronized and checks the decompressed result. If necessary it can append a larger compressed file within the 64 MiB limit. On a full ROM, the new data must fit its existing packed space. The extra-file importer also checks for overlapping records. Neither tool reclaims unknown gaps.

These scripts reproduce selected parts of the project. They do not build the entire hack. Matching file sizes alone cannot guarantee that a different model, animation or move bank will work with the game’s existing code. Test edited files on a separate copy.
