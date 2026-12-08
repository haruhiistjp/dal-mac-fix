# DATE A LIVE: Rio Reincarnation on Apple Silicon Macs (Wine)

Fixes for running the Steam version (v1.00.02, app 1047440) through Windows Steam under Wine on macOS,
plus an optional Japanese text reader for dictionary lookups.

Diagnosed and fixed with **Claude Code**, Anthropic's AI coding assistant, working in the terminal:
it traced the game under Wine, disassembled the executable to find both causes and tested the fixes.

Tested on: M1, macOS 26.2, Gcenx Wine Stable 11.0 (WoW64), DXVK-macOS 1.10.3 + MoltenVK 1.4.1.
No game files are included or redistributed. Detailed notes: [docs/investigation.md](docs/investigation.md).

## Problem 1: black window, high CPU, nothing loads

The Steam in-game overlay (`gameoverlayrenderer.dll`) blocks the game's initialisation thread forever.
Disable it for this game only:

```sh
WINEPREFIX=/path/to/prefix ./disable_overlay.sh
```

(Unchecking "Enable the Steam Overlay while in-game" in the game's Steam properties may work too.)

## Problem 2: `winmain.cpp 651 WinMain SendMessage() error`

At startup the game sends `WM_IME_CONTROL` / `IMC_CLOSESTATUSWINDOW` to the default IME window and
aborts on a non-zero result. Wine stubs this message, so the check fails. The patch removes the
6-byte conditional jump to the error path (file offset `0xC096E`, `0F 85 50 02 00 00` → `90 ×6`):

```sh
python3 patch_ime.py "/path/to/DATE A LIVE RIO-REINCARNATION.exe"
python3 patch_ime.py --restore "/path/to/DATE A LIVE RIO-REINCARNATION.exe"   # undo
```

The script refuses to patch if the bytes differ (other game version). Steam's "Verify integrity" also undoes it.

## Optional: Japanese text reader

`reader/` shows each dialogue line in a browser page so you can look words up with
[Yomitan](https://github.com/yomidevs/yomitan). It only *reads* the game's memory: the current
line (UTF-8, furigana markup already stripped) lives at `0x5c528e`, the speaker name at `0x5c520e`.

1. Build the reader (any i686 Windows C compiler), e.g.
   `zig cc -target x86-windows-gnu -O2 reader/dal_textread.c -o reader/dal_textread.exe`
2. Start the game (Japanese text), then `WINE=/path/to/wine WINEPREFIX=/path/to/prefix python3 reader/server.py`
3. Open http://127.0.0.1:6678/ and hover words with Yomitan (Shift + hover).

Movies and menus are not captured, only the message box.

## Tips

- Close hung Wine games with `wine taskkill /f /im <game>.exe`; killing them from macOS crashed `wineserver` for us.
- A game stuck on a black screen at high CPU under Wine? Try disabling the Steam overlay for it first.
