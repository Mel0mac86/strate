# La strategia che ha guadagnato di più con il profit factor più alto

**Conto:** 50 €, 11/12/2021 – 10/12/2026, costi inclusi, lotti minimi da micro-contratto, margine ESMA.

> Non è una consulenza finanziaria: sono risultati passati di un backtest.

## In breve

- **Vincitrice degli ultimi 5 anni:** RSI(2) in acquisto e in vendita sul Russell 2000, rischio 10%. 50 € → 301,83 €, PF 2,71, calo 37%.
- **Però non regge:** su 22 anni la stessa regola porta 50 € a 110,90 €, con un calo del 95% e 3 chiusure forzate. Prima del 2021 il suo PF era 1,27.
- **La migliore che regge anche prima:** RSI(2) in acquisto su Nasdaq 100 e S&P 500, rischio 4%. 50 € → 230,94 €, PF 2,31; su 22 anni 18.760 €, senza chiusure forzate ma con un calo del 73%.

## Le regole

| | Russell 2000 | Nasdaq 100 + S&P 500 |
|---|---|---|
| Compra | RSI(2) sotto 10 e prezzo sopra la media a 200 giorni | RSI(2) sotto 20 e prezzo sopra la media a 100 giorni |
| Chiude l'acquisto | chiusura sopra la media a 5 giorni | RSI(2) sopra 70 |
| Vende allo scoperto | RSI(2) sopra 90 e prezzo sotto la media a 200 giorni | mai |
| Chiude la vendita | chiusura sotto la media a 5 giorni | – |
| Rischio a trade | 10% su 1 ATR | 4% su 1 ATR |

Segnali alla chiusura giornaliera (17:00 di New York), operazione all'apertura dopo, nessuno stop.

## Come ho scelto

Ho preso le 254 combinazioni con almeno 50 trade e PF di almeno 1,5 nella ricerca di [PROFIT_FACTOR.md](PROFIT_FACTOR.md) e ho simulato il conto a 8 livelli di rischio, dall'1% al 10%: 2.032 prove.

Criteri fissati prima di guardare i risultati: almeno 50 trade sul conto, PF di almeno 2, nessuna chiusura forzata, calo massimo entro il 50%. Passano 96 combinazioni; vince chi ha il capitale finale più alto. Il controllo su 22 anni è venuto dopo.

La mia scelta (in grassetto) aggiunge quindi due condizioni decise dopo aver visto i risultati: nessuna chiusura forzata in 22 anni e PF di almeno 1,8 prima del 2021. Senza la seconda vincerebbe il Nasdaq da solo all'8% (250,08 €), che però aveva un PF di 1,57 e in 22 anni si ferma a 2.425 €.

## Classifica

Per ogni combinazione, il livello di rischio che ha guadagnato di più rispettando i criteri.

| Strategia | Mercato | Rischio | Finale 5 anni | PF | Calo | Trade | PF prima del 2021 | Finale 22 anni | Calo 22 anni | Chiusure forzate 22 anni |
|---|---|---|---|---|---|---|---|---|---|---|
| RSI(2) long sotto 10 e short sopra 90 | Russell 2000 | 10% | 301,83 € | 2,71 | −37% | 56 | 1,27 | 110,90 € | −95% | 3 |
| RSI(2) < 15, sopra SMA100, esce chiusura > massimo di ieri | Nasdaq 100 | 8% | 250,08 € | 2,29 | −45% | 56 | 1,57 | 2.425 € | −80% | 0 |
| IBS < 0.1, sopra SMA200, esce chiusura > massimo di ieri | Nikkei 225 | 10% | 244,61 € | 2,43 | −41% | 65 | 0,76 | 2,10 € | −96% | 1 |
| **RSI(2) < 20, sopra SMA100, esce RSI > 70** | S&P 500 + Nasdaq | 4% | 230,94 € | 2,31 | −41% | 130 | 1,88 | 18.760 € | −73% | 0 |
| RSI(2) < 20, sopra SMA100, esce chiusura > massimo di ieri | S&P 500 + Nasdaq | 4% | 226,15 € | 2,12 | −42% | 132 | 1,72 | 9.861 € | −78% | 0 |
| RSI(2) < 15, sopra SMA200, esce chiusura > massimo di ieri | Nasdaq 100 | 8% | 221,42 € | 2,31 | −47% | 65 | 1,71 | 8.766 € | −83% | 0 |
| RSI(2) < 15, sopra SMA100, esce RSI > 70 | S&P 500 + Nasdaq | 4% | 213,17 € | 2,59 | −42% | 110 | 1,90 | 9.283 € | −76% | 0 |
| RSI(2) < 20, sopra SMA200, esce chiusura > SMA10 | S&P 500 + Nasdaq | 3% | 208,23 € | 2,11 | −46% | 149 | 1,64 | 969,45 € | −95% | 1 |
| RSI(2) < 15, sopra SMA200, esce RSI > 70 | S&P 500 + Nasdaq | 4% | 207,05 € | 2,24 | −44% | 122 | 1,98 | 22.632 € | −73% | 0 |
| RSI(2) < 20, sopra SMA100, esce chiusura > massimo di ieri | AEX (Olanda) | 10% | 197,30 € | 2,10 | −49% | 55 | 1,22 | 14,68 € | −99% | 9 |
| RSI(2) < 15, sopra SMA100, esce chiusura > massimo di ieri | S&P 500 + Nasdaq | 4% | 196,08 € | 2,31 | −42% | 112 | 1,65 | 3.347 € | −80% | 0 |
| RSI(2) < 20, sopra SMA100, esce chiusura > SMA10 | S&P 500 + Nasdaq | 3% | 191,43 € | 2,19 | −50% | 140 | 1,68 | 627,60 € | −95% | 1 |

## Più guadagno o più PF

Le combinazioni che nessun'altra batte insieme per guadagno e PF, entro gli stessi limiti di trade, calo e chiusure forzate.

| Strategia | Mercato | Rischio | Finale 5 anni | PF | Calo | Trade |
|---|---|---|---|---|---|---|
| IBS < 0.2, sopra SMA200, esce IBS > 0.8 | Nasdaq 100 | 10% | 517,37 € | 1,48 | −50% | 121 |
| IBS < 0.2, sopra SMA200, esce IBS > 0.8 | S&P 500 + Nasdaq | 5% | 356,57 € | 1,55 | −39% | 231 |
| RSI(2) long sotto 10 e short sopra 90 | Russell 2000 | 10% | 301,83 € | 2,71 | −37% | 56 |
| RSI(2) long sotto 10 e short sopra 90 | Russell 2000 | 8% | 217,89 € | 2,80 | −29% | 56 |
| RSI(2) < 15, sopra SMA100, esce RSI > 70 | S&P 500 | 6% | 167,31 € | 2,93 | −40% | 57 |
| RSI(2) < 15, sopra SMA100, esce chiusura > massimo di ieri | Nasdaq 100 | 5% | 136,96 € | 3,24 | −21% | 56 |
| RSI(2) < 5, sopra SMA200, esce chiusura > massimo di ieri | 4 indici USA | 2% | 131,39 € | 4,16 | −28% | 68 |

## Metriche complete, 5 anni

| Metrica | Russell 2000, 10% | Nasdaq + S&P 500, 4% |
|---|---|---|
| Capitale finale (€) | 301,83 € | 230,94 € |
| Guadagno netto (€) | 251,83 € | 180,94 € |
| Rendimento totale | 503,7% | 361,9% |
| Rendimento annuo composto (CAGR) | 43,3% | 35,8% |
| Volatilità annua | 39,7% | 38,7% |
| Sharpe | 1,08 | 0,96 |
| Sortino | 1,75 | 1,48 |
| Max drawdown | −36,8% | −41,5% |
| Max drawdown (€) | −65,35 € | −65,53 € |
| Calmar (CAGR / max DD) | 1,18 | 0,86 |
| Durata max drawdown (giorni) | 348 | 372 |
| Mesi positivi | 55,7% | 55,7% |
| Mese migliore | 29,7% | 24,1% |
| Mese peggiore | −27,5% | −22,8% |
| Trade | 56 | 130 |
| Trade al mese | 0,97 | 2,23 |
| Win rate | 76,8% | 77,7% |
| Profit factor | 2,71 | 2,31 |
| Vincita media (€) | 9,28 € | 3,16 € |
| Perdita media (€) | −11,31 € | −4,75 € |
| Rapporto vincita/perdita | 0,82 | 0,66 |
| Expectancy per trade (€) | 4,50 € | 1,39 € |
| Expectancy per trade (% conto) | 3,6% | 1,3% |
| Trade migliore (€) | 36,70 € | 14,68 € |
| Trade peggiore (€) | −47,81 € | −27,91 € |
| Max perdite consecutive | 2 | 3 |
| Durata media (giorni) | 4,98 | 6,19 |
| Spread+slippage pagati (€) | 10,00 € | 5,07 € |
| Swap pagati (€) | 32,14 € | 54,25 € |
| Saltati per lotto minimo | 0 | 0 |
| Saltati per margine | 0 | 0 |
| Chiusure forzate ESMA | 0 | 0 |

## Anno per anno, 5 anni

Il 2021 parte dall'11/12, il 2026 arriva al 10/12.

| Anno | Russell 2000, 10% | Capitale | Nasdaq + S&P 500, 4% | Capitale |
|---|---|---|---|---|
| 2021 | +0,0% | 50,00 € | +19,0% | 59,50 € |
| 2022 | +75,5% | 87,75 € | +1,3% | 60,24 € |
| 2023 | +24,7% | 109,43 € | +24,7% | 75,11 € |
| 2024 | −2,2% | 107,01 € | +89,1% | 142,04 € |
| 2025 | +42,9% | 152,92 € | +18,7% | 168,64 € |
| 2026 | +97,4% | 301,83 € | +36,9% | 230,94 € |

## Altri periodi e capitali

| Periodo | Capitale | Russell 2000, 10% | Calo | PF | Nasdaq + S&P 500, 4% | Calo | PF |
|---|---|---|---|---|---|---|---|
| Ultimo anno | 50 € | 99,33 € | −20% | 4,18 | 84,91 € | −30% | 3,11 |
| 3 anni | 50 € | 136,45 € | −37% | 2,89 | 164,41 € | −48% | 2,37 |
| 5 anni | 100 € | 622,81 € | −37% | 2,72 | 407,58 € | −52% | 2,05 |
| 5 anni | 10.000 € | 63.466 € | −37% | 2,72 | 48.724 € | −58% | 1,98 |
| 22 anni | 50 € | 110,90 € | −95% | 1,10 | 18.760 € | −73% | 1,97 |

## Anno per anno, 22 anni

Conto da 50 € aperto l'11/12/2004.

| Anno | Russell 2000, 10% | Capitale | Nasdaq + S&P 500, 4% | Capitale |
|---|---|---|---|---|
| 2004 | +0,0% | 50,00 € | +3,4% | 51,69 € |
| 2005 | −22,3% | 38,86 € | −17,4% | 42,71 € |
| 2006 | +17,7% | 45,76 € | +26,8% | 54,14 € |
| 2007 | −13,2% | 39,73 € | +12,0% | 60,63 € |
| 2008 | +57,9% | 62,74 € | −23,5% | 46,40 € |
| 2009 | +94,5% | 122,00 € | +92,5% | 89,30 € |
| 2010 | +8,1% | 131,86 € | +31,8% | 117,70 € |
| 2011 | −61,0% | 51,46 € | +22,2% | 143,80 € |
| 2012 | −1,5% | 50,68 € | +15,8% | 166,45 € |
| 2013 | +62,7% | 82,42 € | +94,3% | 323,44 € |
| 2014 | −29,7% | 57,98 € | +43,5% | 464,21 € |
| 2015 | +19,1% | 69,05 € | +18,6% | 550,68 € |
| 2016 | +35,3% | 93,41 € | +35,5% | 746,13 € |
| 2017 | +20,8% | 112,86 € | +156,2% | 1.911 € |
| 2018 | −75,6% | 27,54 € | −48,0% | 994,33 € |
| 2019 | −36,7% | 17,43 € | +20,2% | 1.195 € |
| 2020 | −9,2% | 15,82 € | +26,6% | 1.513 € |
| 2021 | +23,3% | 19,51 € | +194,5% | 4.455 € |
| 2022 | +70,6% | 33,27 € | −2,2% | 4.355 € |
| 2023 | +25,1% | 41,63 € | +30,6% | 5.688 € |
| 2024 | −3,0% | 40,38 € | +118,3% | 12.417 € |
| 2025 | +41,6% | 57,17 € | +3,2% | 12.820 € |
| 2026 | +94,0% | 110,90 € | +46,3% | 18.760 € |

## Limiti

- **Scelta con il senno di poi:** la migliore di 254 combinazioni e 8 livelli di rischio sembra per forza migliore di quanto sarà.
- **Rischio alto:** 4% e 10% a trade senza stop. Una caduta improvvisa può costare molto di più.
- **Nasdaq e S&P 500 cadono insieme**, quindi le due posizioni spesso perdono lo stesso giorno.
- **Servono micro-contratti da 0,01.**

Per riprodurre: `python scripts/cerca_pf.py dati/ .`, `python scripts/pf_guadagno.py dati/ .` e `python scripts/report_pf_guadagno.py dati/ .`
