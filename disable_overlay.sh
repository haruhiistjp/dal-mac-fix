#!/bin/bash
# Disable the Steam overlay DLL for DATE A LIVE: Rio Reincarnation only (fixes black screen / hang).
# Set WINEPREFIX and, if needed, WINE to your wine binary before running.
WINE="${WINE:-wine}"
"$WINE" reg add 'HKCU\Software\Wine\AppDefaults\DATE A LIVE RIO-REINCARNATION.exe\DllOverrides' \
  /v gameoverlayrenderer /t REG_SZ /d '' /f
# Undo:
# "$WINE" reg delete 'HKCU\Software\Wine\AppDefaults\DATE A LIVE RIO-REINCARNATION.exe\DllOverrides' /v gameoverlayrenderer /f
