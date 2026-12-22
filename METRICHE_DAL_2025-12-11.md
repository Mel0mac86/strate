# Metriche complete: conto da 50 €, broker con micro-lotti

<!-- avviso-revisione -->
> **Avviso (dicembre 2026):** questo report è superato da [REVISIONE.md](REVISIONE.md). I risultati valgono solo per il 2023–2026, il periodo su cui le strategie sono state scelte: sul 2004–2023 non reggono. I numeri che includono l'ORB sono inoltre troppo ottimisti (quelli corretti sono in `risultati/corretti/`). **Da non usare per operare con soldi veri.**
<!-- /avviso-revisione -->

Periodo dal 11/12/2025 al 10/12/2026, conto nuovo da 50 € aperto il primo giorno. Prezzi OANDA, spread, slippage, swap, lotti minimi e margine ESMA reali,
come in [CONTO_50_EURO.md](CONTO_50_EURO.md). Ogni profitto o perdita è **netto** di tutti i costi.
Sharpe e Sortino sono calcolati sui rendimenti giornalieri, senza sottrarre il tasso privo di rischio.
Un trade ancora aperto alla fine del test è valutato al prezzo di chiusura del 10/12/2026.

> Non è una consulenza finanziaria: sono risultati passati di un backtest.

## RSI(2) mean reversion su indici

| Metrica | Prudente | Medio | Aggressivo |
|---|---|---|---|
| Capitale finale (€) | 58,31 € | 60,95 € | 79,98 € |
| Guadagno netto (€) | 8,31 € | 10,95 € | 29,98 € |
| Rendimento totale | 16,6% | 21,9% | 60,0% |
| Rendimento annuo composto (CAGR) | 16,7% | 22,0% | 60,2% |
| Volatilità annua | 6,8% | 20,5% | 92,8% |
| Sharpe | 2,25 | 1,04 | 0,93 |
| Sortino | 4,62 | 1,59 | 1,66 |
| Max drawdown | -2,4% | -11,5% | -43,7% |
| Max drawdown (€) | -1,27 € | -6,08 € | -47,72 € |
| Calmar (CAGR / max DD) | 7,06 | 1,91 | 1,38 |
| Durata max drawdown (giorni) | 79 | 97 | 189 |
| Mesi positivi | 69,2% | 69,2% | 76,9% |
| Mese migliore | 3,3% | 7,7% | 26,2% |
| Mese peggiore | 0,0% | -4,2% | -30,3% |
| Giorni con posizioni aperte | 19,3% | 35,1% | 46,3% |
| Trade | 15 | 26 | 55 |
| Trade al mese | 1,42 | 2,46 | 4,84 |
| Win rate | 100,0% | 88,5% | 72,7% |
| Profit factor | ∞ | 3,39 | 1,47 |
| Vincita media (€) | 0,55 € | 0,68 € | 2,34 € |
| Perdita media (€) | 0 | -1,53 € | -4,24 € |
| Rapporto vincita/perdita | ∞ | 0,44 | 0,55 |
| Expectancy per trade (€) | 0,55 € | 0,42 € | 0,55 € |
| Expectancy per trade (% conto) | 1,0% | 0,8% | 1,2% |
| Trade migliore (€) | 1,43 € | 2,70 € | 13,35 € |
| Trade peggiore (€) | 0,12 € | -2,76 € | -18,29 € |
| Max perdite consecutive | 0 | 1 | 2 |
| Durata media (giorni) | 3,53 | 4,50 | 5,05 |
| Spread+slippage pagati (€) | 0,11 € | 0,31 € | 1,16 € |
| Swap pagati (€) | 0,66 € | 2,34 € | 11,96 € |
| Costi / guadagno lordo | 8,6% | 19,5% | 30,4% |
| Trade saltati | 57 | 46 | 17 |
| Chiusure forzate ESMA | 0 | 0 | 0 |

## Opening Range Breakout 30 min Nasdaq

| Metrica | Prudente | Medio | Aggressivo |
|---|---|---|---|
| Capitale finale (€) | 47,22 € | 26,26 € | 34,88 € |
| Guadagno netto (€) | -2,78 € | -23,74 € | -15,12 € |
| Rendimento totale | -5,6% | -47,5% | -30,2% |
| Rendimento annuo composto (CAGR) | -5,6% | -47,6% | -30,3% |
| Volatilità annua | 16,8% | 35,1% | 55,5% |
| Sharpe | -0,25 | -1,49 | -0,29 |
| Sortino | -0,40 | -2,05 | -0,47 |
| Max drawdown | -17,0% | -60,7% | -53,5% |
| Max drawdown (€) | -9,69 € | -40,63 € | -39,49 € |
| Calmar (CAGR / max DD) | -0,33 | -0,78 | -0,57 |
| Durata max drawdown (giorni) | 220 | 226 | 224 |
| Mesi positivi | 30,8% | 30,8% | 38,5% |
| Mese migliore | 9,9% | 14,4% | 19,1% |
| Mese peggiore | -7,0% | -24,5% | -33,2% |
| Giorni con posizioni aperte | 23,9% | 69,9% | 91,5% |
| Trade | 62 | 182 | 238 |
| Trade al mese | 5,81 | 16,99 | 19,96 |
| Win rate | 43,5% | 45,1% | 46,6% |
| Profit factor | 0,91 | 0,79 | 0,91 |
| Vincita media (€) | 1,02 € | 1,08 € | 1,37 € |
| Perdita media (€) | -0,86 € | -1,13 € | -1,31 € |
| Rapporto vincita/perdita | 1,18 | 0,96 | 1,04 |
| Expectancy per trade (€) | -0,04 € | -0,13 € | -0,06 € |
| Expectancy per trade (% conto) | -0,1% | -0,3% | -0,1% |
| Trade migliore (€) | 3,43 € | 4,46 € | 9,37 € |
| Trade peggiore (€) | -1,32 € | -2,82 € | -3,43 € |
| Max perdite consecutive | 4 | 8 | 5 |
| Durata media (giorni) | 0,00 | 0,00 | 0,00 |
| Spread+slippage pagati (€) | 1,59 € | 4,63 € | 6,54 € |
| Swap pagati (€) | 0,00 € | 0,00 € | 0,00 € |
| Costi / guadagno lordo | – | – | – |
| Trade saltati | 182 | 62 | 6 |
| Chiusure forzate ESMA | 0 | 0 | 0 |

## ORB 30 min Nasdaq + take profit 1R (variante migliore)

| Metrica | Prudente | Medio | Aggressivo |
|---|---|---|---|
| Capitale finale (€) | 50,82 € | 59,06 € | 54,88 € |
| Guadagno netto (€) | 0,82 € | 9,06 € | 4,88 € |
| Rendimento totale | 1,6% | 18,1% | 9,8% |
| Rendimento annuo composto (CAGR) | 1,6% | 18,2% | 9,8% |
| Volatilità annua | 13,6% | 33,2% | 43,3% |
| Sharpe | 0,18 | 0,78 | 0,52 |
| Sortino | 0,26 | 1,16 | 0,76 |
| Max drawdown | -10,9% | -37,9% | -43,0% |
| Max drawdown (€) | -6,09 € | -26,22 € | -31,60 € |
| Calmar (CAGR / max DD) | 0,15 | 0,48 | 0,23 |
| Durata max drawdown (giorni) | 213 | 205 | 205 |
| Mesi positivi | 38,5% | 61,5% | 61,5% |
| Mese migliore | 7,4% | 17,6% | 16,4% |
| Mese peggiore | -5,3% | -19,0% | -26,0% |
| Giorni con posizioni aperte | 24,3% | 81,1% | 93,4% |
| Trade | 63 | 211 | 243 |
| Trade al mese | 5,90 | 17,74 | 20,32 |
| Win rate | 54,0% | 52,1% | 51,4% |
| Profit factor | 1,03 | 1,08 | 1,03 |
| Vincita media (€) | 0,80 € | 1,13 € | 1,31 € |
| Perdita media (€) | -0,91 € | -1,15 € | -1,35 € |
| Rapporto vincita/perdita | 0,88 | 0,99 | 0,97 |
| Expectancy per trade (€) | 0,01 € | 0,04 € | 0,02 € |
| Expectancy per trade (% conto) | 0,0% | 0,1% | 0,1% |
| Trade migliore (€) | 1,20 € | 2,83 € | 4,14 € |
| Trade peggiore (€) | -1,32 € | -2,84 € | -3,43 € |
| Max perdite consecutive | 4 | 5 | 5 |
| Durata media (giorni) | 0,00 | 0,00 | 0,00 |
| Spread+slippage pagati (€) | 1,60 € | 5,33 € | 6,63 € |
| Swap pagati (€) | 0,00 € | 0,00 € | 0,00 € |
| Costi / guadagno lordo | 66,1% | 37,0% | 57,6% |
| Trade saltati | 181 | 33 | 1 |
| Chiusure forzate ESMA | 0 | 0 | 0 |

## Trend following Donchian 55/20 oro e argento

| Metrica | Prudente | Medio | Aggressivo |
|---|---|---|---|
| Capitale finale (€) | 54,95 € | 51,89 € | 53,34 € |
| Guadagno netto (€) | 4,95 € | 1,89 € | 3,34 € |
| Rendimento totale | 9,9% | 3,8% | 6,7% |
| Rendimento annuo composto (CAGR) | 9,9% | 3,8% | 6,7% |
| Volatilità annua | 18,1% | 23,0% | 30,7% |
| Sharpe | 0,54 | 0,22 | 0,30 |
| Sortino | 0,68 | 0,27 | 0,37 |
| Max drawdown | -14,9% | -24,8% | -31,8% |
| Max drawdown (€) | -9,61 € | -17,11 € | -24,87 € |
| Calmar (CAGR / max DD) | 0,66 | 0,15 | 0,21 |
| Durata max drawdown (giorni) | 315 | 315 | 315 |
| Mesi positivi | 23,1% | 23,1% | 15,4% |
| Mese migliore | 11,2% | 13,1% | 16,9% |
| Mese peggiore | -6,9% | -6,8% | -6,7% |
| Giorni con posizioni aperte | 26,4% | 37,6% | 37,6% |
| Trade | 2 | 3 | 3 |
| Trade al mese | 0,62 | 0,31 | 0,31 |
| Win rate | 100,0% | 66,7% | 66,7% |
| Profit factor | ∞ | 1,50 | 1,88 |
| Vincita media (€) | 2,47 € | 2,84 € | 3,56 € |
| Perdita media (€) | 0 | -3,78 € | -3,78 € |
| Rapporto vincita/perdita | ∞ | 0,75 | 0,94 |
| Expectancy per trade (€) | 2,47 € | 0,63 € | 1,11 € |
| Expectancy per trade (% conto) | 4,9% | 1,5% | 2,5% |
| Trade migliore (€) | 4,23 € | 4,23 € | 4,23 € |
| Trade peggiore (€) | 0,72 € | -3,78 € | -3,78 € |
| Max perdite consecutive | 0 | 1 | 1 |
| Durata media (giorni) | 77,50 | 65,00 | 65,00 |
| Spread+slippage pagati (€) | 0,01 € | 0,02 € | 0,02 € |
| Swap pagati (€) | 0,79 € | 1,15 € | 1,29 € |
| Costi / guadagno lordo | 14,0% | 38,2% | 28,3% |
| Trade saltati | 1 | 0 | 0 |
| Chiusure forzate ESMA | 0 | 0 | 0 |

## Momentum 12 mesi multi-asset

| Metrica | Prudente | Medio | Aggressivo |
|---|---|---|---|
| Capitale finale (€) | 49,30 € | 46,77 € | 40,26 € |
| Guadagno netto (€) | -0,70 € | -3,23 € | -9,74 € |
| Rendimento totale | -1,4% | -6,5% | -19,5% |
| Rendimento annuo composto (CAGR) | -1,4% | -6,5% | -19,5% |
| Volatilità annua | 2,7% | 13,0% | 30,9% |
| Sharpe | -0,50 | -0,46 | -0,56 |
| Sortino | -0,71 | -0,60 | -0,74 |
| Max drawdown | -3,6% | -17,7% | -41,8% |
| Max drawdown (€) | -1,83 € | -9,99 € | -28,51 € |
| Calmar (CAGR / max DD) | -0,39 | -0,37 | -0,47 |
| Durata max drawdown (giorni) | 316 | 315 | 315 |
| Mesi positivi | 53,8% | 61,5% | 53,8% |
| Mese migliore | 1,4% | 4,4% | 15,4% |
| Mese peggiore | -1,4% | -7,8% | -17,5% |
| Giorni con posizioni aperte | 99,6% | 99,6% | 99,6% |
| Trade | 7 | 9 | 10 |
| Trade al mese | 0,59 | 0,75 | 0,84 |
| Win rate | 42,9% | 44,4% | 40,0% |
| Profit factor | 0,37 | 0,27 | 0,20 |
| Vincita media (€) | 0,14 € | 0,30 € | 0,60 € |
| Perdita media (€) | -0,28 € | -0,89 € | -2,02 € |
| Rapporto vincita/perdita | 0,49 | 0,34 | 0,30 |
| Expectancy per trade (€) | -0,10 € | -0,36 € | -0,97 € |
| Expectancy per trade (% conto) | -0,2% | -0,7% | -2,1% |
| Trade migliore (€) | 0,36 € | 0,81 € | 1,88 € |
| Trade peggiore (€) | -0,47 € | -2,17 € | -5,53 € |
| Max perdite consecutive | 4 | 5 | 6 |
| Durata media (giorni) | 164,29 | 198,67 | 211,40 |
| Spread+slippage pagati (€) | 0,01 € | 0,03 € | 0,06 € |
| Swap pagati (€) | 0,21 € | 1,19 € | 3,79 € |
| Costi / guadagno lordo | – | – | – |
| Trade saltati | 9 | 7 | 6 |
| Chiusure forzate ESMA | 0 | 0 | 0 |

## Unite: RSI(2) + ORB + Trend, rischi sommati (consigliata)

| Metrica | Prudente | Medio | Aggressivo |
|---|---|---|---|
| Capitale finale (€) | 50,62 € | 32,47 € | 85,91 € |
| Guadagno netto (€) | 0,62 € | -17,53 € | 35,91 € |
| Rendimento totale | 1,2% | -35,1% | 71,8% |
| Rendimento annuo composto (CAGR) | 1,2% | -35,2% | 72,1% |
| Volatilità annua | 25,4% | 52,0% | 94,5% |
| Sharpe | 0,13 | -0,49 | 1,03 |
| Sortino | 0,19 | -0,68 | 1,77 |
| Max drawdown | -24,9% | -59,3% | -42,2% |
| Max drawdown (€) | -16,33 € | -44,10 € | -47,36 € |
| Calmar (CAGR / max DD) | 0,05 | -0,59 | 1,71 |
| Durata max drawdown (giorni) | 315 | 282 | 176 |
| Mesi positivi | 38,5% | 38,5% | 61,5% |
| Mese migliore | 12,7% | 19,5% | 46,2% |
| Mese peggiore | -10,2% | -20,5% | -28,6% |
| Giorni con posizioni aperte | 56,8% | 83,0% | 97,3% |
| Trade | 104 | 221 | 303 |
| Trade al mese | 9,62 | 19,73 | 25,34 |
| Win rate | 50,0% | 51,1% | 52,5% |
| Profit factor | 1,01 | 0,87 | 1,12 |
| Vincita media (€) | 0,94 € | 1,06 € | 2,03 € |
| Perdita media (€) | -0,93 € | -1,27 € | -2,00 € |
| Rapporto vincita/perdita | 1,01 | 0,83 | 1,02 |
| Expectancy per trade (€) | 0,01 € | -0,08 € | 0,12 € |
| Expectancy per trade (% conto) | 0,0% | -0,1% | 0,3% |
| Trade migliore (€) | 4,23 € | 4,46 € | 13,35 € |
| Trade peggiore (€) | -1,50 € | -10,36 € | -18,29 € |
| Max perdite consecutive | 7 | 7 | 5 |
| Durata media (giorni) | 2,00 | 1,45 | 1,57 |
| Spread+slippage pagati (€) | 2,36 € | 5,20 € | 10,06 € |
| Swap pagati (€) | 1,46 € | 3,71 € | 13,72 € |
| Costi / guadagno lordo | 86,1% | – | 39,8% |
| Trade saltati | 215 | 98 | 16 |
| Chiusure forzate ESMA | 0 | 0 | 0 |

## Unite: tutte e 4, rischi sommati

| Metrica | Prudente | Medio | Aggressivo |
|---|---|---|---|
| Capitale finale (€) | 47,65 € | 27,77 € | 84,04 € |
| Guadagno netto (€) | -2,35 € | -22,23 € | 34,04 € |
| Rendimento totale | -4,7% | -44,5% | 68,1% |
| Rendimento annuo composto (CAGR) | -4,7% | -44,6% | 68,4% |
| Volatilità annua | 25,5% | 53,6% | 99,1% |
| Sharpe | -0,10 | -0,75 | 0,99 |
| Sortino | -0,14 | -1,02 | 1,69 |
| Max drawdown | -29,3% | -64,5% | -49,9% |
| Max drawdown (€) | -19,73 € | -50,03 € | -62,40 € |
| Calmar (CAGR / max DD) | -0,16 | -0,69 | 1,37 |
| Durata max drawdown (giorni) | 217 | 282 | 176 |
| Mesi positivi | 46,2% | 38,5% | 61,5% |
| Mese migliore | 13,7% | 19,8% | 56,8% |
| Mese peggiore | -13,0% | -19,9% | -30,0% |
| Giorni con posizioni aperte | 99,6% | 99,6% | 99,6% |
| Trade | 112 | 230 | 310 |
| Trade al mese | 9,37 | 19,23 | 25,92 |
| Win rate | 49,1% | 50,4% | 52,3% |
| Profit factor | 0,95 | 0,84 | 1,11 |
| Vincita media (€) | 0,86 € | 1,03 € | 2,19 € |
| Perdita media (€) | -0,87 € | -1,25 € | -2,17 € |
| Rapporto vincita/perdita | 0,99 | 0,83 | 1,01 |
| Expectancy per trade (€) | -0,02 € | -0,10 € | 0,11 € |
| Expectancy per trade (% conto) | -0,0% | -0,2% | 0,2% |
| Trade migliore (€) | 4,23 € | 4,46 € | 13,35 € |
| Trade peggiore (€) | -1,50 € | -10,36 € | -18,29 € |
| Max perdite consecutive | 7 | 8 | 6 |
| Durata media (giorni) | 14,65 | 9,17 | 8,36 |
| Spread+slippage pagati (€) | 2,37 € | 5,22 € | 11,30 € |
| Swap pagati (€) | 2,05 € | 4,85 € | 18,69 € |
| Costi / guadagno lordo | 213,3% | – | 46,8% |
| Trade saltati | 223 | 105 | 25 |
| Chiusure forzate ESMA | 0 | 0 | 0 |

## Unite: tutte e 4, rischio totale uguale

| Metrica | Prudente | Medio | Aggressivo |
|---|---|---|---|
| Capitale finale (€) | 51,12 € | 43,14 € | 28,39 € |
| Guadagno netto (€) | 1,12 € | -6,86 € | -21,61 € |
| Rendimento totale | 2,2% | -13,7% | -43,2% |
| Rendimento annuo composto (CAGR) | 2,2% | -13,8% | -43,3% |
| Volatilità annua | 7,7% | 27,2% | 54,9% |
| Sharpe | 0,28 | -0,43 | -0,68 |
| Sortino | 0,34 | -0,60 | -0,93 |
| Max drawdown | -9,1% | -35,8% | -63,9% |
| Max drawdown (€) | -5,04 € | -23,97 € | -49,69 € |
| Calmar (CAGR / max DD) | 0,25 | -0,38 | -0,68 |
| Durata max drawdown (giorni) | 315 | 315 | 282 |
| Mesi positivi | 46,2% | 46,2% | 38,5% |
| Mese migliore | 3,7% | 14,3% | 19,7% |
| Mese peggiore | -2,3% | -13,1% | -20,0% |
| Giorni con posizioni aperte | 99,6% | 99,6% | 99,6% |
| Trade | 14 | 118 | 238 |
| Trade al mese | 1,17 | 9,87 | 19,90 |
| Win rate | 57,1% | 49,2% | 50,4% |
| Profit factor | 1,84 | 0,88 | 0,86 |
| Vincita media (€) | 0,31 € | 0,83 € | 1,07 € |
| Perdita media (€) | -0,22 € | -0,92 € | -1,28 € |
| Rapporto vincita/perdita | 1,38 | 0,91 | 0,84 |
| Expectancy per trade (€) | 0,08 € | -0,06 € | -0,09 € |
| Expectancy per trade (% conto) | 0,2% | -0,1% | -0,2% |
| Trade migliore (€) | 0,87 € | 4,23 € | 6,50 € |
| Trade peggiore (€) | -0,69 € | -1,58 € | -10,36 € |
| Max perdite consecutive | 3 | 6 | 6 |
| Durata media (giorni) | 87,07 | 13,91 | 8,86 |
| Spread+slippage pagati (€) | 0,09 € | 2,53 € | 5,44 € |
| Swap pagati (€) | 0,30 € | 2,04 € | 4,89 € |
| Costi / guadagno lordo | 25,9% | – | – |
| Trade saltati | 321 | 217 | 97 |
| Chiusure forzate ESMA | 0 | 0 | 0 |

## Configurazione consigliata (RSI(2) + ORB + Trend, rischio medio): il dettaglio

### Contributo di ogni strategia

| Strategia | Trade | Win rate | Profit factor | Vincita media | Perdita media | P&L netto | Swap pagati |
|---|---|---|---|---|---|---|---|
| RSI(2) indici | 27 | 85,2% | 1,20 | 0,78 € | -3,73 € | 3,06 € | 2,56 € |
| ORB Nasdaq | 191 | 46,1% | 0,81 | 1,09 € | -1,15 € | -22,47 € | 0,00 € |
| Trend oro/argento | 3 | 66,7% | 1,50 | 2,84 € | -3,78 € | 1,89 € | 1,15 € |

### Strumenti

| Strumento | Trade | Win rate | P&L netto |
|---|---|---|---|
| DE30 | 3 | 33,3% | -8,03 € |
| NAS100 | 192 | 46,4% | -21,30 € |
| SPX500 | 14 | 100,0% | 7,90 € |
| UK100 | 9 | 77,8% | 2,01 € |
| XAGUSD | 1 | 100,0% | 1,45 € |
| XAUUSD | 2 | 50,0% | 0,44 € |

### Rendimento mese per mese

| Anno | Gen | Feb | Mar | Apr | Mag | Giu | Lug | Ago | Set | Ott | Nov | Dic | Anno | Saldo a fine anno |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 2025 |  |  |  |  |  |  |  |  |  |  |  | +5,9% | **+5,9%** | 52,93 € |
| 2026 | +15,3% | +19,5% | -20,5% | +6,3% | -7,3% | -3,7% | -19,0% | -12,4% | -4,4% | -15,2% | +2,6% | +0,0% | **-38,6%** | 32,47 € |

### Glossario

- **CAGR**: rendimento annuo composto.
- **Volatilità**: quanto oscilla il conto in un anno.
- **Sharpe**: rendimento diviso per volatilità; sopra 1 è buono.
- **Sortino**: come lo Sharpe, ma conta solo le oscillazioni al ribasso.
- **Max drawdown**: la perdita massima da un picco del conto.
- **Calmar**: CAGR diviso per il max drawdown.
- **Profit factor**: somma dei guadagni divisa per la somma delle perdite; sopra 1 si guadagna.
- **Expectancy**: guadagno medio per trade.
- **Rapporto vincita/perdita**: vincita media divisa per perdita media.
- **Trade saltati**: trade non eseguiti perché sotto il lotto minimo o senza margine sufficiente.
