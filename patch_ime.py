#!/usr/bin/env python3
"""Skip the IME check that makes DATE A LIVE: Rio Reincarnation (Steam v1.00.02) fail under Wine
with "winmain.cpp 651 WinMain SendMessage() error".

Usage: python3 patch_ime.py "/path/to/DATE A LIVE RIO-REINCARNATION.exe"
A backup is written next to the exe as *.orig. Run again with --restore to undo."""
import shutil, sys, os

OFFSET = 0xC096E
ORIGINAL = bytes.fromhex('0f8550020000')   # jne <error path>
PATCHED  = bytes.fromhex('909090909090')   # nop x6

def main():
    args = [a for a in sys.argv[1:] if not a.startswith('--')]
    if len(args) != 1:
        sys.exit(__doc__)
    exe = args[0]; backup = exe + '.orig'
    if '--restore' in sys.argv:
        shutil.copy2(backup, exe); print('Restored original from', backup); return
    with open(exe, 'rb') as f:
        data = bytearray(f.read())
    cur = bytes(data[OFFSET:OFFSET + 6])
    if cur == PATCHED:
        print('Already patched.'); return
    if cur != ORIGINAL:
        sys.exit(f'Unexpected bytes {cur.hex()} at {OFFSET:#x}: different game version, not patching.')
    if not os.path.exists(backup):
        shutil.copy2(exe, backup)
    data[OFFSET:OFFSET + 6] = PATCHED
    with open(exe, 'wb') as f:
        f.write(data)
    print('Patched. Backup:', backup)

if __name__ == '__main__':
    main()
