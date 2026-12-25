# Strategia B al 4% con martingala

**Strategia:** RSI(2) sotto 15 sopra la media a 100 giorni, uscita con RSI(2) sopra 70, su Nasdaq 100 e S&P 500. **Costi** inclusi, micro-contratti da 0,01, margine ESMA, conto da 50 €.

> Non è una consulenza finanziaria: sono risultati passati di un backtest.

## In breve

- **Negli ultimi 5 anni vince la martingala classica:** 525,92 € contro 213,17 € del rischio fisso, con un calo simile e nessuna chiusura forzata.
- **Ma è stata fortuna di periodo.** Su 205 periodi di 5 anni dal 2004 a oggi, la classica subisce almeno una chiusura forzata nel 73% dei casi e nel 17% finisce sotto i 50 € iniziali. Il risultato mediano è più basso del rischio fisso: 156,65 € contro 165,70 €.
- **L'unica che regge è la limitata (un solo raddoppio, massimo 8%):** batte il rischio fisso nell'85% dei periodi e non ha chiusure forzate, ma arriva a un calo dell'84%.

## Le varianti, ultimi 5 anni

| Variante | Finale | Rend. annuo | Calo massimo | Profit factor | Sharpe | Trade | Rischio medio | Chiusure forzate |
|---|---|---|---|---|---|---|---|---|
| Rischio fisso 4% | 213,17 € | +33,6% | −42% | 2,59 | 0,98 | 110 | 4,0% | 0 |
| Classica: raddoppia dopo ogni perdita, massimo ×8 (32%) | 525,92 € | +60,1% | −45% | 2,93 | 1,10 | 110 | 5,3% | 0 |
| Senza tetto: raddoppia sempre dopo ogni perdita | 525,92 € | +60,1% | −45% | 2,93 | 1,10 | 110 | 5,3% | 0 |
| Limitata: raddoppia una volta sola (massimo 8%) | 304,37 € | +43,5% | −39% | 2,66 | 1,04 | 110 | 4,7% | 0 |
| Morbida: ×1,5 dopo ogni perdita, massimo ×3 (12%) | 320,65 € | +45,0% | −40% | 3,00 | 1,11 | 110 | 4,5% | 0 |
| D'Alembert: +2% dopo una perdita, −2% dopo una vincita (da 4% a 12%) | 324,97 € | +45,4% | −38% | 3,00 | 1,11 | 110 | 4,6% | 0 |
| Recupero: 8% quando il conto è sotto il massimo di oltre il 20% | 240,19 € | +36,9% | −42% | 2,84 | 1,03 | 110 | 4,1% | 0 |

La versione senza tetto dà lo stesso risultato della classica: le perdite di fila non sono mai state abbastanza da fare la differenza, e oltre un certo punto è il margine a limitare la posizione.

## La prova su 205 periodi di 5 anni

Un conto nuovo da 50 € aperto ogni mese, dal dicembre 2004 al dicembre 2021, e tenuto 5 anni. I periodi si sovrappongono, quindi non sono prove indipendenti.

| Variante | Finale mediano | Peggiore | Migliore | Sotto i 50 € | Calo peggiore | Con chiusura forzata | Batte il fisso 4% |
|---|---|---|---|---|---|---|---|
| Rischio fisso 4% | 165,70 € | 66,15 € | 650,55 € | 0% | −76% | 0% | – |
| Classica: raddoppia dopo ogni perdita, massimo ×8 (32%) | 156,65 € | 4,27 € | 1.031 € | 17% | −96% | 73% | 35% |
| Limitata: raddoppia una volta sola (massimo 8%) | 225,12 € | 64,57 € | 776,20 € | 0% | −84% | 0% | 85% |
| Morbida: ×1,5 dopo ogni perdita, massimo ×3 (12%) | 218,96 € | 15,62 € | 760,80 € | 23% | −94% | 32% | 68% |
| D'Alembert: +2% dopo una perdita, −2% dopo una vincita (da 4% a 12%) | 262,84 € | 8,77 € | 731,99 € | 23% | −95% | 44% | 56% |
| Recupero: 8% quando il conto è sotto il massimo di oltre il 20% | 162,61 € | 4,24 € | 653,76 € | 18% | −97% | 22% | 69% |
| Rischio fisso 5% | 153,66 € | 0,72 € | 1.164 € | 18% | −99% | 29% | 71% |
| Rischio fisso 6% | 123,21 € | 0,70 € | 946,61 € | 32% | −100% | 62% | 45% |

## A quale rischio sono capitate le perdite

Martingala classica, ultimi 5 anni:

| Moltiplicatore | Rischio | Trade | Vincenti | Guadagno |
|---|---|---|---|---|
| ×1 | 4% | 92 | 79% | 331,42 € |
| ×2 | 8% | 11 | 64% | −4,33 € |
| ×4 | 16% | 6 | 100% | 124,85 € |
| ×8 | 32% | 1 | 100% | 23,97 € |

Tutte e cinque le perdite peggiori sono arrivate a rischio base, e i 7 trade a ×4 e ×8 hanno vinto tutti. Il 24 febbraio 2025 le due posizioni a rischio base sono costate insieme circa il 34% del conto. Con un solo raddoppio lo stesso colpo sarebbe costato circa il doppio, o la chiusura forzata.

Nel gennaio 2008 è andata così: la perdita peggiore in 22 anni (−6,72 ATR sul Nasdaq) è arrivata a ×4, e il conto è stato chiuso dal broker.

## C'è un vantaggio vero?

Dopo una perdita il trade seguente ha reso in media 0,55 ATR, dopo una vincita 0,41 (101 e 352 trade in 22 anni, prima dei costi). La differenza aiuta la martingala, ma con così pochi casi può essere caso: la percentuale di vincite è quasi uguale (76% e 75%).

## Altri periodi e capitali

| Variante | Ultimo anno | 3 anni | 5 anni | 5 anni da 100 € | 5 anni da 10.000 € | 22 anni | Calo 22 anni | Chiusure forzate 22 anni |
|---|---|---|---|---|---|---|---|---|
| Rischio fisso 4% | 93,71 € | 168,69 € | 213,17 € | 418,25 € | 49.862 € | 9.283 € | −76% | 0 |
| Classica: raddoppia dopo ogni perdita, massimo ×8 (32%) | 97,32 € | 221,59 € | 525,92 € | 1.058 € | 114.429 € | 12.643 € | −89% | 4 |
| Senza tetto: raddoppia sempre dopo ogni perdita | 97,32 € | 221,59 € | 525,92 € | 1.058 € | 114.429 € | 12.643 € | −89% | 4 |
| Limitata: raddoppia una volta sola (massimo 8%) | 97,32 € | 184,25 € | 304,37 € | 626,12 € | 67.554 € | 26.286 € | −83% | 0 |
| Morbida: ×1,5 dopo ogni perdita, massimo ×3 (12%) | 95,33 € | 189,10 € | 320,65 € | 642,31 € | 70.922 € | 3.052 € | −94% | 2 |
| D'Alembert: +2% dopo una perdita, −2% dopo una vincita (da 4% a 12%) | 95,33 € | 183,69 € | 324,97 € | 666,52 € | 71.110 € | 5.522 € | −93% | 2 |
| Recupero: 8% quando il conto è sotto il massimo di oltre il 20% | 93,71 € | 202,07 € | 240,19 € | 474,11 € | 66.312 € | 4.256 € | −95% | 4 |

## Anno per anno, 5 anni

Il 2021 parte dall'11/12, il 2026 arriva al 10/12.

| Variante | 2021 | 2022 | 2023 | 2024 | 2025 | 2026 |
|---|---|---|---|---|---|---|
| Rischio fisso 4% | +12,6% (56,32 €) | −4,7% (53,64 €) | +26,6% (67,92 €) | +74,7% (118,62 €) | +21,3% (143,85 €) | +48,2% (213,17 €) |
| Classica: raddoppia dopo ogni perdita, massimo ×8 (32%) | +12,6% (56,32 €) | +33,2% (75,04 €) | +41,2% (105,96 €) | +110,4% (222,92 €) | +62,4% (362,04 €) | +45,3% (525,92 €) |
| Senza tetto: raddoppia sempre dopo ogni perdita | +12,6% (56,32 €) | +33,2% (75,04 €) | +41,2% (105,96 €) | +110,4% (222,92 €) | +62,4% (362,04 €) | +45,3% (525,92 €) |
| Limitata: raddoppia una volta sola (massimo 8%) | +12,6% (56,32 €) | +0,2% (56,41 €) | +44,1% (81,30 €) | +86,6% (151,68 €) | +40,0% (212,39 €) | +43,3% (304,37 €) |
| Morbida: ×1,5 dopo ogni perdita, massimo ×3 (12%) | +12,6% (56,32 €) | +7,0% (60,27 €) | +34,3% (80,97 €) | +84,7% (149,56 €) | +44,4% (216,02 €) | +48,4% (320,65 €) |
| D'Alembert: +2% dopo una perdita, −2% dopo una vincita (da 4% a 12%) | +12,6% (56,32 €) | +4,9% (59,07 €) | +40,3% (82,86 €) | +88,0% (155,80 €) | +40,5% (218,88 €) | +48,5% (324,97 €) |
| Recupero: 8% quando il conto è sotto il massimo di oltre il 20% | +12,6% (56,32 €) | −4,7% (53,64 €) | +26,6% (67,92 €) | +74,7% (118,62 €) | +38,4% (164,15 €) | +46,3% (240,19 €) |

## Metriche complete, 5 anni

| Metrica | Fisso 4% | Limitata (massimo 8%) | Classica (massimo 32%) |
|---|---|---|---|
| Capitale finale (€) | 213,17 € | 304,37 € | 525,92 € |
| Guadagno netto (€) | 163,17 € | 254,37 € | 475,92 € |
| Rendimento totale | 326,3% | 508,7% | 951,8% |
| Rendimento annuo composto (CAGR) | 33,6% | 43,5% | 60,1% |
| Volatilità annua | 35,3% | 42,7% | 54,5% |
| Sharpe | 0,98 | 1,04 | 1,10 |
| Sortino | 1,49 | 1,63 | 1,96 |
| Max drawdown | −42,2% | −39,2% | −44,6% |
| Max drawdown (€) | −56,54 € | −100,21 € | −168,63 € |
| Calmar (CAGR / max DD) | 0,80 | 1,11 | 1,35 |
| Durata max drawdown (giorni) | 394 | 372 | 321 |
| Mesi positivi | 57,4% | 55,7% | 57,4% |
| Mese migliore | 19,4% | 22,8% | 48,2% |
| Mese peggiore | −24,2% | −22,5% | −25,7% |
| Trade | 110 | 110 | 110 |
| Trade al mese | 1,89 | 1,89 | 1,89 |
| Win rate | 79,1% | 79,1% | 79,1% |
| Profit factor | 2,59 | 2,66 | 2,93 |
| Vincita media (€) | 3,06 € | 4,68 € | 8,30 € |
| Perdita media (€) | −4,47 € | −6,66 € | −10,71 € |
| Rapporto vincita/perdita | 0,68 | 0,70 | 0,78 |
| Expectancy per trade (€) | 1,48 € | 2,31 € | 4,33 € |
| Expectancy per trade (% conto) | 1,5% | 1,8% | 2,5% |
| Trade migliore (€) | 13,82 € | 20,73 € | 39,85 € |
| Trade peggiore (€) | −24,42 € | −46,02 € | −76,71 € |
| Max perdite consecutive | 3 | 3 | 3 |
| Durata media (giorni) | 6,24 | 6,24 | 6,24 |
| Spread+slippage pagati (€) | 3,78 € | 5,94 € | 10,01 € |
| Swap pagati (€) | 40,52 € | 61,61 € | 104,19 € |
| Saltati per lotto minimo | 0 | 0 | 0 |
| Saltati per margine | 0 | 0 | 0 |
| Chiusure forzate ESMA | 0 | 0 | 0 |

Per riprodurre: `python scripts/b_antimartingala.py dati/ . martingala`, `python scripts/b_martingala_finestre.py dati/ .` (circa 2 minuti) e `python scripts/report_b_martingala.py .`
