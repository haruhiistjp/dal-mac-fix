# How the fixes were found

Investigation notes for DATE A LIVE: Rio Reincarnation (Steam v1.00.02) on an M1 Mac under
Gcenx Wine Stable 11.0 (WoW64, Rosetta 2) with DXVK-macOS 1.10.3 + MoltenVK 1.4.1.
Done with Claude Code (Anthropic's AI coding assistant) from the terminal.

## 1. "WinMain SendMessage() error" (winmain.cpp line 651)

- Disassembling `WinMain` (image base 0x400000) shows, right after `CreateWindowExA`:
  `ImmGetDefaultIMEWnd(hwnd)` → `SendMessageA(imeWnd, WM_IME_CONTROL (0x283), IMC_CLOSESTATUSWINDOW (0x21), 0)`
  → if the result is non-zero, jump to the error box.
- Wine's IME UI window procedure stubs `WM_IME_CONTROL` and returns non-zero, so the game always aborts.
- On Windows the call only hides the IME status window, so skipping the check is harmless.
- Fix: NOP the `jne` at file offset `0xC096E` (`0F 85 50 02 00 00` → six `90`). See `patch_ime.py`.

## 2. Black window, ~100% CPU, no data files opened

What was ruled out:
- Window focus: `WM_ACTIVATEAPP` / `WM_SETFOCUS` arrive normally.
- Start-up race: the game's three helper threads bump a non-atomic counter that must reach 3;
  reading process memory showed it at 3.
- Thread suspend cost: every `SuspendThread` call in the exe is a thread suspending itself once at start-up.
- Limiting to one CPU (`WINE_CPU_TOPOLOGY=1:0`): no change.

What found it:
- A relay trace limited to thread/sync calls (`RelayInclude` with kernel32 `Sleep`, `SetThreadPriority`,
  `WaitForSingleObject`, `SuspendThread`, `ResumeThread`, `CreateFile*`...) plus `+tid`.
- The game's init thread (entry 0x4c2860) was looping in `WaitForSingleObject(..., 1000)` with return
  addresses inside `gameoverlayrenderer.dll`, i.e. stuck in the Steam overlay's hook, never returning to
  the game. A 1 ms scheduler thread kept polling (`Sleep(1)` + `SetThreadPriority`), which is normal.
- Running with `WINEDLLOVERRIDES=gameoverlayrenderer=d` immediately loaded the `.pck` files and played the intro.
- Fix: per-app DLL override, see `disable_overlay.sh`.

Debugging tips for this setup:
- When launching the exe directly for tracing, put `steam_appid.txt` (`1047440`) next to it so
  `SteamAPI_RestartAppIfNecessary` doesn't relaunch through Steam (and drop your `WINEDEBUG`). Remove it afterwards.
- `winedbg` attaching to 32-bit WoW64 processes on macOS was unreliable; `ReadProcessMemory` from a small
  helper exe worked fine.
- Kill Wine processes with `wine taskkill /f /im`, not `kill`/`pkill` from macOS: that crashed `wineserver` twice.

## 3. Japanese text reader

- Source file names in the exe (`cevtmes.cpp`, `cbacklog.cpp`) led to the message-event code.
- At 0x468295–0x4683be the game copies the script line (UTF-8) into a stack buffer, turns `\n` into
  newlines and drops ruby readings from `[base*reading]` markup, then `sprintf("%s")` into the global
  buffer at `0x5c528e`. The 128-byte buffer just before it (`0x5c520e`) appears to be the speaker name.
- `reader/dal_textread.exe` polls those buffers with `ReadProcessMemory` every 150 ms; `reader/server.py`
  pushes new lines to a browser page via Server-Sent Events for Yomitan lookups.
