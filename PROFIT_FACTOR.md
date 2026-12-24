# La strategia con il profit factor più alto negli ultimi 5 anni

**Periodo:** 11/12/2021 – 10/12/2026. **Costi:** spread, slippage e swap inclusi.

> Non è una consulenza finanziaria: sono risultati passati di un backtest.

Il profit factor (PF) è la somma dei guadagni divisa per la somma delle perdite: sopra 1 la strategia guadagna.

## In breve

- **PF più alto: 3,36.** È RSI(2) sul Nasdaq 100, solo acquisti: 56 trade, 79% vincenti, 5 anni positivi su 5. Negli anni prima (2004–2021) il suo PF era 1,57.
- **PF più alto con almeno 100 trade: 2,69.** È quasi la stessa regola su Nasdaq 100 e S&P 500: 110 trade, 79% vincenti. Prima il PF era 1,90: è la più affidabile delle due.
- **PF alto non vuol dire più soldi:** su un conto da 50 € con rischio 2% la prima arriva a 114,82 €, la seconda a 145,75 €.

## Le regole

I segnali si leggono alla chiusura giornaliera (17:00 di New York) e si opera all'apertura dopo. Nessuno stop.

| | Strategia A (PF più alto) | Strategia B (più trade) |
|---|---|---|
| Strumenti | Nasdaq 100 | Nasdaq 100 e S&P 500 |
| Compra | RSI a 2 periodi sotto 15 e chiusura sopra la media a 100 giorni | uguale |
| Vende | chiusura sopra il massimo del giorno prima | RSI a 2 periodi sopra 70 |

## Come ho cercato

- 71 varianti di strategie: RSI(2), IBS, Double 7, Bollinger, chiusure in calo, trend Donchian, medie mobili, momentum, fine mese, ORB e overnight.
- 31 CFD (17 indici, 5 metalli, petrolio, 4 valute, 4 crypto), da soli e in 8 gruppi: 2.510 combinazioni. ORB e overnight solo su Nasdaq e S&P 500.
- Almeno 50 trade in 5 anni: restano 823 combinazioni. Senza questo limite vincono strategie con 1–10 trade tutti positivi, con PF "infinito" che non dice niente.
- In questa ricerca ogni trade rischia la stessa cifra (1 ATR a 20 giorni). Gli "anni positivi" vanno da dicembre a dicembre.

## I PF più alti con almeno 50 trade

| Strategia | Mercato | PF 5 anni | Trade | Vincenti | Anni positivi | PF prima del 2021 |
|---|---|---|---|---|---|---|
| RSI(2) < 15, sopra SMA100, esce chiusura > massimo di ieri | Nasdaq 100 | 3,36 | 56 | 79% | 5 su 5 | 1,57 |
| RSI(2) long sotto 10 e short sopra 90 | Russell 2000 | 3,08 | 56 | 77% | 5 su 5 | 1,27 |
| RSI(2) < 20, sopra SMA100, esce chiusura > massimo di ieri | Nasdaq 100 | 2,89 | 65 | 78% | 5 su 5 | 1,56 |
| Sotto la banda di Bollinger 20/2.5, sopra SMA200, esce alla media | Tutti i 17 indici | 2,74 | 99 | 77% | 5 su 5 | 1,89 |
| RSI(2) < 5, sopra SMA100, esce chiusura > massimo di ieri | 4 indici USA | 2,73 | 68 | 82% | 5 su 5 | 2,08 |
| RSI(2) < 15, sopra SMA100, esce RSI > 70 | S&P 500 | 2,71 | 57 | 81% | 5 su 5 | 1,95 |
| RSI(2) < 15, sopra SMA100, esce RSI > 70 | S&P 500 + Nasdaq | 2,69 | 110 | 79% | 5 su 5 | 1,90 |
| RSI(2) < 15, sopra SMA100, esce RSI > 70 | Nasdaq 100 | 2,68 | 53 | 77% | 5 su 5 | 1,85 |
| RSI(2) < 5, sopra SMA100, esce chiusura > massimo di ieri | 3 indici USA | 2,64 | 55 | 85% | 5 su 5 | 1,97 |
| RSI(2) < 15, sopra SMA200, esce chiusura > massimo di ieri | Nasdaq 100 | 2,60 | 65 | 77% | 4 su 5 | 1,71 |
| RSI(2) < 15, sopra SMA100, esce chiusura > massimo di ieri | S&P 500 + Nasdaq | 2,60 | 112 | 77% | 5 su 5 | 1,65 |
| Sotto la banda di Bollinger 20/2.5, sopra SMA200, esce alla media | Tutti i 31 CFD | 2,58 | 140 | 73% | 5 su 5 | 1,66 |
| RSI(2) < 10, sopra SMA100, esce chiusura > massimo di ieri | S&P 500 + Nasdaq | 2,53 | 77 | 78% | 5 su 5 | 1,80 |
| RSI(2) < 10, sopra SMA100, esce RSI > 70 | S&P 500 + Nasdaq | 2,51 | 77 | 83% | 5 su 5 | 2,32 |
| RSI(2) < 5, sopra SMA100, esce RSI > 70 | 4 indici USA | 2,49 | 68 | 81% | 4 su 5 | 2,60 |

## Conto da 50 €, ultimi 5 anni

Con lotti minimi da micro-contratto (0,01), margine ESMA ed effetto composto.

| Metrica | A, rischio 2% | A, rischio 4% | B, rischio 2% | B, rischio 4% |
|---|---|---|---|---|
| Capitale finale (€) | 114,82 € | 117,31 € | 145,75 € | 213,17 € |
| Guadagno netto (€) | 64,82 € | 67,31 € | 95,75 € | 163,17 € |
| Rendimento totale | 129,6% | 134,6% | 191,5% | 326,3% |
| Rendimento annuo composto (CAGR) | 18,1% | 18,6% | 23,9% | 33,6% |
| Volatilità annua | 17,2% | 16,8% | 25,7% | 35,3% |
| Sharpe | 1,03 | 1,07 | 0,94 | 0,98 |
| Sortino | 1,63 | 1,71 | 1,42 | 1,49 |
| Max drawdown | −22,5% | −22,0% | −34,4% | −42,2% |
| Max drawdown (€) | −23,34 € | −23,34 € | −37,40 € | −56,54 € |
| Calmar (CAGR / max DD) | 0,80 | 0,85 | 0,69 | 0,80 |
| Durata max drawdown (giorni) | 259 | 259 | 366 | 394 |
| Mesi positivi | 50,8% | 52,5% | 60,7% | 57,4% |
| Mese migliore | 10,1% | 9,7% | 16,8% | 19,4% |
| Mese peggiore | −10,7% | −10,5% | −18,6% | −24,2% |
| Trade | 55 | 56 | 109 | 110 |
| Saltati per lotto minimo | 1 | 0 | 1 | 0 |
| Saltati per margine | 0 | 0 | 0 | 0 |
| Chiusure forzate ESMA | 0 | 0 | 0 | 0 |
| Trade al mese | 0,96 | 0,97 | 1,87 | 1,89 |
| Win rate | 78,2% | 78,6% | 78,9% | 79,1% |
| Profit factor | 2,69 | 2,75 | 2,50 | 2,59 |
| Vincita media (€) | 2,40 € | 2,40 € | 1,86 € | 3,06 € |
| Perdita media (€) | −3,20 € | −3,20 € | −2,78 € | −4,47 € |
| Rapporto vincita/perdita | 0,75 | 0,75 | 0,67 | 0,68 |
| Expectancy per trade (€) | 1,18 € | 1,20 € | 0,88 € | 1,48 € |
| Expectancy per trade (% conto) | 1,6% | 1,6% | 1,1% | 1,5% |
| Trade migliore (€) | 5,83 € | 5,83 € | 10,20 € | 13,82 € |
| Trade peggiore (€) | −18,04 € | −18,04 € | −18,04 € | −24,42 € |
| Max perdite consecutive | 2 | 2 | 3 | 3 |
| Durata media (giorni) | 5,51 | 5,43 | 6,28 | 6,24 |
| Spread+slippage pagati (€) | 0,96 € | 0,97 € | 1,92 € | 3,78 € |
| Swap pagati (€) | 11,06 € | 11,07 € | 21,82 € | 40,52 € |

Il PF del conto è diverso da quello della ricerca (3,36 e 2,69) perché il conto cresce e i trade più recenti pesano di più. All'1% con 50 € la strategia A non apre nessun trade: il lotto minimo è troppo grande. Per lo stesso motivo al 2% e al 4% fa quasi gli stessi risultati: apre quasi sempre il lotto minimo, e il rischio vero è più alto del 2%.

Nel 2022 il conto è quasi fermo perché gli indici erano sotto la media a 100 giorni e la strategia non comprava.

### Capitale a fine anno

| Anno | A 2% | A 4% | B 2% | B 4% |
|---|---|---|---|---|
| 2021 (dall'11/12) | 50,00 € | 52,49 € | 51,02 € | 56,32 € |
| 2022 | 49,94 € | 52,42 € | 50,91 € | 53,64 € |
| 2023 | 64,95 € | 67,43 € | 64,92 € | 67,92 € |
| 2024 | 94,75 € | 97,24 € | 96,34 € | 118,62 € |
| 2025 | 105,91 € | 108,40 € | 108,74 € | 143,85 € |
| 2026 (fino al 10/12) | 114,82 € | 117,31 € | 145,75 € | 213,17 € |

### Altri periodi e capitali

| Strategia | Rischio | Ultimo anno (50 €) | 3 anni (50 €) | 5 anni (50 €) | 5 anni (100 €) | 22 anni (50 €) | Calo 22 anni | Chiusure forzate 22 anni |
|---|---|---|---|---|---|---|---|---|
| A | 2% | 52,42 € | 90,09 € | 114,82 € | 167,31 € | 169,17 € | −22% | 0 |
| A | 4% | 60,68 € | 99,88 € | 117,31 € | 215,11 € | 506,57 € | −45% | 0 |
| A | 6% | 60,68 € | 107,04 € | 147,32 € | 353,52 € | 1.173 € | −64% | 0 |
| B | 1% | 55,84 € | 62,41 € | 64,00 € | 172,75 € | 239,07 € | −23% | 0 |
| B | 2% | 59,52 € | 108,89 € | 145,75 € | 230,56 € | 818,58 € | −41% | 0 |
| B | 4% | 93,71 € | 168,69 € | 213,17 € | 418,25 € | 9.283 € | −76% | 0 |
| B | 6% | 107,30 € | 182,88 € | 338,13 € | 716,53 € | 510,34 € | −99% | 5 |

## Quanto fidarsi del PF

- **I parametri vicini reggono.** Con soglia RSI da 12 a 20 e media da 75 a 150 giorni il PF della strategia A resta fra 2,22 e 3,42: non dipende da un solo numero fortunato.
- **Ma il PF più alto di ieri non resta il più alto.** Ho preso le 10 combinazioni migliori del 2016–2021: avevano un PF mediano di 2,99. Nei 5 anni dopo è sceso a 1,38, e 2 su 10 hanno perso.
- **Aspettati quindi un PF più vicino a quello lungo** (1,57 per A, 1,90 per B) che a 3,36.
- **Pochi trade:** A ne fa circa 11 l'anno, quindi basta qualche perdita per cambiare il PF. Il suo trade peggiore, a febbraio 2025, è costato 5 volte il rischio previsto.
- **Bollinger su 17 indici è una trappola:** ha PF 2,74, ma le posizioni si aprono tutte insieme nei crolli. Con 50 € e rischio 2% negli ultimi 3 anni subiva una chiusura forzata e finiva a 27,87 €.
- **Lotti:** servono micro-contratti. Con il minimo di molti broker MT4 (0,1 contratti) il Nasdaq a 25.914 punti chiede circa 130 $ di margine: con 50 € non si apre.

Il profit factor della strategia A è stato ricalcolato con un secondo programma scritto da zero: stesso numero di trade e stesso PF.

Per riprodurre: `python scripts/cerca_pf.py dati/ .`, `python scripts/pf_conto.py dati/ .` e `python scripts/report_pf.py dati/ .`
