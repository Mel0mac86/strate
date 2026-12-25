#!/bin/bash
# Compila mql4/B_ZONA_RUMORE.mq4 nell'emulatore, lo confronta con il backtest e calcola le metriche in B_ZONA_RUMORE.md (circa un minuto).
# Uso: bash test_ea/esegui_zona.sh <cartella_dati> <cartella_lavoro>
set -e
DATI=$(realpath "$1"); mkdir -p "$2"; W=$(realpath "$2"); REPO=$(cd "$(dirname "$0")/.." && pwd)
python3 "$REPO/test_ea/prepara_zona.py" "$DATI" "$REPO" "$W"
rm -f "$W/emu"
g++ -std=c++20 -O3 -DEA_ZONA -Wall -Wextra -Wno-unused-parameter -Wno-misleading-indentation -I"$W" "$REPO/test_ea/emulatore.cpp" -o "$W/emu"
# colonne: cartella, capitale, spread, scenario, impostazioni. Il conto da 100.000 senza spread serve a confrontare i segnali
xargs -P 4 -L 1 sh -c '"$0" "$1$2" "$3" 1 "$4" "$5" veloce=1 $6 $7 $8 $9' "$W/emu" "$W" <<'L'
/ 100000 0 base inizio=2021.12.11 rsi=0.5 zona=1
/ 100000 0 riavvii inizio=2021.12.11 rsi=0.5 zona=1
/ 100000 0 occupato inizio=2021.12.11 rsi=0.5 zona=1
/ue 100000 0 ue inizio=2021.12.11 rsi=0.5 zona=1 ue=1
/ 100000 0 senza inizio=2021.12.11 rsi=0.5 zona=1 media=0
/ 50 1 senza_5 inizio=2021.12.11 media=0
/ 50 1 senza_3 inizio=2023.12.11 media=0
/ 50 1 senza_1 inizio=2025.12.11 media=0
/ 50 1 m50_5 inizio=2021.12.11
/ 50 1 m50_3 inizio=2023.12.11
/ 50 1 m50_1 inizio=2025.12.11
/ 50 1 stop_5 inizio=2021.12.11 stopz=2 stopb=5
/ 50 1 s50_3 inizio=2023.12.11 lista=simboli_std.csv
/ 50 1 senza_s50_3 inizio=2023.12.11 lista=simboli_std.csv media=0
/ 10000 1 g10_5 inizio=2021.12.11
/ 10000 1 senza_g10_5 inizio=2021.12.11 media=0
/ 10000 1 g10_1 inizio=2025.12.11
/ 10000 1 senza_g10_1 inizio=2025.12.11 media=0
/ 1000 1 s1000_3 inizio=2023.12.11 lista=simboli_std.csv
/ 1000 1 s1000_1 inizio=2025.12.11 lista=simboli_std.csv
/ 50 1 vivo inizio=2026.10.01 offset=6
L
cp "$W/ue/trade_ue.csv" "$W/"
python3 "$REPO/test_ea/confronta_zona.py" "$DATI" "$REPO" "$W" base riavvii occupato ue senza | tee "$W/confronto.txt"
python3 "$REPO/scripts/report_zona.py" "$DATI" "$REPO" "$W" > /dev/null
