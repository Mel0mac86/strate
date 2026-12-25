# Strategia B: rischiare di più quando il conto cresce

**Strategia:** RSI(2) sotto 15 sopra la media a 100 giorni, uscita con RSI(2) sopra 70, su Nasdaq 100 e S&P 500. **Conto:** 50 €, costi inclusi, micro-contratti da 0,01, margine ESMA.

Il rischio sale quando il conto supera la soglia e torna giù se il conto riscende. Le soglie sono 2 e 4 volte il capitale iniziale (100 € e 200 € partendo da 50 €).

> Non è una consulenza finanziaria: sono risultati passati di un backtest.

## In breve

- **Rischiare di più quando il conto cresce non conviene.** Passando al 10% da 100 €, in 5 anni si arriva a 130,18 € invece di 213,17 € del 4% fisso, con un calo del 72% e una chiusura forzata (04/03/2025).
- **Solo l'aumento leggero (4%, 5%, 6%) guadagna di più negli ultimi 5 anni:** 263,37 €. Ma su 205 periodi di 5 anni batte il 4% fisso solo nel 33% dei casi e subisce una chiusura forzata nel 36%.
- **Fare il contrario protegge il conto:** scendendo dal 4% al 3% e al 2% si arriva a 192,43 €, con un calo del 36% invece del 42%.

## Ultimi 5 anni

| Rischio | Finale | Rend. annuo | Calo massimo | Profit factor | Sharpe | Trade | Rischio medio | Chiusure forzate |
|---|---|---|---|---|---|---|---|---|
| Fisso 2% | 145,75 € | +23,9% | −34% | 2,50 | 0,94 | 109 | 2,0% | 0 |
| Fisso 4% | 213,17 € | +33,6% | −42% | 2,59 | 0,98 | 110 | 4,0% | 0 |
| Fisso 6% | 338,13 € | +46,6% | −74% | 2,15 | 0,89 | 110 | 6,0% | 0 |
| 2%, poi 3% da 100 € e 4% da 200 € | 149,73 € | +24,5% | −39% | 2,46 | 0,90 | 109 | 2,3% | 0 |
| 2%, poi 4% da 100 € e 6% da 200 € | 152,10 € | +24,9% | −47% | 2,36 | 0,86 | 109 | 2,5% | 0 |
| 4%, poi 5% da 100 € e 6% da 200 € | 263,37 € | +39,4% | −48% | 2,71 | 0,99 | 110 | 4,5% | 0 |
| 4%, poi 6% da 100 € e 8% da 200 € | 180,34 € | +29,3% | −72% | 1,93 | 0,74 | 110 | 4,6% | 0 |
| 4%, poi 10% da 100 € | 130,18 € | +21,1% | −72% | 1,45 | 0,62 | 110 | 5,1% | 1 |
| Il contrario: 4%, poi 3% da 100 € e 2% da 200 € | 192,43 € | +30,9% | −36% | 2,64 | 0,97 | 110 | 3,6% | 0 |

## La prova su 205 periodi di 5 anni

Un conto nuovo da 50 € aperto ogni mese, dal dicembre 2004 al dicembre 2021, e tenuto 5 anni. I periodi si sovrappongono, quindi non sono prove indipendenti.

| Rischio | Finale mediano | Peggiore | Migliore | Sotto i 50 € | Calo peggiore | Con chiusura forzata | Batte il fisso 4% |
|---|---|---|---|---|---|---|---|
| Fisso 2% | 100,07 € | 62,09 € | 179,94 € | 0% | −46% | 0% | 0% |
| Fisso 4% | 165,70 € | 66,15 € | 650,55 € | 0% | −76% | 0% | – |
| Fisso 6% | 123,21 € | 0,70 € | 946,61 € | 32% | −100% | 62% | 45% |
| 2%, poi 3% da 100 € e 4% da 200 € | 97,53 € | 62,09 € | 249,80 € | 0% | −50% | 0% | 0% |
| 2%, poi 4% da 100 € e 6% da 200 € | 92,95 € | 55,36 € | 398,51 € | 0% | −77% | 3% | 0% |
| 4%, poi 5% da 100 € e 6% da 200 € | 119,60 € | 5,96 € | 1.205 € | 10% | −98% | 36% | 33% |
| 4%, poi 6% da 100 € e 8% da 200 € | 118,34 € | 24,90 € | 1.122 € | 8% | −93% | 57% | 28% |
| 4%, poi 10% da 100 € | 80,05 € | 13,11 € | 763,82 € | 22% | −95% | 74% | 13% |
| Il contrario: 4%, poi 3% da 100 € e 2% da 200 € | 153,67 € | 66,15 € | 334,60 € | 0% | −75% | 0% | 22% |

## Perché non aiuta

- **La perdita arriva quando il conto è al massimo**, cioè con il rischio più alto. Nel 2025 il conto al 10% è sceso da 98,91 € a 71,47 €, mentre il 4% fisso è salito da 118,62 € a 143,85 €.
- **Con il 4% fisso l'effetto composto c'è già:** se il conto raddoppia, raddoppiano anche gli euro rischiati e guadagnati.
- **Oltre il 5–6% questa strategia è vicina al limite:** due indici che cadono insieme bastano per la chiusura forzata.

## Altri periodi e capitali

Con 100 € e 10.000 € le soglie restano a 2 e 4 volte il capitale iniziale.

| Rischio | Ultimo anno | 3 anni | 5 anni | 5 anni da 100 € | 5 anni da 10.000 € | 22 anni | Calo 22 anni | Chiusure forzate 22 anni |
|---|---|---|---|---|---|---|---|---|
| Fisso 2% | 59,52 € | 108,89 € | 145,75 € | 230,56 € | 23.922 € | 818,58 € | −41% | 0 |
| Fisso 4% | 93,71 € | 168,69 € | 213,17 € | 418,25 € | 49.862 € | 9.283 € | −76% | 0 |
| Fisso 6% | 107,30 € | 182,88 € | 338,13 € | 716,53 € | 39.742 € | 510,34 € | −99% | 5 |
| 2%, poi 3% da 100 € e 4% da 200 € | 59,52 € | 119,65 € | 149,73 € | 238,05 € | 25.615 € | 3.932 € | −76% | 0 |
| 2%, poi 4% da 100 € e 6% da 200 € | 59,52 € | 123,89 € | 152,10 € | 241,92 € | 27.342 € | 852,96 € | −91% | 3 |
| 4%, poi 5% da 100 € e 6% da 200 € | 93,71 € | 167,50 € | 263,37 € | 457,58 € | 54.783 € | 760,41 € | −99% | 4 |
| 4%, poi 6% da 100 € e 8% da 200 € | 93,71 € | 163,24 € | 180,34 € | 378,77 € | 18.084 € | 2.159 € | −98% | 8 |
| 4%, poi 10% da 100 € | 93,71 € | 122,10 € | 130,18 € | 380,87 € | 37.650 € | 1.889 € | −96% | 6 |
| Il contrario: 4%, poi 3% da 100 € e 2% da 200 € | 93,71 € | 164,14 € | 192,43 € | 387,43 € | 41.842 € | 1.414 € | −56% | 0 |

Nell'ultimo anno il conto partito da 50 € non arriva a 100 €, quindi il rischio non cambia mai.

## Anno per anno, 5 anni

Il 2021 parte dall'11/12, il 2026 arriva al 10/12.

| Rischio | 2021 | 2022 | 2023 | 2024 | 2025 | 2026 |
|---|---|---|---|---|---|---|
| Fisso 2% | +2,0% (51,02 €) | −0,2% (50,91 €) | +27,5% (64,92 €) | +48,4% (96,34 €) | +12,9% (108,74 €) | +34,0% (145,75 €) |
| Fisso 4% | +12,6% (56,32 €) | −4,7% (53,64 €) | +26,6% (67,92 €) | +74,7% (118,62 €) | +21,3% (143,85 €) | +48,2% (213,17 €) |
| Fisso 6% | +16,7% (58,35 €) | −5,0% (55,45 €) | +32,2% (73,32 €) | +137,0% (173,76 €) | +4,3% (181,23 €) | +86,6% (338,13 €) |
| 2%, poi 3% da 100 € e 4% da 200 € | +2,0% (51,02 €) | −0,2% (50,91 €) | +27,5% (64,92 €) | +48,4% (96,34 €) | +8,6% (104,64 €) | +43,1% (149,73 €) |
| 2%, poi 4% da 100 € e 6% da 200 € | +2,0% (51,02 €) | −0,2% (50,91 €) | +27,5% (64,92 €) | +48,4% (96,34 €) | +2,3% (98,59 €) | +54,3% (152,10 €) |
| 4%, poi 5% da 100 € e 6% da 200 € | +12,6% (56,32 €) | −4,7% (53,64 €) | +26,6% (67,92 €) | +78,8% (121,44 €) | +23,4% (149,86 €) | +75,7% (263,37 €) |
| 4%, poi 6% da 100 € e 8% da 200 € | +12,6% (56,32 €) | −4,7% (53,64 €) | +26,6% (67,92 €) | +71,5% (116,50 €) | −12,1% (102,36 €) | +76,2% (180,34 €) |
| 4%, poi 10% da 100 € | +12,6% (56,32 €) | −4,7% (53,64 €) | +26,6% (67,92 €) | +45,6% (98,91 €) | −27,7% (71,47 €) | +82,2% (130,18 €) |
| Il contrario: 4%, poi 3% da 100 € e 2% da 200 € | +12,6% (56,32 €) | −4,7% (53,64 €) | +26,6% (67,92 €) | +69,8% (115,30 €) | +18,9% (137,06 €) | +40,4% (192,43 €) |

## Metriche complete, 5 anni

| Metrica | Fisso 4% | 4%, poi 5% da 100 € e 6% da 200 € | 4%, poi 10% da 100 € | Il contrario: 4%, poi 3% da 100 € e 2% da 200 € |
|---|---|---|---|---|
| Capitale finale (€) | 213,17 € | 263,37 € | 130,18 € | 192,43 € |
| Guadagno netto (€) | 163,17 € | 213,37 € | 80,18 € | 142,43 € |
| Rendimento totale | 326,3% | 426,7% | 160,4% | 284,9% |
| Rendimento annuo composto (CAGR) | 33,6% | 39,4% | 21,1% | 30,9% |
| Volatilità annua | 35,3% | 41,0% | 61,5% | 32,4% |
| Sharpe | 0,98 | 0,99 | 0,62 | 0,97 |
| Sortino | 1,49 | 1,54 | 0,90 | 1,49 |
| Max drawdown | −42,2% | −47,8% | −72,3% | −36,4% |
| Max drawdown (€) | −56,54 € | −66,11 € | −99,65 € | −46,97 € |
| Calmar (CAGR / max DD) | 0,80 | 0,82 | 0,29 | 0,85 |
| Durata max drawdown (giorni) | 394 | 394 | 573 | 394 |
| Mesi positivi | 57,4% | 57,4% | 57,4% | 57,4% |
| Mese migliore | 19,4% | 24,3% | 29,0% | 16,1% |
| Mese peggiore | −24,2% | −28,0% | −58,9% | −20,2% |
| Trade | 110 | 110 | 110 | 110 |
| Trade al mese | 1,89 | 1,89 | 1,89 | 1,89 |
| Win rate | 79,1% | 79,1% | 79,1% | 79,1% |
| Profit factor | 2,59 | 2,71 | 1,45 | 2,64 |
| Vincita media (€) | 3,06 € | 3,89 € | 2,96 € | 2,63 € |
| Perdita media (€) | −4,47 € | −5,42 € | −7,69 € | −3,77 € |
| Rapporto vincita/perdita | 0,68 | 0,72 | 0,38 | 0,70 |
| Expectancy per trade (€) | 1,48 € | 1,94 € | 0,73 € | 1,29 € |
| Expectancy per trade (% conto) | 1,5% | 1,7% | 1,5% | 1,4% |
| Trade migliore (€) | 13,82 € | 24,18 € | 19,86 € | 10,20 € |
| Trade peggiore (€) | −24,42 € | −31,39 € | −51,03 € | −18,04 € |
| Max perdite consecutive | 3 | 3 | 3 | 3 |
| Durata media (giorni) | 6,24 | 6,24 | 5,98 | 6,24 |
| Spread+slippage pagati (€) | 3,78 € | 4,92 € | 3,96 € | 3,16 € |
| Swap pagati (€) | 40,52 € | 51,43 € | 44,00 € | 34,32 € |
| Saltati per lotto minimo | 0 | 0 | 0 | 0 |
| Saltati per margine | 0 | 0 | 0 | 0 |
| Chiusure forzate ESMA | 0 | 0 | 1 | 0 |

Per riprodurre: `python scripts/pf_conto.py dati/ .`, `python scripts/b_rischio_crescente.py dati/ .` e `python scripts/report_b_rischio_crescente.py .`
