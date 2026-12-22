# Tabella delle metriche: tutte le regole di gestione del rischio

<!-- avviso-revisione -->
> **Avviso (dicembre 2026):** questo report è superato da [REVISIONE.md](REVISIONE.md). I risultati valgono solo per il 2023–2026, il periodo su cui le strategie sono state scelte: sul 2004–2023 non reggono. I numeri che includono l'ORB sono inoltre troppo ottimisti (quelli corretti sono in `risultati/corretti/`). **Da non usare per operare con soldi veri.**
<!-- /avviso-revisione -->

**Conto:** 50 € iniziali, broker con micro-lotti, costi, swap, lotti minimi e margine ESMA reali. **Periodo:** dall'11/12/2023 al 10/12/2026.

Ci sono 14 regole per decidere quanto rischiare in ogni trade: quelle di [OTTIMIZZAZIONE.md](OTTIMIZZAZIONE.md), [ANTI_MARTINGALA.md](ANTI_MARTINGALA.md) e [MARTINGALA.md](MARTINGALA.md), raccolte qui con le stesse metriche di [METRICHE.md](METRICHE.md).

Le metriche del conto e dei trade sono calcolate sul percorso che parte l'11/12/2023. Le colonne di robustezza ripetono il test da 13 date di partenza (ogni 2 mesi da dicembre 2023 a dicembre 2025) e sull'ultimo anno.

Le tabelle complete, con tutte le 40 metriche, sono in `risultati/tabella_metriche.xlsx` (un foglio per configurazione e livello) e in `risultati/tabella_metriche.csv`.

> Non è una consulenza finanziaria: sono risultati passati di un backtest. Per martingala e anti-martingala, leggi anche il test Monte Carlo in [MARTINGALA.md](MARTINGALA.md): i buoni risultati della martingala in questo periodo dipendono da un ordine dei trade fortunato.

**Come leggere le colonne:**
- **CAGR:** rendimento annuo composto;
- **Max DD:** calo massimo dal picco;
- **Calmar:** CAGR diviso per il calo massimo;
- **Expectancy:** guadagno medio per trade, in % del conto;
- **Rischio eff.:** rischio davvero preso in media, in multipli del rischio standard del livello prudente. Tiene conto del lotto minimo e del margine;
- **Mediano / Peggiore:** rendimento annuo mediano e peggiore fra le 13 date di partenza;
- **In perdita / Chius. forzate:** su quante delle 13 partenze il conto chiude in perdita o subisce la chiusura forzata ESMA;
- **DD peggiore:** il calo massimo peggiore fra le 13 partenze.

## RSI(2) + ORB, walk-forward parametri fissi (consigliata)

### Livello prudente

| Tipo | Regola | Capitale finale | CAGR | Max DD | Sharpe | Sortino | Calmar | Win rate | Profit factor | Expectancy | Trade | Perdite di fila (max) | Rischio eff. | Mediano | Peggiore | In perdita | DD peggiore | Chius. forzate | Ultimo anno |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| Base | **Standard (% fissa del conto)** | 105,16 € | 28,1% | -14,1% | 1,26 | 2,31 | 2,00 | 45,0% | 1,26 | 0,08% | 1034 | 11 | 1,24x | 15,6% | 5,0% | 0/13 | -14,1% | 0/13 | 11,2% |
| Base | Freno: rischio dimezzato se −20% dal massimo | 105,16 € | 28,1% | -14,1% | 1,26 | 2,31 | 2,00 | 45,0% | 1,26 | 0,08% | 1034 | 11 | 1,24x | 15,6% | 5,0% | 0/13 | -14,1% | 0/13 | 11,2% |
| Base | Rischio fisso in € (no reinvestimento) | 69,96 € | 11,9% | -9,2% | 0,95 | 1,84 | 1,29 | 43,5% | 1,20 | 0,04% | 828 | 9 | 1,05x | 11,9% | 6,4% | 0/13 | -11,7% | 0/13 | 11,2% |
| Base | Rischio in € ricalcolato ogni 6 mesi | 78,98 € | 16,5% | -9,1% | 1,16 | 2,21 | 1,82 | 44,2% | 1,24 | 0,06% | 872 | 9 | 1,14x | 14,5% | 5,5% | 0/13 | -11,7% | 0/13 | 10,4% |
| Anti-martingala | Paroli (×2 dopo vincita, max 3 passi) | 193,91 € | 57,2% | -36,4% | 1,16 | 2,09 | 1,57 | 45,7% | 1,20 | 0,11% | 1421 | 10 | 1,94x | 27,8% | -24,5% | 1/13 | -61,4% | 0/13 | -26,7% |
| Anti-martingala | Progressiva (×1,5 dopo vincita, max 3x) | 115,60 € | 32,3% | -40,6% | 0,79 | 1,36 | 0,79 | 45,3% | 1,12 | 0,08% | 1332 | 12 | 1,91x | 33,7% | -10,2% | 2/13 | -56,3% | 0/13 | -4,8% |
| Anti-martingala | Difensiva (×0,5 dopo perdita, min 0,25x) | 61,24 € | 7,0% | -8,5% | 0,70 | 1,28 | 0,82 | 42,1% | 1,22 | 0,05% | 463 | 12 | 0,89x | 8,4% | 3,3% | 0/13 | -9,7% | 0/13 | 10,8% |
| Anti-martingala | Completa (×1,5 / ×0,5) | 87,24 € | 20,4% | -44,3% | 0,61 | 1,00 | 0,46 | 45,2% | 1,29 | 0,13% | 589 | 8 | 1,10x | 20,4% | -24,8% | 3/13 | -59,5% | 0/13 | -2,9% |
| Anti-martingala | Curva del conto (1,5x / 0,5x) | 61,37 € | 7,1% | -33,1% | 0,37 | 0,55 | 0,21 | 44,3% | 1,06 | 0,03% | 891 | 9 | 1,45x | 13,8% | 7,1% | 0/13 | -33,2% | 0/13 | 15,6% |
| Martingala | Classica (×2 dopo perdita, max 8x) | 289,09 € | 79,6% | -39,1% | 1,16 | 2,31 | 2,03 | 46,6% | 1,18 | 0,16% | 1512 | 10 | 3,27x | 35,5% | 14,8% | 0/13 | -46,4% | 0/13 | 35,6% |
| Martingala | Senza limite (×2, solo margine) | 427,06 € | 104,5% | -57,3% | 1,18 | 2,32 | 1,83 | 46,3% | 1,24 | 0,23% | 1446 | 10 | 4,51x | 47,1% | 12,0% | 0/13 | -61,4% | 0/13 | 26,8% |
| Martingala | Morbida (×1,5 dopo perdita, max 3x) | 146,60 € | 43,2% | -26,0% | 1,15 | 2,10 | 1,66 | 45,8% | 1,22 | 0,09% | 1285 | 12 | 2,13x | 10,1% | 2,8% | 0/13 | -32,3% | 0/13 | 4,7% |
| Martingala | D'Alembert (±0,5x, 1x–3x) | 151,76 € | 44,8% | -38,9% | 1,04 | 1,92 | 1,15 | 46,0% | 1,17 | 0,10% | 1412 | 12 | 2,49x | 15,7% | -14,9% | 6/13 | -44,7% | 0/13 | -15,2% |
| Martingala | Sul conto (×2 se −20% dal massimo) | 105,16 € | 28,1% | -14,1% | 1,26 | 2,31 | 2,00 | 45,0% | 1,26 | 0,08% | 1034 | 11 | 1,24x | 15,6% | 5,0% | 0/13 | -14,1% | 0/13 | 11,2% |

### Livello medio

| Tipo | Regola | Capitale finale | CAGR | Max DD | Sharpe | Sortino | Calmar | Win rate | Profit factor | Expectancy | Trade | Perdite di fila (max) | Rischio eff. | Mediano | Peggiore | In perdita | DD peggiore | Chius. forzate | Ultimo anno |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| Base | **Standard (% fissa del conto)** | 182,13 € | 53,9% | -36,3% | 1,06 | 1,90 | 1,49 | 46,4% | 1,15 | 0,10% | 1590 | 12 | 2,28x | 53,9% | -5,3% | 1/13 | -48,3% | 0/13 | 5,6% |
| Base | Freno: rischio dimezzato se −20% dal massimo | 161,85 € | 48,0% | -29,8% | 1,02 | 1,77 | 1,61 | 46,0% | 1,15 | 0,09% | 1517 | 12 | 2,16x | 43,5% | -0,2% | 1/13 | -51,7% | 0/13 | 3,7% |
| Base | Rischio fisso in € (no reinvestimento) | 150,79 € | 44,5% | -17,5% | 1,38 | 2,60 | 2,55 | 45,4% | 1,37 | 0,10% | 1163 | 12 | 1,39x | 45,8% | 33,2% | 0/13 | -19,1% | 0/13 | 35,4% |
| Base | Rischio in € ricalcolato ogni 6 mesi | 157,41 € | 46,6% | -38,4% | 0,98 | 1,70 | 1,21 | 46,2% | 1,14 | 0,09% | 1553 | 12 | 2,21x | 46,6% | 20,7% | 0/13 | -55,3% | 0/13 | 40,2% |
| Anti-martingala | Paroli (×2 dopo vincita, max 3 passi) | 260,15 € | 73,3% | -52,6% | 1,03 | 1,85 | 1,39 | 46,5% | 1,13 | 0,15% | 1594 | 12 | 3,40x | 84,7% | -15,1% | 2/13 | -71,9% | 0/13 | -11,9% |
| Anti-martingala | Progressiva (×1,5 dopo vincita, max 3x) | 119,42 € | 33,7% | -74,8% | 0,73 | 1,26 | 0,45 | 45,9% | 1,07 | 0,11% | 1528 | 12 | 3,36x | 38,2% | -9,9% | 4/13 | -75,2% | 0/13 | -10,0% |
| Anti-martingala | Difensiva (×0,5 dopo perdita, min 0,25x) | 120,27 € | 34,0% | -47,8% | 0,81 | 1,47 | 0,71 | 44,7% | 1,16 | 0,10% | 1157 | 10 | 1,81x | 38,1% | 2,7% | 0/13 | -47,8% | 0/13 | 2,3% |
| Anti-martingala | Completa (×1,5 / ×0,5) | 113,12 € | 31,3% | -51,2% | 0,71 | 1,21 | 0,61 | 45,0% | 1,16 | 0,11% | 1015 | 10 | 1,55x | 23,9% | -41,7% | 2/13 | -77,8% | 1/13 | -5,3% |
| Anti-martingala | Curva del conto (1,5x / 0,5x) | 79,57 € | 16,8% | -38,9% | 0,53 | 0,88 | 0,43 | 45,3% | 1,08 | 0,06% | 1158 | 9 | 2,26x | 16,8% | -8,5% | 2/13 | -51,6% | 0/13 | 2,6% |
| Martingala | Classica (×2 dopo perdita, max 8x) | 1.097,94 € | 180,2% | -56,7% | 1,42 | 2,79 | 3,18 | 46,6% | 1,19 | 0,28% | 1606 | 10 | 5,37x | 119,1% | -23,3% | 1/13 | -68,6% | 0/13 | 113,0% |
| Martingala | Senza limite (×2, solo margine) | 2.308,33 € | 259,1% | -66,0% | 1,55 | 3,17 | 3,92 | 46,6% | 1,28 | 0,36% | 1576 | 10 | 6,12x | 247,9% | -23,1% | 2/13 | -76,0% | 0/13 | 202,1% |
| Martingala | Morbida (×1,5 dopo perdita, max 3x) | 368,98 € | 94,8% | -37,7% | 1,29 | 2,50 | 2,52 | 46,4% | 1,17 | 0,16% | 1612 | 10 | 3,29x | 78,2% | -24,7% | 1/13 | -71,7% | 0/13 | 12,2% |
| Martingala | D'Alembert (±0,5x, 1x–3x) | 346,76 € | 90,8% | -43,4% | 1,23 | 2,30 | 2,09 | 46,4% | 1,14 | 0,16% | 1613 | 10 | 3,84x | 69,5% | -6,8% | 1/13 | -70,3% | 0/13 | 60,9% |
| Martingala | Sul conto (×2 se −20% dal massimo) | 232,71 € | 67,0% | -27,9% | 1,20 | 2,29 | 2,40 | 46,4% | 1,19 | 0,12% | 1593 | 12 | 2,24x | 70,4% | 8,7% | 0/13 | -46,7% | 0/13 | 9,2% |

### Livello aggressivo

| Tipo | Regola | Capitale finale | CAGR | Max DD | Sharpe | Sortino | Calmar | Win rate | Profit factor | Expectancy | Trade | Perdite di fila (max) | Rischio eff. | Mediano | Peggiore | In perdita | DD peggiore | Chius. forzate | Ultimo anno |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| Base | **Standard (% fissa del conto)** | 372,13 € | 95,3% | -48,7% | 1,20 | 2,19 | 1,96 | 46,3% | 1,16 | 0,17% | 1615 | 10 | 3,57x | 92,9% | 25,3% | 0/13 | -70,9% | 0/13 | 65,9% |
| Base | Freno: rischio dimezzato se −20% dal massimo | 219,67 € | 63,8% | -42,0% | 1,03 | 1,81 | 1,52 | 46,4% | 1,14 | 0,12% | 1603 | 10 | 3,08x | 38,7% | -10,5% | 2/13 | -65,7% | 0/13 | 17,4% |
| Base | Rischio fisso in € (no reinvestimento) | 204,14 € | 59,9% | -37,8% | 1,13 | 2,14 | 1,58 | 46,2% | 1,22 | 0,11% | 1537 | 10 | 2,14x | 67,8% | -52,9% | 2/13 | -94,4% | 2/13 | 114,0% |
| Base | Rischio in € ricalcolato ogni 6 mesi | 445,30 € | 107,4% | -32,7% | 1,38 | 2,70 | 3,29 | 46,4% | 1,24 | 0,17% | 1618 | 10 | 2,99x | 99,9% | -78,1% | 2/13 | -94,8% | 2/13 | 104,8% |
| Anti-martingala | Paroli (×2 dopo vincita, max 3 passi) | 387,02 € | 97,9% | -78,8% | 1,14 | 1,92 | 1,24 | 46,4% | 1,07 | 0,27% | 1565 | 10 | 5,64x | 53,6% | -51,7% | 5/13 | -94,9% | 9/13 | -64,2% |
| Anti-martingala | Progressiva (×1,5 dopo vincita, max 3x) | 213,57 € | 62,3% | -76,4% | 0,99 | 1,67 | 0,82 | 46,1% | 1,06 | 0,20% | 1528 | 10 | 5,36x | -39,7% | -66,3% | 9/13 | -94,1% | 13/13 | -74,1% |
| Anti-martingala | Difensiva (×0,5 dopo perdita, min 0,25x) | 212,31 € | 62,0% | -45,2% | 1,03 | 1,80 | 1,37 | 45,9% | 1,17 | 0,13% | 1466 | 14 | 2,51x | 45,9% | -0,4% | 1/13 | -72,3% | 0/13 | 6,8% |
| Anti-martingala | Completa (×1,5 / ×0,5) | 44,32 € | -3,9% | -86,1% | 0,50 | 0,71 | -0,05 | 45,0% | 0,99 | 0,10% | 1271 | 12 | 2,81x | -24,8% | -50,0% | 11/13 | -86,8% | 13/13 | -50,9% |
| Anti-martingala | Curva del conto (1,5x / 0,5x) | 267,30 € | 74,9% | -40,0% | 1,05 | 1,90 | 1,87 | 46,3% | 1,12 | 0,15% | 1589 | 12 | 3,36x | 74,9% | -68,1% | 5/13 | -92,1% | 1/13 | -26,1% |
| Martingala | Classica (×2 dopo perdita, max 8x) | 291,79 € | 80,1% | -95,8% | 1,13 | 1,85 | 0,84 | 46,5% | 1,09 | 0,35% | 1518 | 10 | 7,97x | 101,9% | -37,5% | 4/13 | -95,8% | 8/13 | 401,9% |
| Martingala | Senza limite (×2, solo margine) | 417,92 € | 103,0% | -95,9% | 1,20 | 2,02 | 1,07 | 46,7% | 1,09 | 0,38% | 1516 | 9 | 8,17x | 120,1% | -37,5% | 4/13 | -96,5% | 9/13 | 546,4% |
| Martingala | Morbida (×1,5 dopo perdita, max 3x) | 679,51 € | 138,8% | -60,9% | 1,27 | 2,32 | 2,28 | 46,3% | 1,14 | 0,26% | 1597 | 10 | 5,94x | 130,4% | 47,5% | 0/13 | -76,7% | 0/13 | 131,5% |
| Martingala | D'Alembert (±0,5x, 1x–3x) | 575,12 € | 125,9% | -65,8% | 1,22 | 2,19 | 1,91 | 46,4% | 1,10 | 0,26% | 1590 | 10 | 6,95x | 115,3% | 42,2% | 0/13 | -73,5% | 0/13 | 105,6% |
| Martingala | Sul conto (×2 se −20% dal massimo) | 579,72 € | 126,5% | -49,6% | 1,32 | 2,45 | 2,55 | 46,4% | 1,18 | 0,21% | 1612 | 10 | 4,12x | 124,7% | -46,2% | 2/13 | -86,3% | 2/13 | 155,1% |

## RSI(2) + ORB + Trend oro/argento (precedente)

### Livello prudente

| Tipo | Regola | Capitale finale | CAGR | Max DD | Sharpe | Sortino | Calmar | Win rate | Profit factor | Expectancy | Trade | Perdite di fila (max) | Rischio eff. | Mediano | Peggiore | In perdita | DD peggiore | Chius. forzate | Ultimo anno |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| Base | **Standard (% fissa del conto)** | 124,11 € | 35,4% | -23,5% | 1,24 | 2,04 | 1,51 | 50,8% | 1,20 | 0,13% | 780 | 6 | 1,53x | 23,2% | -3,1% | 1/13 | -40,9% | 0/13 | -3,0% |
| Base | Freno: rischio dimezzato se −20% dal massimo | 109,77 € | 30,0% | -28,0% | 1,11 | 1,82 | 1,07 | 50,4% | 1,17 | 0,12% | 740 | 6 | 1,50x | 23,3% | -3,1% | 1/13 | -28,3% | 0/13 | -3,0% |
| Base | Rischio fisso in € (no reinvestimento) | 119,86 € | 33,9% | -12,1% | 1,51 | 2,68 | 2,80 | 50,6% | 1,43 | 0,20% | 466 | 7 | 1,30x | 34,2% | 12,8% | 0/13 | -22,0% | 0/13 | 13,3% |
| Base | Rischio in € ricalcolato ogni 6 mesi | 112,55 € | 31,1% | -23,4% | 1,11 | 1,80 | 1,33 | 50,2% | 1,18 | 0,13% | 739 | 6 | 1,58x | 14,8% | -2,6% | 1/13 | -38,7% | 0/13 | -2,5% |
| Anti-martingala | Paroli (×2 dopo vincita, max 3 passi) | 187,72 € | 55,5% | -27,2% | 1,13 | 1,85 | 2,04 | 51,2% | 1,22 | 0,20% | 850 | 6 | 1,90x | 59,1% | -8,6% | 2/13 | -60,1% | 0/13 | -8,5% |
| Anti-martingala | Progressiva (×1,5 dopo vincita, max 3x) | 172,14 € | 51,0% | -42,7% | 1,05 | 1,78 | 1,20 | 51,1% | 1,24 | 0,18% | 847 | 6 | 1,93x | 48,7% | 10,2% | 0/13 | -50,0% | 0/13 | 8,3% |
| Anti-martingala | Difensiva (×0,5 dopo perdita, min 0,25x) | 71,61 € | 12,7% | -22,7% | 0,84 | 1,09 | 0,56 | 59,5% | 2,87 | 0,97% | 42 | 2 | 1,33x | 17,1% | 8,9% | 0/13 | -23,0% | 0/13 | 20,9% |
| Anti-martingala | Completa (×1,5 / ×0,5) | 60,78 € | 6,7% | -28,3% | 0,36 | 0,55 | 0,24 | 60,4% | 1,81 | 0,39% | 53 | 6 | 2,37x | 7,1% | -3,4% | 4/13 | -45,1% | 0/13 | 4,0% |
| Anti-martingala | Curva del conto (1,5x / 0,5x) | 142,53 € | 41,8% | -32,1% | 1,29 | 2,03 | 1,30 | 51,4% | 1,25 | 0,17% | 697 | 6 | 1,43x | 27,8% | 6,6% | 0/13 | -32,1% | 0/13 | 1,5% |
| Martingala | Classica (×2 dopo perdita, max 8x) | 675,61 € | 138,3% | -40,4% | 1,82 | 3,45 | 3,42 | 51,8% | 1,27 | 0,34% | 901 | 6 | 2,19x | 21,0% | 6,2% | 0/13 | -87,5% | 1/13 | 13,6% |
| Martingala | Senza limite (×2, solo margine) | 1.190,53 € | 187,9% | -39,4% | 2,05 | 4,01 | 4,77 | 52,0% | 1,32 | 0,41% | 906 | 6 | 2,40x | 56,8% | 10,3% | 0/13 | -55,8% | 0/13 | 10,4% |
| Martingala | Morbida (×1,5 dopo perdita, max 3x) | 246,76 € | 70,3% | -29,0% | 1,56 | 3,05 | 2,43 | 51,2% | 1,34 | 0,21% | 856 | 6 | 1,49x | 25,0% | 3,9% | 0/13 | -40,7% | 0/13 | 5,8% |
| Martingala | D'Alembert (±0,5x, 1x–3x) | 286,85 € | 79,1% | -28,6% | 1,54 | 2,85 | 2,77 | 51,1% | 1,30 | 0,23% | 869 | 6 | 1,80x | 31,1% | -9,6% | 1/13 | -42,1% | 0/13 | -9,7% |
| Martingala | Sul conto (×2 se −20% dal massimo) | 128,31 € | 36,9% | -20,8% | 1,28 | 2,11 | 1,77 | 50,9% | 1,21 | 0,13% | 782 | 6 | 1,53x | 32,9% | -3,1% | 1/13 | -29,4% | 0/13 | -3,0% |

### Livello medio

| Tipo | Regola | Capitale finale | CAGR | Max DD | Sharpe | Sortino | Calmar | Win rate | Profit factor | Expectancy | Trade | Perdite di fila (max) | Rischio eff. | Mediano | Peggiore | In perdita | DD peggiore | Chius. forzate | Ultimo anno |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| Base | **Standard (% fissa del conto)** | 408,15 € | 101,4% | -29,2% | 1,62 | 2,91 | 3,47 | 51,9% | 1,33 | 0,27% | 913 | 6 | 1,81x | 62,6% | -32,5% | 1/13 | -54,3% | 0/13 | -33,4% |
| Base | Freno: rischio dimezzato se −20% dal massimo | 299,19 € | 81,6% | -33,8% | 1,53 | 2,55 | 2,42 | 51,6% | 1,29 | 0,23% | 900 | 6 | 1,71x | 40,4% | -4,1% | 2/13 | -47,2% | 0/13 | -3,1% |
| Base | Rischio fisso in € (no reinvestimento) | 146,99 € | 43,3% | -18,8% | 1,45 | 2,44 | 2,30 | 51,0% | 1,28 | 0,15% | 769 | 6 | 1,43x | 42,4% | 27,0% | 0/13 | -35,4% | 0/13 | 31,4% |
| Base | Rischio in € ricalcolato ogni 6 mesi | 266,91 € | 74,8% | -37,1% | 1,32 | 2,53 | 2,02 | 51,6% | 1,32 | 0,22% | 892 | 7 | 1,61x | 47,8% | 2,0% | 0/13 | -45,2% | 0/13 | 9,2% |
| Anti-martingala | Paroli (×2 dopo vincita, max 3 passi) | 909,29 € | 163,1% | -40,8% | 1,54 | 2,69 | 3,99 | 52,2% | 1,23 | 0,44% | 921 | 8 | 3,13x | 103,3% | -51,5% | 1/13 | -71,4% | 1/13 | -52,3% |
| Anti-martingala | Progressiva (×1,5 dopo vincita, max 3x) | 284,73 € | 78,6% | -42,3% | 1,09 | 1,84 | 1,86 | 51,5% | 1,19 | 0,29% | 903 | 6 | 2,89x | 93,8% | -29,3% | 2/13 | -80,5% | 2/13 | 13,6% |
| Anti-martingala | Difensiva (×0,5 dopo perdita, min 0,25x) | 173,98 € | 51,6% | -34,2% | 1,17 | 1,84 | 1,51 | 51,7% | 1,25 | 0,20% | 745 | 6 | 1,62x | 54,2% | 11,7% | 0/13 | -34,3% | 0/13 | 13,8% |
| Anti-martingala | Completa (×1,5 / ×0,5) | 171,11 € | 50,7% | -37,5% | 0,94 | 1,54 | 1,35 | 51,6% | 1,29 | 0,26% | 616 | 5 | 2,01x | 64,5% | -29,9% | 2/13 | -74,3% | 2/13 | -22,3% |
| Anti-martingala | Curva del conto (1,5x / 0,5x) | 183,29 € | 54,2% | -57,8% | 0,98 | 1,74 | 0,94 | 51,0% | 1,20 | 0,20% | 861 | 7 | 2,14x | 69,0% | -7,8% | 2/13 | -57,8% | 0/13 | -13,8% |
| Martingala | Classica (×2 dopo perdita, max 8x) | 2.087,06 € | 247,2% | -60,0% | 1,71 | 3,15 | 4,12 | 52,2% | 1,18 | 0,55% | 928 | 6 | 3,97x | 112,1% | -36,6% | 2/13 | -88,2% | 3/13 | -37,8% |
| Martingala | Senza limite (×2, solo margine) | 2.631,15 € | 275,1% | -60,9% | 1,77 | 3,30 | 4,52 | 52,2% | 1,19 | 0,58% | 928 | 6 | 4,06x | 153,7% | -45,6% | 2/13 | -86,5% | 2/13 | -44,2% |
| Martingala | Morbida (×1,5 dopo perdita, max 3x) | 1.020,28 € | 173,5% | -39,2% | 1,86 | 3,41 | 4,42 | 52,2% | 1,24 | 0,40% | 928 | 6 | 2,73x | 76,3% | -28,1% | 3/13 | -86,8% | 1/13 | 34,3% |
| Martingala | D'Alembert (±0,5x, 1x–3x) | 1.526,44 € | 212,8% | -55,0% | 1,68 | 3,22 | 3,87 | 52,1% | 1,20 | 0,49% | 929 | 6 | 3,69x | 84,1% | -0,7% | 1/13 | -61,2% | 0/13 | -0,3% |
| Martingala | Sul conto (×2 se −20% dal massimo) | 470,28 € | 111,2% | -30,5% | 1,70 | 3,06 | 3,64 | 52,0% | 1,36 | 0,29% | 917 | 6 | 1,85x | 81,7% | -26,9% | 2/13 | -52,7% | 0/13 | -26,3% |

### Livello aggressivo

| Tipo | Regola | Capitale finale | CAGR | Max DD | Sharpe | Sortino | Calmar | Win rate | Profit factor | Expectancy | Trade | Perdite di fila (max) | Rischio eff. | Mediano | Peggiore | In perdita | DD peggiore | Chius. forzate | Ultimo anno |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| Base | **Standard (% fissa del conto)** | 1.707,74 € | 224,7% | -48,8% | 1,68 | 3,04 | 4,60 | 52,4% | 1,19 | 0,52% | 937 | 6 | 3,75x | 201,1% | 23,2% | 0/13 | -83,3% | 1/13 | 72,7% |
| Base | Freno: rischio dimezzato se −20% dal massimo | 895,58 € | 161,8% | -40,0% | 1,59 | 2,83 | 4,05 | 52,4% | 1,22 | 0,40% | 937 | 6 | 3,00x | 150,0% | 11,6% | 0/13 | -69,6% | 0/13 | 16,8% |
| Base | Rischio fisso in € (no reinvestimento) | 255,21 € | 72,2% | -22,0% | 1,53 | 2,64 | 3,28 | 51,6% | 1,36 | 0,21% | 886 | 6 | 1,36x | 74,8% | 21,3% | 0/13 | -45,0% | 0/13 | 24,8% |
| Base | Rischio in € ricalcolato ogni 6 mesi | 1.014,57 € | 172,9% | -39,0% | 1,74 | 3,13 | 4,43 | 52,3% | 1,25 | 0,41% | 932 | 6 | 2,82x | 132,2% | 44,3% | 0/13 | -79,1% | 1/13 | 105,1% |
| Anti-martingala | Paroli (×2 dopo vincita, max 3 passi) | 1.529,63 € | 213,0% | -73,0% | 1,44 | 2,52 | 2,92 | 52,0% | 1,10 | 0,79% | 883 | 6 | 5,74x | 143,2% | -39,9% | 3/13 | -84,9% | 13/13 | -1,3% |
| Anti-martingala | Progressiva (×1,5 dopo vincita, max 3x) | 840,48 € | 156,3% | -64,0% | 1,31 | 2,24 | 2,44 | 51,8% | 1,09 | 0,59% | 885 | 6 | 5,49x | 141,7% | -19,7% | 1/13 | -83,8% | 13/13 | 8,0% |
| Anti-martingala | Difensiva (×0,5 dopo perdita, min 0,25x) | 711,91 € | 142,5% | -37,8% | 1,52 | 2,67 | 3,77 | 52,4% | 1,25 | 0,38% | 930 | 6 | 2,66x | 129,2% | 26,3% | 0/13 | -68,5% | 0/13 | 46,6% |
| Anti-martingala | Completa (×1,5 / ×0,5) | 193,74 € | 57,1% | -67,5% | 0,90 | 1,50 | 0,85 | 51,5% | 1,14 | 0,28% | 860 | 7 | 2,86x | 79,4% | -37,6% | 1/13 | -75,7% | 13/13 | -38,3% |
| Anti-martingala | Curva del conto (1,5x / 0,5x) | 1.156,22 € | 185,1% | -54,9% | 1,45 | 2,76 | 3,37 | 52,2% | 1,19 | 0,49% | 930 | 6 | 3,62x | 151,1% | 4,9% | 0/13 | -91,4% | 2/13 | 22,5% |
| Martingala | Classica (×2 dopo perdita, max 8x) | 8.984,74 € | 465,0% | -67,4% | 1,91 | 3,31 | 6,90 | 52,3% | 1,21 | 0,89% | 907 | 6 | 6,43x | 331,2% | -19,3% | 1/13 | -85,9% | 8/13 | 96,7% |
| Martingala | Senza limite (×2, solo margine) | 9.225,32 € | 470,0% | -67,1% | 1,91 | 3,33 | 7,00 | 52,3% | 1,21 | 0,89% | 905 | 6 | 6,46x | 333,8% | 99,6% | 0/13 | -74,7% | 8/13 | 96,7% |
| Martingala | Morbida (×1,5 dopo perdita, max 3x) | 2.019,40 € | 243,4% | -78,7% | 1,61 | 2,64 | 3,09 | 52,3% | 1,14 | 0,66% | 922 | 6 | 5,34x | 210,2% | 24,6% | 0/13 | -86,0% | 6/13 | 55,0% |
| Martingala | D'Alembert (±0,5x, 1x–3x) | 2.318,97 € | 259,6% | -85,3% | 1,59 | 2,64 | 3,04 | 52,3% | 1,11 | 0,75% | 911 | 6 | 6,89x | 186,3% | -13,7% | 1/13 | -86,7% | 8/13 | 55,9% |
| Martingala | Sul conto (×2 se −20% dal massimo) | 3.965,32 € | 330,1% | -62,8% | 1,77 | 3,26 | 5,26 | 52,2% | 1,24 | 0,73% | 923 | 6 | 4,64x | 279,9% | 56,0% | 0/13 | -85,2% | 1/13 | 139,1% |

## Come riprodurre

```
python scripts/ottimizza.py dati/ .  &&  python scripts/anti_martingala.py dati/ .  &&  python scripts/martingala.py dati/ .
python scripts/tabella_metriche.py dati/ .
```
