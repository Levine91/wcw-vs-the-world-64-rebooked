# WCW vs. the World 64: Rebooked

<p>
  <img src="screenshots/roster.png" alt="Tiger Mask and André the Giant on the expanded roster" width="32%">
  <img src="screenshots/choke-slam.png" alt="The Giant lifting his opponent for a Choke Slam" width="32%">
  <img src="screenshots/andre-vs-taue.png" alt="André the Giant versus Akira Taue in Exhibition" width="32%">
</p>
<p>
  <img src="screenshots/giant-attires.png" alt="Front and back views of The Giant’s black and blue singlets" width="32%">
  <img src="screenshots/belt-name.png" alt="Naming the WCW World Television championship belt" width="32%">
  <img src="screenshots/select-mode.png" alt="Select Mode with Options below Double Title Match" width="32%">
</p>
<p>
  <img src="screenshots/lock-up.png" alt="Two wrestlers in a strong grapple lock-up" width="32%">
  <img src="screenshots/giant-taunt.png" alt="The Giant raising his hand to taunt Jushin Liger" width="32%">
  <img src="screenshots/crouch-guard.png" alt="Jushin Liger in crouch guard facing Sting" width="32%">
</p>

**Rebooked** is a fan-made ROM hack by [@Levine91](https://github.com/Levine91) for the Nintendo 64 port of *WCW vs. the World*. Lock up before choosing a move, wait on the top rope for the right moment to dive, or put two championships on the line in one match.

[How to patch](#how-to-patch) · [Enhancements](#enhancements) · [Bug fixes & updates](#bug-fixes--updates) · [Notes](#notes) · [Strike stats](#added-crouch-guard-strikes--their-stats) · [Controls](#controls) · [Checksums](docs/CHECKSUMS.md) · [Modding tools](tools/README.md)

## Choose your edition

**Normal Progression** lets you earn the bonus wrestlers and leagues. **All Unlocked** gives you all 65 wrestlers in Exhibition and the bonus leagues immediately. Gameplay is the same in both editions.

## How to patch

Check the CRC32 of your unmodified N64 port and choose **one patch** from the matching row. Both supported ROMs are 64,110,592 bytes. No ROMs are included.

| Your source ROM | CRC32 | Normal Progression | All Unlocked |
| --- | --- | --- | --- |
| `WCW vs the World 64.z64` | `A6FFA7A0` | [BPS](patches/WCW-vs-the-World-64-Rebooked-From-Original-Normal-Progression.bps?raw=true) · [xDelta](patches/WCW-vs-the-World-64-Rebooked-From-Original-Normal-Progression.xdelta?raw=true) | [BPS](patches/WCW-vs-the-World-64-Rebooked-From-Original-All-Unlocked.bps?raw=true) · [xDelta](patches/WCW-vs-the-World-64-Rebooked-From-Original-All-Unlocked.xdelta?raw=true) |
| `WCW vs the World 64 (v1.1).z64` | `4834CB06` | [BPS](patches/WCW-vs-the-World-64-Rebooked-From-v1.1-Normal-Progression.bps?raw=true) · [xDelta](patches/WCW-vs-the-World-64-Rebooked-From-v1.1-Normal-Progression.xdelta?raw=true) | [BPS](patches/WCW-vs-the-World-64-Rebooked-From-v1.1-All-Unlocked.bps?raw=true) · [xDelta](patches/WCW-vs-the-World-64-Rebooked-From-v1.1-All-Unlocked.xdelta?raw=true) |

1. Download either BPS or xDelta for your edition. If GitHub opens a file page, choose **Download raw file**.
2. For BPS, choose **Apply Patch** in Floating IPS. For xDelta, use an xdelta3-compatible patcher.
3. Select the patch and the matching unmodified ROM. Save the result under a new `.z64` filename.
4. Check the [output checksum](docs/CHECKSUMS.md), then start the new ROM. If prompted for a save type, choose **256 Kbit SRAM**.

**Both source versions produce the same 64 MiB Rebooked ROM for a given edition.** The `From-v1.1` patches accept v1.1 as input. To change editions or update, start again with a clean source. Never stack patches. Back up existing saves.

## ENHANCEMENTS

- Updated the controls to match the later N64 AKI games.
- Implemented autosave and autoload using cartridge SRAM. The game saves changes to Options, League Challenge clears and championship records.
- Added Rumble Pak support, backported from *World Tour*. Landed strikes give the attacker a short pulse.
- Backported the idle lock-up animation from *World Tour*.
- Backported the lock-up and breakaway animations, timing and routines from *World Tour*. You have five seconds to choose a move. Tap **A** again without a direction for the default weak, medium or strong grapple.
- Added top-rope idling. Your wrestler waits on the turnbuckle until you press **B** to dive.
- Climb the turnbuckle at any time, regardless of your opponent’s position.
- Exit the ring at any time, even while your opponent is still inside.
- Save two title belts in a single SRAM slot and play **Double Title Match** without Controller Paks. Each player picks a different belt from the active slot.
- Backported the *World Tour* taunts for Lex Luger, Ric Flair, Steven Regal and The Giant.
- Backported the crouch-guard animation, timing and routines from *World Tour*. Your wrestler keeps their head up and turns to follow the opponent.
- Backported all 10 unique crouch-guard strike animations from *World Tour* and *Virtual Pro Wrestling 64* (VPW64).
- Added a crouch-guard strike to every wrestler’s moveset. Wrestlers who appear in VPW64 or *World Tour* use the same strike they used in those games.
- Choosing **End** below **Rematch** now returns you directly to **Select Mode**, skipping the intro videos and title screen.
- Removed the **Game Start / Options** menu. Pressing **Start** on the title screen takes you straight to **Select Mode**. **Options** now appears below **Double Title Match**.
- Ported the Ken Shamrock and Terry Funk portraits from *Virtual Pro Wrestling* on PS1 (VPW PS1). They replace the “Sherlock” and “Major Tom” portraits.
- Ported Akira Taue, Minoru Suzuki, Vader and Volk Han back into the game from VPW PS1, including their models, textures and portraits. WCW already had their movesets, assigned to Lex Luger, Dean Malenko, Dynamite Kid and Steven Regal, respectively.
- Overhauled The Giant’s model using Sabu’s head shape and The Giant’s *World Tour* face and hair textures and palette. His default attire is a black one-strap singlet with black boots. His blue alternate attire also has black boots.
- Ported André the Giant’s portrait from VPW PS1 and added André as a new unlockable wrestler. He uses the models and moveset previously assigned to The Giant, bringing the roster to **65 wrestlers**.

## BUG FIXES & UPDATES

- Fixed slowdown when using Great Muta, Koshinaka, Kitao, Hashimoto and Tiger Mask. This affected both attires for Muta and Koshinaka, the standard attire for Kitao and Hashimoto, and Tiger Mask’s alternate attire.
- Fixed the pre-match graphic and results screen so they show the updated names of the non-WCW wrestlers. The five added wrestlers now use the same lettering as the rest of the roster.
- Fixed an issue that corrupted the roster tile after either player selected a wrestler.
- Corrected the font, outline and text width on the roster tiles.
- Corrected the font, color and layout of the names on the wrestler profiles.
- Corrected **ANJYO** to **ANJO**. Changed **HAKUSHI** to **SHINZAKI** on the roster tile and **JINSEI SHINZAKI** on the profile.
- Fixed the cut-off “r” at the end of the **Select Wrestler** graphic.
- Fixed the model corruption when selecting Sting’s alternate attire for a match.
- Restored Volk Han’s alternate model for Player 1. The results graphics had overwritten part of the model.
- Fixed the menu music so it loops when a track ends.
- Changed every reference to **Memory Card** to **SRAM**.
- Changed **End Pause** to **Resume** and **Skip Match** to **End Match** on the pause menu.
- Updated the title belt names and the name-entry keyboard to use the roster tile font for easier reading.
- Increased the title belt name limit from **10 to 20 characters**, including spaces.
- Replaced the PS1 and generic button icons with N64 button icons backported from *World Tour*.
- Dean Malenko now uses the same wrist-rubbing taunt as Kawada, Goto and Tenryu.
- Restored Dynamite Kid’s VPW PS1 moveset.
- Swapped the Choke Slam and Power Bomb in The Giant’s moveset. The Power Bomb is now his **Strong Grapple Up** move and the Choke Slam is his **Special**.
- Updated the damage stats for The Giant’s two moves. These changes apply only to The Giant.

| Move | Assignment | Basic damage | Body damage |
| --- | --- | --- | --- |
| Choke Slam | Special | 30 Shoulder | 5 Waist |
| Power Bomb | Strong Grapple Up | 24 Waist | 4 Shoulder |

- Fixed the lingering portraits and ring outlines when ending a match.
- Fixed the **Options** help box so it covers the highlight without shifting the menu.
- Fixed roster navigation so each column scrolls through all available wrestlers and pressing Left or Right follows the visible row.
- Fixed running grapples so tapping **A** as an opponent runs toward you triggers the running counter.

## NOTES

- Akira Taue, Minoru Suzuki, Volk Han and Vader are unlocked by default in both editions.
- Akira Taue is above Akira Maeda. Press **Up** from **MAEDA**.
- Minoru Suzuki is above Yoji Anjo. Press **Up** from **ANJO**.
- Volk Han is above Shiro Koshinaka. Press **Up** from **KOSHINAKA**.
- Vader is above Kazuo Yamazaki. Press **Up** from **YAMAZAKI**.
- André the Giant is above The Giant. Once unlocked, press **Up** from **GIANT**.
- In Normal Progression, André unlocks after you clear **both** the Super Junior League Challenge and the Super Heavy League Challenge.
- All 65 wrestlers have alternate attires. Press **Start** when selecting a wrestler to use the alternate attire, or **A** for the standard attire.
- Every wrestler had an unused move slot (26) and animation slot (47). Those slots now hold the crouch-guard strikes.
- Three wrestlers don’t appear in VPW64 or *World Tour*. Jeff Jarrett gets the Right-Arm Clothesline, Karl Gotch gets the Body Tackle and Sabu gets Rolling Wheel Kick 1.
- Crouch-guard strikes use the damage stats of the closest existing moves. Both sweeps use the Scissors Trip’s stats.

## ADDED CROUCH-GUARD STRIKES & THEIR STATS

| Strike | Basic damage | Body damage |
| --- | --- | --- |
| Body Tackle | 12 Arm | 3 Head |
| Rising Clothesline | 15 Arm | 3 Head |
| Leg Sweep | 10 Leg | 1 Leg |
| Jumping Wheel Kick | 15 Leg | 3 Head |
| Side Sweep | 10 Leg | 1 Leg |
| Three-point Stance Charge | 6 Shoulder | 2 Waist |
| High Flipping Dropkick | 8 Leg | 2 Head |
| Right-Arm Clothesline | 12 Arm | 3 Head |
| Rolling Wheel Kick 1 | 6 Leg | 2 Waist |
| Rolling Wheel Kick 2 | 6 Leg | 2 Waist |

[See which strike each wrestler uses and where its damage stats come from](docs/STRIKES.md)

## CONTROLS

### IN MATCH

| N64 button | Action |
| --- | --- |
| D-pad | Move your wrestler |
| Analog stick | Taunt outside a lock-up |
| A (tap or hold) | Start a grapple tie-up or perform a ground grapple |
| Tap A, then tap A again | Default weak or medium grapple, depending on the initial range |
| Hold A for about half a second and release, then tap A | Default strong grapple |
| D-pad + A during a tie-up | Choose a directional move at the same grapple strength |
| A to lock up, then flick the analog stick | Special move while the Spirit icon is flashing |
| B | Strike or dive from the top turnbuckle |
| Z | Leapfrog or drop down |
| C-Up | Hold outward at the ropes to exit or toward the ring from the apron to enter |
| C-Left | Unused |
| C-Right | Unused |
| L | Evade |
| R | Guard, block or pick up a downed opponent |
| Hold R while getting up, then press A or B | Strike from crouch guard |
| Start | Pause |
| C-Down | Run or pin |
| D-pad diagonally toward the post + C-Down | Climb the turnbuckle |
| A to lock up, then C-Down | Irish whip in the direction your opponent is facing |
| A to lock up, then D-pad + C-Down | Aim an Irish whip |

### IN MENUS

| N64 button | Action |
| --- | --- |
| D-pad | Change selection |
| A | Confirm selection |
| B | Cancel or return to the previous menu |
| Z | Show help or view a wrestler’s profile |

See the [player guide](docs/PLAYERS.md) for more on grapples, crouch guard, turnbuckles, SRAM slots and Double Title Match.

## Project notes

Rebooked builds on *WCW vs. the World 64*. The roster and animation changes draw from *Virtual Pro Wrestling* on PlayStation, *Virtual Pro Wrestling 64* and *WCW vs. nWo: World Tour*. This is an unofficial fan project.

Tested in Ares, Gopher64, and Real Hardware. If something goes wrong, open a bug report with the edition, emulator or hardware, wrestlers, attires and steps to reproduce it. Please leave ROMs and save files out of reports.

## Modding tools

The [Python scripts and examples](tools/README.md) cover the port’s 461 embedded files, portrait and texture swaps, the five added wrestlers, The Giant’s model edits, and animation conversions from *World Tour* and *VPW64*. The guide walks through importing Ken Shamrock’s PS1 portrait into a copy of the N64 port. You can play Rebooked without installing these tools.
