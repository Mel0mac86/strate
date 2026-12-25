# Strategia B al 4% con antimartingala

**Strategia:** RSI(2) sotto 15 sopra la media a 100 giorni, uscita con RSI(2) sopra 70, su Nasdaq 100 e S&P 500. **Costi** inclusi, micro-contratti da 0,01, margine ESMA, conto da 50 €.

> Non è una consulenza finanziaria: sono risultati passati di un backtest.

## In breve

- **Negli ultimi 5 anni la più redditizia è la Paroli:** 353,53 € contro 213,17 € del rischio fisso. Ma con un calo del 62% e 3 chiusure forzate.
- **Su 22 anni tutte le varianti che aumentano il rischio distruggono il conto:** la Paroli porta 50 € a 2,15 €, il rischio fisso a 9.283 €.
- **Il rischio fisso al 4% resta il migliore:** profit factor più alto (2,59) e nessuna chiusura forzata.

## Le varianti, 5 anni

| Variante | Finale | Rend. annuo | Calo massimo | Profit factor | Sharpe | Trade | Rischio medio | Chiusure forzate |
|---|---|---|---|---|---|---|---|---|
| Rischio fisso 4% | 213,17 € | +33,6% | −42% | 2,59 | 0,98 | 110 | 4,0% | 0 |
| Morbida: ×1,25 dopo ogni vincita, massimo ×2 (8%) | 214,13 € | +33,8% | −76% | 1,66 | 0,75 | 110 | 6,6% | 1 |
| Classica: ×1,5 dopo ogni vincita, massimo ×3 (12%) | 327,93 € | +45,7% | −74% | 2,03 | 0,88 | 110 | 9,3% | 3 |
| Paroli: raddoppia per 3 vincite (4%, 8%, 16%), poi riparte | 353,53 € | +47,9% | −62% | 2,45 | 0,90 | 109 | 8,5% | 3 |
| Dimezza dopo ogni perdita (minimo 1%), torna al 4% con una vincita | 172,79 € | +28,2% | −46% | 2,33 | 0,86 | 107 | 3,7% | 0 |
| ×1,5 dopo una vincita, metà dopo una perdita (da 1% a 12%) | 192,25 € | +30,9% | −76% | 1,63 | 0,78 | 108 | 9,1% | 3 |
| 6% se il conto è sopra la sua media a 20 giorni, 2% se è sotto | 185,11 € | +29,9% | −71% | 1,84 | 0,74 | 109 | 5,0% | 0 |

## Altri periodi e capitali

| Variante | Ultimo anno | 3 anni | 5 anni | 5 anni da 100 € | 5 anni da 10.000 € | 22 anni | Calo 22 anni | Chiusure forzate 22 anni |
|---|---|---|---|---|---|---|---|---|
| Rischio fisso 4% | 93,71 € | 168,69 € | 213,17 € | 418,25 € | 49.862 € | 9.283 € | −76% | 0 |
| Morbida: ×1,25 dopo ogni vincita, massimo ×2 (8%) | 107,13 € | 154,75 € | 214,13 € | 466,73 € | 56.467 € | 156,18 € | −98% | 8 |
| Classica: ×1,5 dopo ogni vincita, massimo ×3 (12%) | 128,87 € | 229,32 € | 327,93 € | 302,85 € | 48.084 € | 0,74 € | −99% | 7 |
| Paroli: raddoppia per 3 vincite (4%, 8%, 16%), poi riparte | 152,98 € | 394,90 € | 353,53 € | 661,43 € | 39.679 € | 2,15 € | −97% | 13 |
| Dimezza dopo ogni perdita (minimo 1%), torna al 4% con una vincita | 91,54 € | 148,10 € | 172,79 € | 369,73 € | 39.906 € | 3.727 € | −76% | 0 |
| ×1,5 dopo una vincita, metà dopo una perdita (da 1% a 12%) | 134,72 € | 226,91 € | 192,25 € | 260,89 € | 35.055 € | 3,20 € | −99% | 8 |
| 6% se il conto è sopra la sua media a 20 giorni, 2% se è sotto | 97,96 € | 161,27 € | 185,11 € | 352,65 € | 19.902 € | 191,43 € | −98% | 4 |

## Anno per anno, 5 anni

Il 2021 parte dall'11/12, il 2026 arriva al 10/12.

| Variante | 2021 | 2022 | 2023 | 2024 | 2025 | 2026 |
|---|---|---|---|---|---|---|
| Rischio fisso 4% | +12,6% (56,32 €) | −4,7% (53,64 €) | +26,6% (67,92 €) | +74,7% (118,62 €) | +21,3% (143,85 €) | +48,2% (213,17 €) |
| Morbida: ×1,25 dopo ogni vincita, massimo ×2 (8%) | +12,6% (56,32 €) | −14,0% (48,43 €) | +9,2% (52,87 €) | +165,5% (140,38 €) | −22,6% (108,59 €) | +97,2% (214,13 €) |
| Classica: ×1,5 dopo ogni vincita, massimo ×3 (12%) | +12,6% (56,32 €) | −26,0% (41,67 €) | −25,0% (31,27 €) | +135,1% (73,52 €) | +61,5% (118,75 €) | +176,1% (327,93 €) |
| Paroli: raddoppia per 3 vincite (4%, 8%, 16%), poi riparte | +12,6% (56,32 €) | −54,5% (25,64 €) | +80,9% (46,39 €) | +60,9% (74,63 €) | +60,7% (119,93 €) | +194,8% (353,53 €) |
| Dimezza dopo ogni perdita (minimo 1%), torna al 4% con una vincita | +12,6% (56,32 €) | −6,6% (52,58 €) | +22,8% (64,59 €) | +68,5% (108,86 €) | +6,0% (115,40 €) | +49,7% (172,79 €) |
| ×1,5 dopo una vincita, metà dopo una perdita (da 1% a 12%) | +12,6% (56,32 €) | −29,7% (39,59 €) | −33,9% (26,18 €) | +104,4% (53,52 €) | +35,6% (72,56 €) | +165,0% (192,25 €) |
| 6% se il conto è sopra la sua media a 20 giorni, 2% se è sotto | +12,6% (56,32 €) | −3,3% (54,47 €) | +20,3% (65,55 €) | +85,3% (121,44 €) | −6,0% (114,15 €) | +62,2% (185,11 €) |

## Perché non aiuta

L'antimartingala funziona se le vincite arrivano in serie. Qui no: dopo una vincita il trade seguente vince nel 75% dei casi, dopo una perdita nel 76% (453 trade in 22 anni). Il guadagno medio, prima dei costi, è perfino più basso dopo una vincita: 0,41 ATR contro 0,55.

In più la strategia vince circa 8 volte su 10: la posizione è quasi sempre ingrandita proprio quando arriva la perdita, e Nasdaq e S&P 500 perdono insieme.

Confronto con un rischio fisso uguale al rischio medio di ogni variante, 5 anni. Con 10.000 € il lotto minimo non conta più:

| Variante | Finale 50 € | Fisso a pari rischio | Finale 10.000 € | Fisso a pari rischio |
|---|---|---|---|---|
| Morbida: ×1,25 dopo ogni vincita, massimo ×2 (8%) | 214,13 € | 181,38 € | 56.467 € | 59.710 € |
| Classica: ×1,5 dopo ogni vincita, massimo ×3 (12%) | 327,93 € | 382,67 € | 48.084 € | 140.149 € |
| Paroli: raddoppia per 3 vincite (4%, 8%, 16%), poi riparte | 353,53 € | 216,13 € | 39.679 € | 74.180 € |
| Dimezza dopo ogni perdita (minimo 1%), torna al 4% con una vincita | 172,79 € | 207,76 € | 39.906 € | 43.751 € |
| ×1,5 dopo una vincita, metà dopo una perdita (da 1% a 12%) | 192,25 € | 337,19 € | 35.055 € | 124.623 € |
| 6% se il conto è sopra la sua media a 20 giorni, 2% se è sotto | 185,11 € | 254,66 € | 19.902 € | 70.295 € |

Con 10.000 € nessuna variante batte il rischio fisso a pari rischio medio.

## Metriche complete, 5 anni

| Metrica | Fisso 4% | Paroli |
|---|---|---|
| Capitale finale (€) | 213,17 € | 353,53 € |
| Guadagno netto (€) | 163,17 € | 303,53 € |
| Rendimento totale | 326,3% | 607,1% |
| Rendimento annuo composto (CAGR) | 33,6% | 47,9% |
| Volatilità annua | 35,3% | 79,1% |
| Sharpe | 0,98 | 0,90 |
| Sortino | 1,49 | 1,36 |
| Max drawdown | −42,2% | −61,6% |
| Max drawdown (€) | −56,54 € | −110,95 € |
| Calmar (CAGR / max DD) | 0,80 | 0,78 |
| Durata max drawdown (giorni) | 394 | 517 |
| Mesi positivi | 57,4% | 59,0% |
| Mese migliore | 19,4% | 41,8% |
| Mese peggiore | −24,2% | −57,4% |
| Trade | 110 | 109 |
| Trade al mese | 1,89 | 1,87 |
| Win rate | 79,1% | 78,0% |
| Profit factor | 2,59 | 2,45 |
| Vincita media (€) | 3,06 € | 6,03 € |
| Perdita media (€) | −4,47 € | −8,71 € |
| Rapporto vincita/perdita | 0,68 | 0,69 |
| Expectancy per trade (€) | 1,48 € | 2,78 € |
| Expectancy per trade (% conto) | 1,5% | 2,9% |
| Trade migliore (€) | 13,82 € | 41,46 € |
| Trade peggiore (€) | −24,42 € | −27,91 € |
| Max perdite consecutive | 3 | 4 |
| Durata media (giorni) | 6,24 | 5,72 |
| Spread+slippage pagati (€) | 3,78 € | 6,83 € |
| Swap pagati (€) | 40,52 € | 70,78 € |
| Saltati per lotto minimo | 0 | 1 |
| Saltati per margine | 0 | 0 |
| Chiusure forzate ESMA | 0 | 3 |
| Data chiusura forzata | – | 10/01/2022, 24/07/2024, 27/02/2025 |

Per riprodurre: `python scripts/pf_conto.py dati/ .`, `python scripts/b_antimartingala.py dati/ .` e `python scripts/report_b_antimartingala.py .`
