# RSI(2) + trend con 100 €

Stessa prova di [RSI2_TREND.md](RSI2_TREND.md) con 100 € invece di 50 €. **Periodo:** 11/12/2023 – 10/12/2026, più ultimo anno e 23 anni. **Costi:** spread, slippage e swap, con lotti minimi, margine ESMA e chiusura forzata.

> Non è una consulenza finanziaria: sono risultati passati di un backtest.

## In breve

- **Insieme danno di più:** al 2% si passa da 177,89 € a 259,59 € aggiungendo il trend, con RSI(2) all'1% da 264,20 € a 405,79 €.
- **Il risultato più alto è RSI(2) 1% + trend 2%:** 405,79 €, con un calo del 64%. Su 23 anni ha però una chiusura forzata (09/02/2018).
- **La più equilibrata è RSI(2) 1% + trend 1%:** 327,74 €, calo del 47% e nessuna chiusura forzata nemmeno in 23 anni.
- **Al 2% la chiusura forzata del 07/04/2025 scatta anche con 100 €.**

## Metriche degli ultimi 3 anni, 100 €

| Metrica | RSI(2) 2% | RSI(2) 1% | RSI(2) 2% + trend 2% | RSI(2) 1% + trend 2% | RSI(2) 1% + trend 1% |
|---|---|---|---|---|---|
| Capitale finale (€) | 177,89 € | 264,20 € | 259,59 € | 405,79 € | 327,74 € |
| Guadagno netto (€) | 77,89 € | 164,20 € | 159,59 € | 305,79 € | 227,74 € |
| Rendimento totale | 77,9% | 164,2% | 159,6% | 305,8% | 227,7% |
| Rendimento annuo composto (CAGR) | 21,2% | 38,2% | 37,4% | 59,5% | 48,5% |
| Volatilità annua | 76,2% | 41,9% | 79,8% | 74,2% | 48,4% |
| Sharpe | 0,67 | 0,96 | 0,83 | 0,94 | 1,03 |
| Sortino | 0,94 | 1,57 | 1,13 | 1,64 | 1,64 |
| Max drawdown | −80,5% | −46,9% | −81,6% | −63,9% | −46,7% |
| Max drawdown (€) | −154,75 € | −75,28 € | −219,97 € | −141,22 € | −82,25 € |
| Calmar (CAGR / max DD) | 0,26 | 0,82 | 0,46 | 0,93 | 1,04 |
| Durata max drawdown (giorni) | 692 | 405 | 521 | 283 | 329 |
| Mesi positivi | 75,7% | 73,0% | 67,6% | 64,9% | 67,6% |
| Mese migliore | 31,9% | 16,8% | 41,9% | 33,4% | 25,8% |
| Mese peggiore | −73,7% | −14,6% | −77,9% | −22,0% | −14,2% |
| Trade | 353 | 348 | 363 | 374 | 370 |
| Trade al mese | 9,94 | 9,80 | 10,22 | 10,53 | 10,42 |
| Win rate | 71,1% | 72,4% | 70,5% | 71,4% | 71,4% |
| Profit factor | 1,20 | 1,77 | 1,28 | 1,76 | 1,78 |
| Vincita media (€) | 1,85 € | 1,49 € | 2,82 € | 2,66 € | 1,97 € |
| Perdita media (€) | −3,79 € | −2,21 € | −5,25 € | −3,78 € | −2,77 € |
| Rapporto vincita/perdita | 0,49 | 0,68 | 0,54 | 0,70 | 0,71 |
| Expectancy per trade (€) | 0,22 € | 0,47 € | 0,44 € | 0,82 € | 0,62 € |
| Expectancy per trade (% conto) | 0,4% | 0,3% | 0,6% | 0,5% | 0,4% |
| Trade migliore (€) | 13,34 € | 13,34 € | 40,04 € | 100,11 € | 40,04 € |
| Trade peggiore (€) | −26,69 € | −19,62 € | −41,14 € | −37,85 € | −19,62 € |
| Max perdite consecutive | 11 | 8 | 8 | 8 | 8 |
| Durata media (giorni) | 4,86 | 4,87 | 7,25 | 7,26 | 7,28 |
| Spread+slippage pagati (€) | 19,27 € | 13,80 € | 27,50 € | 21,58 € | 17,12 € |
| Swap pagati (€) | 57,22 € | 40,69 € | 114,68 € | 112,26 € | 72,39 € |
| Saltati per lotto minimo | 9 | 17 | 2 | 2 | 6 |
| Saltati per margine | 3 | 0 | 11 | 0 | 0 |
| Chiusure forzate ESMA | 1 | 0 | 1 | 0 | 0 |
| Data chiusura forzata | 07/04/2025 | – | 07/04/2025 | – | – |
| Trade RSI2 | 353 | 348 | 352 | 363 | 359 |
| Guadagno RSI2 (€) | 77,89 € | 164,20 € | 126,08 € | 237,15 € | 197,79 € |
| Win rate RSI2 | 71,1% | 72,4% | 71,0% | 71,9% | 71,9% |
| Trade TREND | 0 | 0 | 11 | 11 | 11 |
| Guadagno TREND (€) | 0,00 € | 0,00 € | 33,51 € | 68,64 € | 29,94 € |
| Win rate TREND | – | – | 54,5% | 54,5% | 54,5% |

## 50 € e 100 € a confronto

| Rischio | 50 € in 3 anni | Per 1 € | 100 € in 3 anni | Per 1 € | Trade 50 € / 100 € |
|---|---|---|---|---|---|
| RSI(2) 2% | 233,72 € | 4,67 | 177,89 € | 1,78 | 353 / 353 |
| RSI(2) 1% | 87,14 € | 1,74 | 264,20 € | 2,64 | 255 / 348 |
| RSI(2) 2% + trend 2% | 168,58 € | 3,37 | 259,59 € | 2,60 | 356 / 363 |
| RSI(2) 1% + trend 2% | 195,36 € | 3,91 | 405,79 € | 4,06 | 319 / 374 |
| RSI(2) 1% + trend 1% | 112,19 € | 2,24 | 327,74 € | 3,28 | 284 / 370 |

"Per 1 €" dice quanto è diventato ogni euro iniziale. Con 100 € si aprono più trade perché il lotto minimo pesa meno. Questo aiuta all'1%; al 2% dipende soprattutto da come si supera aprile 2025.

## Ultimo anno e 23 anni, 100 €

| Rischio | Ultimo anno | 23 anni | Rend. annuo 23 anni | Calo 23 anni | Chiusure forzate 23 anni |
|---|---|---|---|---|---|
| RSI(2) 2% | 241,33 € | 18,19 € | −7,1% | −99% | 7 |
| RSI(2) 1% | 136,95 € | 872,15 € | +9,9% | −71% | 0 |
| RSI(2) 2% + trend 2% | 202,25 € | 649,85 € | +8,5% | −94% | 7 |
| RSI(2) 1% + trend 2% | 120,71 € | 1.728 € | +13,2% | −86% | 1 |
| RSI(2) 1% + trend 1% | 129,38 € | 1.910 € | +13,7% | −71% | 0 |
| RSI(2) 0,5% + trend 1% | 109,28 € | 896,18 € | +10,0% | −42% | 0 |

## Anno per anno, 100 €

| Periodo | RSI(2) 2% | RSI(2) 2% + trend 2% | RSI(2) 1% + trend 2% |
|---|---|---|---|
| 11/12/2023 – fine 2024 | +60,9% (160,89 €) | +108,6% (208,62 €) | +74,2% (174,18 €) |
| 2025 | −52,4% (76,53 €) | −35,3% (134,97 €) | +71,6% (298,91 €) |
| 2026 fino al 10/12 | +132,4% (177,89 €) | +92,3% (259,59 €) | +35,8% (405,79 €) |

## Expert Advisor nell'emulatore, 100 €

| Prova | Rischio | Finale EA | Finale backtest | Chiusure forzate EA / backtest | Trade uguali |
|---|---|---|---|---|---|
| Normale | RSI(2) 2% | 431,18 € | 177,89 € | 0 / 1 | 351 su 353 |
| Normale | RSI(2) 2% + trend 2% | 286,31 € | 259,59 € | 1 / 1 | 362 su 363 |
| Normale | RSI(2) 1% + trend 2% | 412,53 € | 405,79 € | 0 / 0 | 373 su 374 |
| Normale | RSI(2) 1% + trend 1% | 330,14 € | 327,74 € | 0 / 0 | 370 su 370 |
| Terminale riavviato spesso | RSI(2) 1% + trend 2% | 412,53 € | – | 0 / – | – |
| Terminale spesso occupato | RSI(2) 1% + trend 2% | 411,96 € | – | 0 / – | – |
| Entra 60 minuti dopo | RSI(2) 1% + trend 2% | 361,64 € | – | 0 / – | – |
| Lotti minimi di un normale broker MT4 | RSI(2) 1% + trend 2% | 133,68 € | – | 0 / – | – |

**RSI(2) da sola al 2% è un testa o croce:** il backtest, che somma i minimi di giornata di tutti gli strumenti, chiude il conto il 07/04/2025 e finisce a 177,89 €. L'emulatore segue i prezzi a 5 minuti, evita la chiusura e arriva a 431,18 €, pur con un calo del 79%. Lì il trend non aiuta: insieme fanno 286,31 €, con chiusura forzata.

Con i lotti minimi di un normale broker MT4 (0,1 sugli indici, 1 oncia d'oro) si aprono solo 99 trade su 373, su 7 strumenti.

## Limiti

- **Senno di poi:** strumenti e trend sono scelti perché hanno guadagnato proprio in questi anni.
- **EA non compilato in MetaEditor** né provato su un vero MT4.

Per riprodurre: `python scripts/rsi2_trend.py dati/ . <cartella_lavoro> 100` e `python scripts/report_rsi2_trend_100.py .`
