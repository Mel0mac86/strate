#!/bin/bash
# Compila l'EA nell'emulatore e lo confronta con il backtest in 6 scenari (circa 1 minuto).
# Uso: bash test_ea/esegui.sh <cartella_dati> <cartella_lavoro>
set -e
DATI=$(realpath "$1"); mkdir -p "$2"; W=$(realpath "$2"); REPO=$(cd "$(dirname "$0")/.." && pwd)
python3 "$REPO/test_ea/prepara.py" "$DATI" "$REPO" "$W"
g++ -std=c++20 -O2 -Wall -Wextra -Wno-unused-parameter -Wno-misleading-indentation -I"$W" "$REPO/test_ea/emulatore.cpp" -o "$W/emulatore"
printf '%s\n' base orb2 riavvii occupato tardi stoplevel | xargs -P 4 -I{} sh -c '"$0" "$1" 50 4 0 {} && python3 "$2/test_ea/confronta.py" "$3" "$2" "$1" {} > "$1/confronto_{}.txt"' "$W/emulatore" "$W" "$REPO" "$DATI"
cat "$W"/confronto_*.txt
