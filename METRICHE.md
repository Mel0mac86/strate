# Metriche complete: conto da 50 €, broker con micro-lotti

<!-- avviso-revisione -->
> **Avviso (dicembre 2026):** questo report è superato da [REVISIONE.md](REVISIONE.md). I risultati valgono solo per il 2023–2026, il periodo su cui le strategie sono state scelte: sul 2004–2023 non reggono. I numeri che includono l'ORB sono inoltre troppo ottimisti (quelli corretti sono in `risultati/corretti/`). **Da non usare per operare con soldi veri.**
<!-- /avviso-revisione -->

Periodo dall'11/12/2023 al 10/12/2026. Prezzi OANDA, spread, slippage, swap, lotti minimi e margine ESMA reali,
come in [CONTO_50_EURO.md](CONTO_50_EURO.md). Ogni profitto o perdita è **netto** di tutti i costi.
Sharpe e Sortino sono calcolati sui rendimenti giornalieri, senza sottrarre il tasso privo di rischio.
Un trade ancora aperto alla fine del test è valutato al prezzo di chiusura del 10/12/2026.

> Non è una consulenza finanziaria: sono risultati passati di un backtest.

## RSI(2) mean reversion su indici

| Metrica | Prudente | Medio | Aggressivo |
|---|---|---|---|
| Capitale finale (€) | 65,66 € | 97,31 € | 273,23 € |
| Guadagno netto (€) | 15,66 € | 47,31 € | 223,23 € |
| Rendimento totale | 31,3% | 94,6% | 446,5% |
| Rendimento annuo composto (CAGR) | 9,5% | 24,9% | 76,2% |
| Volatilità annua | 9,3% | 26,9% | 84,5% |
| Sharpe | 0,99 | 0,94 | 1,00 |
| Sortino | 1,46 | 1,53 | 1,89 |
| Max drawdown | -9,9% | -18,8% | -69,4% |
| Max drawdown (€) | -5,67 € | -17,21 € | -80,89 € |
| Calmar (CAGR / max DD) | 0,96 | 1,32 | 1,10 |
| Durata max drawdown (giorni) | 225 | 183 | 316 |
| Mesi positivi | 64,9% | 70,3% | 73,0% |
| Mese migliore | 3,5% | 14,9% | 34,9% |
| Mese peggiore | -5,7% | -12,4% | -24,5% |
| Giorni con posizioni aperte | 24,2% | 35,8% | 44,7% |
| Trade | 56 | 108 | 178 |
| Trade al mese | 1,65 | 3,11 | 5,01 |
| Win rate | 83,9% | 78,7% | 71,9% |
| Profit factor | 2,87 | 1,90 | 2,00 |
| Vincita media (€) | 0,51 € | 1,17 € | 3,48 € |
| Perdita media (€) | -0,93 € | -2,28 € | -4,45 € |
| Rapporto vincita/perdita | 0,55 | 0,52 | 0,78 |
| Expectancy per trade (€) | 0,28 € | 0,44 € | 1,25 € |
| Expectancy per trade (% conto) | 0,5% | 0,7% | 1,2% |
| Trade migliore (€) | 1,43 € | 7,83 € | 21,54 € |
| Trade peggiore (€) | -3,97 € | -10,39 € | -20,79 € |
| Max perdite consecutive | 2 | 3 | 4 |
| Durata media (giorni) | 4,61 | 4,81 | 4,99 |
| Spread+slippage pagati (€) | 0,59 € | 1,64 € | 6,98 € |
| Swap pagati (€) | 3,87 € | 13,31 € | 53,38 € |
| Costi / guadagno lordo | 22,2% | 24,0% | 21,3% |
| Trade saltati | 134 | 82 | 12 |
| Chiusure forzate ESMA | 0 | 0 | 0 |

## Opening Range Breakout 30 min Nasdaq

| Metrica | Prudente | Medio | Aggressivo |
|---|---|---|---|
| Capitale finale (€) | 77,19 € | 100,41 € | 128,93 € |
| Guadagno netto (€) | 27,19 € | 50,41 € | 78,93 € |
| Rendimento totale | 54,4% | 100,8% | 157,9% |
| Rendimento annuo composto (CAGR) | 15,6% | 26,2% | 37,2% |
| Volatilità annua | 23,5% | 29,3% | 52,4% |
| Sharpe | 0,70 | 0,90 | 0,83 |
| Sortino | 1,23 | 1,73 | 1,58 |
| Max drawdown | -22,5% | -30,0% | -48,8% |
| Max drawdown (€) | -22,17 € | -38,76 € | -111,96 € |
| Calmar (CAGR / max DD) | 0,69 | 0,87 | 0,76 |
| Durata max drawdown (giorni) | 338 | 342 | 368 |
| Mesi positivi | 48,6% | 54,1% | 54,1% |
| Mese migliore | 25,0% | 24,9% | 54,7% |
| Mese peggiore | -9,2% | -17,1% | -21,0% |
| Giorni con posizioni aperte | 80,9% | 94,6% | 95,0% |
| Trade | 629 | 735 | 738 |
| Trade al mese | 17,86 | 20,43 | 20,52 |
| Win rate | 46,9% | 46,8% | 47,0% |
| Profit factor | 1,09 | 1,12 | 1,07 |
| Vincita media (€) | 1,07 € | 1,36 € | 3,61 € |
| Perdita media (€) | -0,87 € | -1,07 € | -3,00 € |
| Rapporto vincita/perdita | 1,24 | 1,27 | 1,20 |
| Expectancy per trade (€) | 0,04 € | 0,07 € | 0,11 € |
| Expectancy per trade (% conto) | 0,1% | 0,1% | 0,2% |
| Trade migliore (€) | 7,62 € | 15,55 € | 45,70 € |
| Trade peggiore (€) | -2,13 € | -3,43 € | -7,25 € |
| Max perdite consecutive | 7 | 5 | 5 |
| Durata media (giorni) | 0,00 | 0,00 | 0,00 |
| Spread+slippage pagati (€) | 16,66 € | 22,44 € | 65,00 € |
| Swap pagati (€) | 0,00 € | 0,00 € | 0,00 € |
| Costi / guadagno lordo | 38,0% | 30,8% | 45,2% |
| Trade saltati | 109 | 3 | 0 |
| Chiusure forzate ESMA | 0 | 0 | 0 |

## ORB 30 min Nasdaq + take profit 1R (variante migliore)

| Metrica | Prudente | Medio | Aggressivo |
|---|---|---|---|
| Capitale finale (€) | 82,07 € | 85,95 € | 142,84 € |
| Guadagno netto (€) | 32,07 € | 35,95 € | 92,84 € |
| Rendimento totale | 64,1% | 71,9% | 185,7% |
| Rendimento annuo composto (CAGR) | 18,0% | 19,8% | 41,9% |
| Volatilità annua | 18,7% | 23,0% | 36,2% |
| Sharpe | 0,93 | 0,86 | 1,11 |
| Sortino | 1,35 | 1,24 | 1,62 |
| Max drawdown | -21,3% | -28,7% | -37,0% |
| Max drawdown (€) | -19,96 € | -31,60 € | -62,29 € |
| Calmar (CAGR / max DD) | 0,84 | 0,69 | 1,13 |
| Durata max drawdown (giorni) | 212 | 205 | 205 |
| Mesi positivi | 67,6% | 62,2% | 62,2% |
| Mese migliore | 10,3% | 13,5% | 24,2% |
| Mese peggiore | -10,5% | -16,0% | -18,7% |
| Giorni con posizioni aperte | 78,6% | 94,1% | 95,0% |
| Trade | 611 | 731 | 738 |
| Trade al mese | 17,35 | 20,34 | 20,52 |
| Win rate | 54,8% | 54,0% | 54,3% |
| Profit factor | 1,13 | 1,10 | 1,12 |
| Vincita media (€) | 0,83 € | 0,99 € | 2,15 € |
| Perdita media (€) | -0,89 € | -1,06 € | -2,28 € |
| Rapporto vincita/perdita | 0,93 | 0,94 | 0,94 |
| Expectancy per trade (€) | 0,05 € | 0,05 € | 0,13 € |
| Expectancy per trade (% conto) | 0,1% | 0,1% | 0,2% |
| Trade migliore (€) | 1,96 € | 4,07 € | 6,24 € |
| Trade peggiore (€) | -1,95 € | -3,43 € | -5,27 € |
| Max perdite consecutive | 7 | 5 | 5 |
| Durata media (giorni) | 0,00 | 0,00 | 0,00 |
| Spread+slippage pagati (€) | 16,02 € | 20,87 € | 49,31 € |
| Swap pagati (€) | 0,00 € | 0,00 € | 0,00 € |
| Costi / guadagno lordo | 33,3% | 36,7% | 34,7% |
| Trade saltati | 127 | 7 | 0 |
| Chiusure forzate ESMA | 0 | 0 | 0 |

## Trend following Donchian 55/20 oro e argento

| Metrica | Prudente | Medio | Aggressivo |
|---|---|---|---|
| Capitale finale (€) | 69,11 € | 77,85 € | 121,23 € |
| Guadagno netto (€) | 19,11 € | 27,85 € | 71,23 € |
| Rendimento totale | 38,2% | 55,7% | 142,5% |
| Rendimento annuo composto (CAGR) | 11,4% | 15,9% | 34,4% |
| Volatilità annua | 15,0% | 20,5% | 33,9% |
| Sharpe | 0,79 | 0,82 | 1,04 |
| Sortino | 1,01 | 1,05 | 1,40 |
| Max drawdown | -23,3% | -29,5% | -38,1% |
| Max drawdown (€) | -20,99 € | -32,63 € | -74,64 € |
| Calmar (CAGR / max DD) | 0,49 | 0,54 | 0,90 |
| Durata max drawdown (giorni) | 315 | 477 | 330 |
| Mesi positivi | 48,6% | 48,6% | 48,6% |
| Mese migliore | 11,5% | 14,4% | 25,4% |
| Mese peggiore | -5,3% | -4,8% | -9,4% |
| Giorni con posizioni aperte | 64,8% | 64,8% | 64,8% |
| Trade | 11 | 11 | 11 |
| Trade al mese | 0,33 | 0,33 | 0,33 |
| Win rate | 54,5% | 54,5% | 54,5% |
| Profit factor | 4,20 | 4,35 | 4,95 |
| Vincita media (€) | 4,18 € | 6,03 € | 14,87 € |
| Perdita media (€) | -1,20 € | -1,66 € | -3,60 € |
| Rapporto vincita/perdita | 3,50 | 3,63 | 4,13 |
| Expectancy per trade (€) | 1,74 € | 2,53 € | 6,48 € |
| Expectancy per trade (% conto) | 3,4% | 4,9% | 11,2% |
| Trade migliore (€) | 10,01 € | 17,45 € | 37,82 € |
| Trade peggiore (€) | -3,78 € | -3,78 € | -7,57 € |
| Max perdite consecutive | 2 | 2 | 2 |
| Durata media (giorni) | 96,18 | 96,18 | 96,18 |
| Spread+slippage pagati (€) | 0,09 € | 0,15 € | 0,35 € |
| Swap pagati (€) | 4,56 € | 6,10 € | 15,27 € |
| Costi / guadagno lordo | 19,5% | 18,3% | 18,0% |
| Trade saltati | 0 | 0 | 0 |
| Chiusure forzate ESMA | 0 | 0 | 0 |

## Momentum 12 mesi multi-asset

| Metrica | Prudente | Medio | Aggressivo |
|---|---|---|---|
| Capitale finale (€) | 51,32 € | 60,84 € | 79,97 € |
| Guadagno netto (€) | 1,32 € | 10,84 € | 29,97 € |
| Rendimento totale | 2,6% | 21,7% | 59,9% |
| Rendimento annuo composto (CAGR) | 0,9% | 6,8% | 17,0% |
| Volatilità annua | 8,2% | 16,1% | 38,5% |
| Sharpe | 0,16 | 0,49 | 0,59 |
| Sortino | 0,22 | 0,67 | 0,84 |
| Max drawdown | -13,8% | -29,1% | -42,4% |
| Max drawdown (€) | -8,20 € | -24,83 € | -52,77 € |
| Calmar (CAGR / max DD) | 0,06 | 0,23 | 0,40 |
| Durata max drawdown (giorni) | 315 | 315 | 315 |
| Mesi positivi | 51,4% | 59,5% | 62,2% |
| Mese migliore | 3,4% | 9,9% | 15,1% |
| Mese peggiore | -3,7% | -11,7% | -14,9% |
| Giorni con posizioni aperte | 99,9% | 99,9% | 99,9% |
| Trade | 22 | 25 | 27 |
| Trade al mese | 0,61 | 0,69 | 0,75 |
| Win rate | 36,4% | 44,0% | 48,1% |
| Profit factor | 1,59 | 3,20 | 3,48 |
| Vincita media (€) | 0,44 € | 1,43 € | 3,23 € |
| Perdita media (€) | -0,16 € | -0,35 € | -0,86 € |
| Rapporto vincita/perdita | 2,78 | 4,07 | 3,75 |
| Expectancy per trade (€) | 0,06 € | 0,43 € | 1,11 € |
| Expectancy per trade (% conto) | 0,1% | 0,9% | 2,1% |
| Trade migliore (€) | 1,66 € | 10,38 € | 12,02 € |
| Trade peggiore (€) | -0,46 € | -1,08 € | -2,51 € |
| Max perdite consecutive | 5 | 5 | 5 |
| Durata media (giorni) | 217,91 | 246,24 | 304,93 |
| Spread+slippage pagati (€) | 0,05 € | 0,10 € | 0,22 € |
| Swap pagati (€) | 3,98 € | 10,84 € | 46,35 € |
| Costi / guadagno lordo | 75,3% | 50,2% | 60,9% |
| Trade saltati | 11 | 8 | 6 |
| Chiusure forzate ESMA | 0 | 0 | 0 |

## Unite: RSI(2) + ORB + Trend, rischi sommati (consigliata)

| Metrica | Prudente | Medio | Aggressivo |
|---|---|---|---|
| Capitale finale (€) | 124,11 € | 408,15 € | 1.707,74 € |
| Guadagno netto (€) | 74,11 € | 358,15 € | 1.657,74 € |
| Rendimento totale | 148,2% | 716,3% | 3315,5% |
| Rendimento annuo composto (CAGR) | 35,4% | 101,4% | 224,7% |
| Volatilità annua | 26,5% | 49,0% | 88,7% |
| Sharpe | 1,24 | 1,62 | 1,68 |
| Sortino | 2,04 | 2,91 | 3,04 |
| Max drawdown | -23,5% | -29,2% | -48,8% |
| Max drawdown (€) | -35,34 € | -96,12 € | -963,91 € |
| Calmar (CAGR / max DD) | 1,51 | 3,47 | 4,60 |
| Durata max drawdown (giorni) | 315 | 176 | 182 |
| Mesi positivi | 62,2% | 67,6% | 70,3% |
| Mese migliore | 29,8% | 44,2% | 86,6% |
| Mese peggiore | -10,3% | -11,4% | -20,9% |
| Giorni con posizioni aperte | 96,5% | 98,3% | 98,5% |
| Trade | 780 | 913 | 937 |
| Trade al mese | 21,70 | 25,38 | 26,05 |
| Win rate | 50,8% | 51,9% | 52,4% |
| Profit factor | 1,20 | 1,33 | 1,19 |
| Vincita media (€) | 1,13 € | 3,02 € | 20,97 € |
| Perdita media (€) | -0,97 € | -2,44 € | -19,37 € |
| Rapporto vincita/perdita | 1,16 | 1,24 | 1,08 |
| Expectancy per trade (€) | 0,10 € | 0,39 € | 1,77 € |
| Expectancy per trade (% conto) | 0,1% | 0,3% | 0,5% |
| Trade migliore (€) | 14,54 € | 46,54 € | 243,53 € |
| Trade peggiore (€) | -5,68 € | -19,62 € | -186,43 € |
| Max perdite consecutive | 6 | 6 | 6 |
| Durata media (giorni) | 1,80 | 2,05 | 2,11 |
| Spread+slippage pagati (€) | 19,38 € | 50,71 € | 380,06 € |
| Swap pagati (€) | 11,30 € | 56,99 € | 353,48 € |
| Costi / guadagno lordo | 29,3% | 23,1% | 30,7% |
| Trade saltati | 159 | 26 | 2 |
| Chiusure forzate ESMA | 0 | 0 | 0 |

## Unite: tutte e 4, rischi sommati

| Metrica | Prudente | Medio | Aggressivo |
|---|---|---|---|
| Capitale finale (€) | 117,93 € | 457,04 € | 1.923,20 € |
| Guadagno netto (€) | 67,93 € | 407,04 € | 1.873,20 € |
| Rendimento totale | 135,9% | 814,1% | 3746,4% |
| Rendimento annuo composto (CAGR) | 33,1% | 109,2% | 237,8% |
| Volatilità annua | 28,0% | 51,8% | 93,2% |
| Sharpe | 1,13 | 1,63 | 1,68 |
| Sortino | 1,79 | 2,82 | 3,00 |
| Max drawdown | -26,2% | -31,0% | -50,9% |
| Max drawdown (€) | -40,17 € | -123,82 € | -1.112,96 € |
| Calmar (CAGR / max DD) | 1,27 | 3,53 | 4,67 |
| Durata max drawdown (giorni) | 315 | 176 | 176 |
| Mesi positivi | 62,2% | 67,6% | 67,6% |
| Mese migliore | 26,6% | 42,6% | 79,9% |
| Mese peggiore | -9,8% | -8,1% | -17,0% |
| Giorni con posizioni aperte | 99,9% | 99,9% | 99,9% |
| Trade | 801 | 945 | 959 |
| Trade al mese | 22,27 | 26,27 | 26,66 |
| Win rate | 50,2% | 51,7% | 52,2% |
| Profit factor | 1,18 | 1,33 | 1,19 |
| Vincita media (€) | 1,12 € | 3,39 € | 23,74 € |
| Perdita media (€) | -0,96 € | -2,74 € | -21,88 € |
| Rapporto vincita/perdita | 1,17 | 1,24 | 1,09 |
| Expectancy per trade (€) | 0,08 € | 0,43 € | 1,95 € |
| Expectancy per trade (% conto) | 0,1% | 0,3% | 0,5% |
| Trade migliore (€) | 14,54 € | 49,45 € | 281,00 € |
| Trade peggiore (€) | -5,68 € | -20,71 € | -207,14 € |
| Max perdite consecutive | 6 | 6 | 6 |
| Durata media (giorni) | 7,91 | 8,52 | 10,68 |
| Spread+slippage pagati (€) | 19,43 € | 57,99 € | 435,11 € |
| Swap pagati (€) | 15,78 € | 76,95 € | 472,19 € |
| Costi / guadagno lordo | 34,1% | 24,9% | 32,6% |
| Trade saltati | 171 | 27 | 13 |
| Chiusure forzate ESMA | 0 | 0 | 0 |

## Unite: tutte e 4, rischio totale uguale

| Metrica | Prudente | Medio | Aggressivo |
|---|---|---|---|
| Capitale finale (€) | 98,66 € | 112,44 € | 621,13 € |
| Guadagno netto (€) | 48,66 € | 62,44 € | 571,13 € |
| Rendimento totale | 97,3% | 124,9% | 1142,3% |
| Rendimento annuo composto (CAGR) | 25,4% | 31,0% | 131,7% |
| Volatilità annua | 18,4% | 29,0% | 55,5% |
| Sharpe | 1,29 | 1,04 | 1,73 |
| Sortino | 2,14 | 1,63 | 3,06 |
| Max drawdown | -22,7% | -31,9% | -31,9% |
| Max drawdown (€) | -28,89 € | -50,50 € | -150,62 € |
| Calmar (CAGR / max DD) | 1,12 | 0,97 | 4,13 |
| Durata max drawdown (giorni) | 315 | 315 | 176 |
| Mesi positivi | 59,5% | 62,2% | 64,9% |
| Mese migliore | 13,4% | 27,4% | 43,4% |
| Mese peggiore | -6,7% | -10,3% | -7,0% |
| Giorni con posizioni aperte | 99,6% | 99,9% | 99,9% |
| Trade | 391 | 811 | 956 |
| Trade al mese | 10,87 | 22,55 | 26,58 |
| Win rate | 49,4% | 50,2% | 52,0% |
| Profit factor | 1,35 | 1,16 | 1,32 |
| Vincita media (€) | 0,97 € | 1,13 € | 4,78 € |
| Perdita media (€) | -0,70 € | -0,98 € | -3,93 € |
| Rapporto vincita/perdita | 1,39 | 1,15 | 1,22 |
| Expectancy per trade (€) | 0,12 € | 0,08 € | 0,60 € |
| Expectancy per trade (% conto) | 0,2% | 0,1% | 0,3% |
| Trade migliore (€) | 10,01 € | 14,54 € | 66,91 € |
| Trade peggiore (€) | -3,97 € | -10,36 € | -31,07 € |
| Max perdite consecutive | 6 | 6 | 6 |
| Durata media (giorni) | 13,73 | 7,83 | 9,62 |
| Spread+slippage pagati (€) | 8,92 € | 19,69 € | 84,36 € |
| Swap pagati (€) | 7,48 € | 16,41 € | 115,54 € |
| Costi / guadagno lordo | 25,2% | 36,6% | 25,9% |
| Trade saltati | 581 | 161 | 16 |
| Chiusure forzate ESMA | 0 | 0 | 0 |

## Configurazione consigliata (RSI(2) + ORB + Trend, rischio medio): il dettaglio

### Contributo di ogni strategia

| Strategia | Trade | Win rate | Profit factor | Vincita media | Perdita media | P&L netto | Swap pagati |
|---|---|---|---|---|---|---|---|
| RSI(2) indici | 164 | 73,8% | 2,33 | 3,41 € | -4,11 € | 236,01 € | 42,62 € |
| ORB Nasdaq | 738 | 47,0% | 1,05 | 2,65 € | -2,24 € | 46,84 € | 0,00 € |
| Trend oro/argento | 11 | 54,5% | 4,62 | 16,02 € | -4,16 € | 75,29 € | 14,37 € |

### Strumenti

| Strumento | Trade | Win rate | P&L netto |
|---|---|---|---|
| DE30 | 32 | 65,6% | 7,91 € |
| JP225 | 11 | 72,7% | 97,95 € |
| NAS100 | 766 | 47,9% | 71,80 € |
| SPX500 | 38 | 92,1% | 72,30 € |
| UK100 | 27 | 70,4% | 5,12 € |
| US30 | 28 | 64,3% | 27,77 € |
| XAGUSD | 5 | 40,0% | 39,94 € |
| XAUUSD | 6 | 66,7% | 35,35 € |

### Rendimento mese per mese

| Anno | Gen | Feb | Mar | Apr | Mag | Giu | Lug | Ago | Set | Ott | Nov | Dic | Anno | Saldo a fine anno |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 2023 |  |  |  |  |  |  |  |  |  |  |  | +4,9% | **+4,9%** | 52,44 € |
| 2024 | +8,1% | -6,5% | +1,8% | +32,1% | +5,5% | +10,0% | +15,1% | +21,8% | -9,2% | +19,8% | +5,7% | -6,7% | **+137,2%** | 124,40 € |
| 2025 | +16,4% | +6,6% | +1,4% | -1,3% | -7,1% | -9,1% | -4,4% | +17,5% | +15,3% | +44,2% | +6,1% | +13,8% | **+136,8%** | 294,57 € |
| 2026 | +25,1% | +8,8% | -11,4% | +11,4% | -3,3% | +15,0% | -9,1% | -4,4% | +4,1% | +1,5% | +2,2% | -1,3% | **+38,6%** | 408,15 € |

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
