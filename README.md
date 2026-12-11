# Ashes to Ashes: Feeding the Fires of War (1996) — compatibility patches

<p align="center">
  <a href="https://github.com/Cha0smagick/Ashes-to-Ashes-eternal-project/stargazers"><img alt="stars" src="https://img.shields.io/github/stars/Cha0smagick/Ashes-to-Ashes-eternal-project?style=for-the-badge&logo=github&color=yellow"></a>
  <a href="https://github.com/Cha0smagick/Ashes-to-Ashes-eternal-project/forks"><img alt="forks" src="https://img.shields.io/github/forks/Cha0smagick/Ashes-to-Ashes-eternal-project?style=for-the-badge&logo=git&color=blue"></a>
  <a href="https://github.com/Cha0smagick/Ashes-to-Ashes-eternal-project/issues"><img alt="issues" src="https://img.shields.io/github/issues/Cha0smagick/Ashes-to-Ashes-eternal-project?style=for-the-badge&color=orange"></a>
  <a href="https://github.com/Cha0smagick/Ashes-to-Ashes-eternal-project/commits/main"><img alt="last commit" src="https://img.shields.io/github/last-commit/Cha0smagick/Ashes-to-Ashes-eternal-project?style=for-the-badge&color=green"></a>
  <a href="LICENSE"><img alt="license" src="https://img.shields.io/github/license/Cha0smagick/Ashes-to-Ashes-eternal-project?style=for-the-badge&color=green"></a>
</p>

<p align="center">
  <img alt="platform" src="https://img.shields.io/badge/platform-Windows%2010%20%7C%2011-0078D4?style=for-the-badge&logo=windows&logoColor=white">
  <img alt="status" src="https://img.shields.io/badge/status-playable-brightgreen?style=for-the-badge">
  <img alt="game" src="https://img.shields.io/badge/game-1996%20Corel%20%2F%20Deep%20River-8B4513?style=for-the-badge">
  <img alt="engine" src="https://img.shields.io/badge/engine-Fastgraph%201.02%20%2B%20DirectDraw-purple?style=for-the-badge">
  <img alt="dll wrapper" src="https://img.shields.io/badge/DDrawCompat-0.7.2%20(borderless)-ff8c00?style=for-the-badge">
</p>

<p align="center">
  <img alt="top language" src="https://img.shields.io/github/languages/top/Cha0smagick/Ashes-to-Ashes-eternal-project?style=for-the-badge&logo=python&logoColor=white">
  <img alt="languages" src="https://img.shields.io/github/languages/count/Cha0smagick/Ashes-to-Ashes-eternal-project?style=for-the-badge&color=blueviolet">
  <img alt="python" src="https://img.shields.io/badge/Python-3.x-3776AB?style=for-the-badge&logo=python&logoColor=white">
  <img alt="batch" src="https://img.shields.io/badge/launcher-.bat-4D4D4D?style=for-the-badge&logo=windowsterminal&logoColor=white">
  <img alt="patches" src="https://img.shields.io/badge/patches-3%20(anti--crash%2C%20mouse%2C%20ISO)-red?style=for-the-badge">
</p>

Corel / Deep River Publishing (engine *Fastgraph 1.02* on DirectDraw).

This repository contains **only the patches**, not the game. You need your own copy of
the CD (`ASHES.mdf` + `ASHES.mds`) or of the installed game.

Verified on 11 Dec 2026 on Windows 10 19045: the launcher mounts the image and the game
reaches the title screen in a borderless window.

## Getting the game

The original CD image is on the Internet Archive:

- Item page: <https://archive.org/details/ashes-to-ashes-feeding-the-fires-of-war-1996-corel-cd>
- Direct download: <https://archive.org/download/ashes-to-ashes-feeding-the-fires-of-war-1996-corel-cd/Ashes.to.Ashes.Feeding.The.Fires.Of.War.1996.Corel.CD.7z>

Extract the `.7z`: it holds the `ASHES.mdf` / `ASHES.mds` pair (a 2448-byte-sector dump)
plus the CD scans. The `.mdf` is what `rebuild_iso.py` needs.

## How to play

1. Install or extract the game into a folder: `ASHES.EXE`, `ASHES.CRS`, `ASHES.GID`,
   `ASHES.HLP`, `ASHES.DAT`, `ASHLOGO.PCX`, `INTRO.PCX`, `TITLE.PCX`, the `ASHES\`
   folder, etc.
2. Copy **all of this repository** on top of it: `ddraw.dll`, `DDrawCompat.ini`,
   `Play Ashes.bat`.
3. Build the CD image from your original and leave `ashes_correct.iso` in the **parent
   folder** of the game folder:

   ```bat
   python patches\rebuild_iso.py path\to\CD\ASHES.mdf ashes_correct.iso
   ```

4. Patch the executable (it creates `ASHES.EXE.orig` as a backup):

   ```bat
   python patches\apply_patches.py "game_folder\ASHES.EXE"
   ```

5. Double-click **`Play Ashes.bat`**.

The launcher mounts `..\ashes_correct.iso` as a virtual CD drive (no admin rights
needed) unless a volume labelled `ASHES` is already mounted, then starts `ASHES.EXE`.
`ddraw.dll` makes the game run borderless fullscreen on its own.

## What was broken on modern Windows

Three barriers prevented it from running:

1. **CD extraction was broken.** `ASHES.mdf` uses **2448-byte sectors** (2352 bytes of
   Mode 1 data + 96 bytes of subchannel) and the 2048 useful bytes start at **+16** of
   each sector. Tools that assume 2048 or 2352 produce a corrupt ISO (garbage in file
   names). `patches/rebuild_iso.py` extracts them correctly and checks that the volume
   label reads `ASHES`.

2. **CD-ROM check.** The game enumerates drives (`GetLogicalDriveStrings` +
   `GetDriveType`) and requires the disc. Without it: *"Please insert the Ashes to Ashes
   CD-ROM into your CD Drive."* The launcher mounts the ISO and satisfies it.

3. **`DirectDraw init failed` and a hang from `INT 1Ah`.**
   - Legacy DirectDraw does not initialise on Win10/11 → **DDrawCompat 0.7.2**
     (`ddraw.dll`) is shipped next to the executable, with `DDrawCompat.ini` pinning
     `FullscreenMode = borderless` (verified: the wrapper reports it as loaded from the
     directory config). Without the `.ini` the same mode is the built-in default, but a
     global `DDrawCompat.ini` on the machine would override it.
   - The game times its pauses by reading the BIOS clock with `INT 1Ah`; on any Windows
     NT that is an *Access Violation 0xC0000005* at `ASHES.EXE+0x186E0`. All **4
     occurrences** of `CD 1A` are replaced with `42 90` (`inc edx; nop`), so the wait
     loop finishes without touching the BIOS while the tick counter still advances.

Additionally, the game offers no way to invert the vertical mouse axis (its *Configure
Controls* dialog only handles sensitivity and buttons) and vertical look came out
inverted: the delta is inverted in the function that captures it, gameplay only (the
menus use the system cursor).

## Patches: exact offsets

`ASHES.EXE` v3.3.0.0, file offsets:

| Patch | Offset | Before | After |
|---|---|---|---|
| Anti-crash (×4) | `0x17AE0`, `0x17AEF`, `0x189A1`, `0x189AE` | `CD 1A` | `42 90` |
| Mouse Y | `0x11DE` (10 bytes) | `8B 4C 24 00 2B 0D A8 50 43 00` | `8B 0D A8 50 43 00 2B 4C 24 00` |

SHA-256:

| State | SHA-256 |
|---|---|
| Original | `7ab47ab88f292cd7f73782594484b02211f8281a56918d4a48b23a4bd4f672ab` |
| Anti-crash only | `ce523ea37096591fb2107887ea1702206eb4478f03bff0401f77157983f1ab6f` |
| Anti-crash + mouse | `35ed93ec01189d724ecc54901b12444ef0a971f032d4d05105e0c4f03a99d9f5` |

The script refuses to touch an executable whose SHA-256 is neither the original nor one
of the two patched states.

## Files

| File | What it is |
|---|---|
| `patches/apply_patches.py` | Applies (or reverts with `--restore`) the patches. `--no-mouse` skips the mouse one. |
| `patches/rebuild_iso.py` | Rebuilds `ashes_correct.iso` from `ASHES.mdf`. |
| `ddraw.dll` | DDrawCompat 0.7.2 (DirectDraw → D3D9/11 wrapper). 0BSD licence. |
| `DDrawCompat.ini` | Pins `FullscreenMode = borderless` and the desktop resolution / game aspect, next to `ASHES.EXE`. |
| `Play Ashes.bat` | Launcher: mounts the ISO and starts the game. |

## Known limitations

- **Pacing of internal pauses.** The patch turns BIOS waits into near-instant ones. The
  main loop uses `timeGetTime`, so game speed should not change; only fixed transitions
  and waits are shortened. If some animation runs too fast, the correct replacement is a
  real wait based on `timeGetTime`.
- **Depends on the mounted ISO** to pass the CD check. A true no-CD patch (bypassing
  drive detection) is still pending.
- The patches are specific to **this** version of `ASHES.EXE`.
- If what is inverted is the **horizontal** turn, the X axis is inverted the same way at
  `0x1DD6` (it uses `[0x4350a4]`).

## Technical notes

- PE32, GUI subsystem, 32-bit: runs on Win10/11 x64 through WOW64 (no otvdm needed).
- Requires **256 colours**; DDrawCompat emulates P8 surfaces on a 32-bit desktop.
- Game data (`ASHES.CRS`, `.FLC` videos, `.MID` music) is local; the CD is only used for
  the presence check.

## Reverting

```bat
python patches\apply_patches.py --restore "game_folder\ASHES.EXE"
```

Then delete `ddraw.dll` from the game folder.
