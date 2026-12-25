# La strategia che ha guadagnato di più negli ultimi 2 anni

**Conto:** 50 €, 11/12/2024 – 10/12/2026, costi inclusi, micro-contratti da 0,01, margine ESMA.

> Non è una consulenza finanziaria: sono risultati passati di un backtest.

## In breve

- **La più redditizia è IBS sui 4 indici USA** (S&P 500, Nasdaq 100, Dow Jones, Russell 2000). Con rischio 6%: 50 € → 416,19 €, ma con un calo del 63%. Con rischio 4%: 323,07 €, calo del 50%.
- **Quel risultato è in buona parte fortuna:** cambiando solo l'ordine dei trade dello stesso giorno, la versione al 4% finisce di solito a 156,90 € e subisce una chiusura forzata nel 78% delle prove.
- **Su periodi lunghi non regge:** in 22 anni, al 4%, porta 50 € a 47,84 € con 8 chiusure forzate.
- **La strategia B al 4% negli stessi 2 anni:** 113,27 €, profit factor 2,47, calo del 57%. In 22 anni 9.283 € senza chiusure forzate.

## Le regole di IBS

IBS dice dove chiude la candela del giorno: (chiusura − minimo) / (massimo − minimo). Vicino a 0 ha chiuso sui minimi, vicino a 1 sui massimi.

- **Compra** se IBS è sotto 0,2 e il prezzo è sopra la media a 200 giorni.
- **Vende** quando IBS supera 0,8.
- Segnali alla chiusura giornaliera (17:00 di New York), operazione all'apertura dopo, solo acquisti, nessuno stop.

## Come ho cercato

Tutte le varianti già provate sui 31 CFD e sui gruppi, l'ORB, i portafogli RSI(2) da 11 e 13 strumenti e la strategia B con quattro regole di martingala: 844 combinazioni con almeno 20 trade e in guadagno prima dei costi, a 4 livelli di rischio (2, 4, 6 e 10%).

## Le 10 più redditizie, senza limiti

Una riga per combinazione, con il rischio che ha guadagnato di più.

| Strategia | Mercato | Rischio | Finale 2 anni | Calo | PF | Trade | Chiusure forzate |
|---|---|---|---|---|---|---|---|
| IBS < 0.2, sopra SMA200, esce IBS > 0.8 | 4 indici USA | 6% | 416,19 € | −63% | 1,33 | 181 | 0 |
| Incrocio medie 20/100 long e short | Tutti i 5 metalli | 4% | 326,30 € | −66% | 2,61 | 29 | 0 |
| RSI(2) < 10, sopra SMA200, esce RSI > 70 | S&P 500 + Nasdaq | 10% | 310,35 € | −69% | 3,54 | 43 | 1 |
| RSI(2) < 15, sopra SMA200, esce RSI > 70 | S&P 500 + Nasdaq | 10% | 282,29 € | −73% | 2,11 | 60 | 1 |
| IBS < 0.2, sopra SMA200, esce IBS > 0.8 | 3 indici USA | 6% | 276,22 € | −62% | 1,38 | 145 | 0 |
| Bollinger 20/2 long e short | S&P 500 | 10% | 259,09 € | −57% | 3,75 | 22 | 0 |
| RSI(2) < 20, sopra SMA100, esce chiusura > SMA10 | S&P 500 + Nasdaq | 10% | 252,05 € | −70% | 2,02 | 62 | 1 |
| RSI(2) < 15, sopra SMA200, esce chiusura > SMA10 | S&P 500 + Nasdaq | 10% | 249,65 € | −69% | 1,75 | 60 | 1 |
| Momentum 126 giorni long e short | Tutti i 5 metalli | 4% | 245,36 € | −80% | 4,48 | 23 | 0 |
| IBS < 0.2, sopra SMA200, esce chiusura > massimo di ieri | Nikkei 225 | 6% | 241,57 € | −27% | 3,40 | 41 | 0 |

## Le 10 più redditizie con calo entro il 50% e nessuna chiusura forzata

| Strategia | Mercato | Rischio | Finale 2 anni | Calo | PF | Trade | Chiusure forzate |
|---|---|---|---|---|---|---|---|
| IBS < 0.2, sopra SMA200, esce IBS > 0.8 | 4 indici USA | 4% | 323,07 € | −50% | 1,46 | 190 | 0 |
| IBS < 0.2, sopra SMA200, esce chiusura > massimo di ieri | Nikkei 225 | 6% | 241,57 € | −27% | 3,40 | 41 | 0 |
| RSI(2) < 10, sopra SMA200, esce chiusura > SMA5 | Nikkei 225 | 10% | 234,26 € | −15% | 10,69 | 21 | 0 |
| IBS < 0.2, sopra SMA200, esce IBS > 0.8 | Nikkei 225 | 6% | 233,73 € | −25% | 2,98 | 43 | 0 |
| RSI(2) long sotto 10 e short sopra 90 | Nikkei 225 | 6% | 232,99 € | −14% | 9,03 | 23 | 0 |
| IBS < 0.1, sopra SMA200, esce IBS > 0.8 | Nikkei 225 | 10% | 223,66 € | −26% | 3,74 | 31 | 0 |
| IBS < 0.1, sopra SMA200, esce chiusura > massimo di ieri | Nikkei 225 | 6% | 222,27 € | −26% | 3,75 | 30 | 0 |
| RSI(2) < 15, sopra SMA200, esce chiusura > SMA5 | Nikkei 225 | 10% | 215,87 € | −17% | 6,11 | 25 | 0 |
| RSI(2) < 20, sopra SMA100, esce chiusura > SMA5 | USD/JPY | 10% | 209,70 € | −27% | 656,47 | 20 | 0 |
| IBS < 0.2, sopra SMA200, esce IBS > 0.8 | S&P 500 + Nasdaq | 6% | 199,94 € | −48% | 1,51 | 98 | 0 |

Molte sono sul Nikkei, che in questi 2 anni è andato molto bene. Delle 9 controllate, 6 perdevano nei 2 anni prima e 7 perdevano su 22 anni (file `risultati/due_anni_periodi.csv`).

## Le stesse strategie in altri periodi

Sempre conti nuovi da 50 €.

| Strategia | 2 anni prima (12/2022–12/2024) | Ultimi 2 anni | Ultimo anno | 5 anni | 22 anni | Calo 22 anni | Chiusure forzate 22 anni |
|---|---|---|---|---|---|---|---|
| IBS 6% | 60,88 € | 416,19 € | 100,20 € | 108,56 € | 1,08 € | −98% | 13 |
| IBS 4% | 121,67 € | 323,07 € | 94,56 € | 119,08 € | 47,84 € | −97% | 8 |
| B 4% | 108,43 € | 113,27 € | 93,71 € | 213,17 € | 9.283 € | −76% | 0 |
| B 2% | 92,01 € | 91,83 € | 59,52 € | 145,75 € | 818,58 € | −41% | 0 |

## Quanto conta il caso

Ho cambiato 40 volte l'ordine in cui si aprono i trade dello stesso giorno, che decide chi trova margine libero:

| Strategia | Peggiore | Mediano | Migliore | Con chiusura forzata |
|---|---|---|---|---|
| IBS 6% | 33,12 € | 363,58 € | 528,85 € | 50% |
| IBS 4% | 146,97 € | 156,90 € | 323,59 € | 78% |
| B 4% | 113,27 € | 113,27 € | 113,27 € | 0% |
| B 2% | 91,83 € | 91,83 € | 91,83 € | 0% |

## Metriche complete, 2 anni

| Metrica | IBS 6% | IBS 4% | B 4% | B 2% |
|---|---|---|---|---|
| Capitale finale (€) | 416,19 € | 323,07 € | 113,27 € | 91,83 € |
| Guadagno netto (€) | 366,19 € | 273,07 € | 63,27 € | 41,83 € |
| Rendimento totale | 732,4% | 546,1% | 126,5% | 83,7% |
| Rendimento annuo composto (CAGR) | 188,7% | 154,4% | 50,6% | 35,5% |
| Volatilità annua | 157,0% | 100,0% | 55,1% | 31,6% |
| Sharpe | 1,36 | 1,38 | 1,00 | 1,09 |
| Sortino | 2,51 | 2,41 | 1,50 | 1,80 |
| Max drawdown | −62,8% | −49,8% | −56,6% | −16,3% |
| Max drawdown (€) | −449,27 € | −227,26 € | −37,42 € | −15,64 € |
| Calmar (CAGR / max DD) | 3,01 | 3,10 | 0,89 | 2,18 |
| Durata max drawdown (giorni) | 188 | 188 | 271 | 135 |
| Mesi positivi | 60,0% | 68,0% | 60,0% | 56,0% |
| Mese migliore | 65,7% | 43,1% | 27,0% | 17,5% |
| Mese peggiore | −26,6% | −25,3% | −32,8% | −6,3% |
| Trade | 181 | 190 | 48 | 41 |
| Trade al mese | 7,73 | 8,11 | 2,16 | 1,84 |
| Win rate | 73,5% | 74,7% | 81,2% | 80,5% |
| Profit factor | 1,33 | 1,46 | 2,47 | 3,50 |
| Vincita media (€) | 11,08 € | 6,07 € | 2,73 € | 1,77 € |
| Perdita media (€) | −23,07 € | −12,28 € | −4,79 € | −2,09 € |
| Rapporto vincita/perdita | 0,48 | 0,49 | 0,57 | 0,85 |
| Expectancy per trade (€) | 2,02 € | 1,44 € | 1,32 € | 1,02 € |
| Expectancy per trade (% conto) | 1,5% | 1,2% | 2,2% | 1,6% |
| Trade migliore (€) | 52,50 € | 29,50 € | 10,20 € | 10,20 € |
| Trade peggiore (€) | −96,07 € | −71,31 € | −18,04 € | −7,67 € |
| Max perdite consecutive | 4 | 4 | 2 | 2 |
| Durata media (giorni) | 4,72 | 4,65 | 6,79 | 6,61 |
| Spread+slippage pagati (€) | 29,33 € | 16,56 € | 1,30 € | 0,67 € |
| Swap pagati (€) | 220,48 € | 123,38 € | 14,29 € | 7,20 € |
| Saltati per lotto minimo | 0 | 0 | 0 | 7 |
| Saltati per margine | 10 | 1 | 0 | 0 |
| Chiusure forzate ESMA | 0 | 0 | 0 | 0 |

## Anno per anno

| Periodo | IBS 6% | IBS 4% | B 4% | B 2% |
|---|---|---|---|---|
| Dall'11/12 a fine 2024 | −16,1% (41,96 €) | +0,3% (50,16 €) | +7,1% (53,55 €) | +7,3% (53,66 €) |
| 2025 | +421,3% (218,74 €) | +307,5% (204,43 €) | +27,6% (68,35 €) | +34,5% (72,14 €) |
| 2026 fino al 10/12 | +90,3% (416,19 €) | +58,0% (323,07 €) | +65,7% (113,27 €) | +27,3% (91,83 €) |

## IBS 4%: quanto porta ogni indice

| Indice | Trade | Vincenti | Guadagno |
|---|---|---|---|
| S&P 500 | 47 | 70% | 80,98 € |
| Nasdaq 100 | 51 | 76% | 43,78 € |
| Dow Jones | 48 | 77% | 79,98 € |
| Russell 2000 | 44 | 75% | 68,33 € |

Per riprodurre: `python scripts/cerca_pf.py dati/ .`, `python scripts/due_anni.py dati/ .` (circa 2 minuti) e `python scripts/report_due_anni.py dati/ .`
