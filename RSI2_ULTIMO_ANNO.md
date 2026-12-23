# RSI(2), ultimo anno con 50 €: i CFD in guadagno negli ultimi 3 anni

**Periodo:** dall'11/12/2025 al 10/12/2026. **Costi:** spread, slippage e swap inclusi. Lotti minimi, margine ESMA e chiusura forzata simulati.

> Non è una consulenza finanziaria: sono risultati passati di un backtest.

Sono i 16 strumenti in guadagno sui 3 anni in [RSI2_TUTTI_CFD.md](RSI2_TUTTI_CFD.md). Ognuno ha un conto suo da 50 €, con rischio previsto del 3% a trade su 1 ATR.

**11 hanno guadagnato anche nell'ultimo anno, 5 hanno perso:** Ethereum, DAX, Oro, Euro Stoxx 50, Bitcoin.

## Metriche del conto

| Strumento | Capitale finale | Rendimento | Calo max | Sharpe | Sortino | Mesi positivi | Rischio medio a trade | Trade saltati |
|---|---|---|---|---|---|---|---|---|
| Dow Jones | **86,63 €** | +73,3% | −29,6% | 1,50 | 3,10 | 6 su 13 | 6,6% | 1 |
| Nasdaq 100 | **67,07 €** | +34,1% | −17,8% | 0,97 | 1,69 | 6 su 13 | 6,7% | 1 |
| S&P 500 | **65,92 €** | +31,8% | −4,4% | 2,19 | 4,34 | 9 su 13 | 2,3% | 0 |
| Nikkei 225 | **65,39 €** | +30,8% | −5,6% | 1,99 | 3,82 | 9 su 13 | 2,9% | 0 |
| Russell 2000 | **59,66 €** | +19,3% | −5,6% | 1,63 | 3,11 | 8 su 13 | 2,6% | 0 |
| Rame | **59,43 €** | +18,9% | −2,4% | 2,23 | 5,38 | 7 su 13 | 2,9% | 0 |
| AEX (Olanda) | **56,85 €** | +13,7% | −12,7% | 0,91 | 1,47 | 7 su 13 | 2,9% | 0 |
| Hong Kong 33 | **53,90 €** | +7,8% | −1,0% | 1,84 | 8,78 | 3 su 13 | 2,3% | 0 |
| IBEX 35 | **53,43 €** | +6,9% | −16,0% | 0,38 | 0,55 | 9 su 13 | 5,1% | 1 |
| China H-Shares | **52,30 €** | +4,6% | −1,4% | 1,20 | 3,74 | 2 su 13 | 2,7% | 0 |
| Litecoin | **50,15 €** | +0,3% | −3,4% | 0,10 | 0,16 | 1 su 13 | 3,0% | 0 |
| Ethereum | **48,18 €** | −3,6% | −4,8% | −0,85 | −0,95 | 0 su 13 | 2,9% | 0 |
| DAX | **48,11 €** | −3,8% | −25,4% | −0,01 | −0,02 | 4 su 13 | 6,0% | 2 |
| Oro | **48,04 €** | −3,9% | −10,7% | −0,39 | −0,52 | 2 su 13 | 2,3% | 0 |
| Euro Stoxx 50 | **47,51 €** | −5,0% | −9,2% | −0,42 | −0,60 | 5 su 13 | 2,1% | 0 |
| Bitcoin | **45,16 €** | −9,7% | −16,2% | −1,10 | −1,30 | 2 su 13 | 2,7% | 0 |

**Attenzione al rischio:** su Dow Jones, Nasdaq 100, IBEX 35, DAX il lotto minimo è troppo grande per 50 €, quindi ogni trade ha rischiato fra 5% e 7% invece del 3%. Guadagni e cali di questi strumenti sono gonfiati.

## Metriche dei trade

| Strumento | Trade | Vincenti | Profit factor | Vincita media | Perdita media | Media a trade | Migliore | Peggiore | Perdite di fila | Durata media | Costi totali |
|---|---|---|---|---|---|---|---|---|---|---|---|
| Dow Jones | 12 | 75% | 2,90 | 6,21 € | −6,41 € | 3,05 € | 13,34 € | −18,29 € | 1 | 3,7 giorni | 4,10 € |
| Nasdaq 100 | 10 | 70% | 4,84 | 3,07 € | −1,48 € | 1,71 € | 7,83 € | −2,72 € | 2 | 4,7 giorni | 2,29 € |
| S&P 500 | 14 | 100% | ∞ | 1,14 € | – | 1,14 € | 2,85 € | 0,29 € | 0 | 3,4 giorni | 1,26 € |
| Nikkei 225 | 14 | 71% | 8,71 | 1,74 € | −0,50 € | 1,10 € | 3,39 € | −1,49 € | 2 | 3,7 giorni | 0,57 € |
| Russell 2000 | 11 | 91% | 4,84 | 1,22 € | −2,52 € | 0,88 € | 2,45 € | −2,52 € | 1 | 4,4 giorni | 1,16 € |
| Rame | 9 | 89% | 248,61 | 1,18 € | −0,04 € | 1,05 € | 2,44 € | −0,04 € | 1 | 3,7 giorni | 0,97 € |
| AEX (Olanda) | 10 | 90% | 3,19 | 1,11 € | −3,13 € | 0,68 € | 2,70 € | −3,13 € | 1 | 4,1 giorni | 1,11 € |
| Hong Kong 33 | 4 | 100% | ∞ | 0,97 € | – | 0,97 € | 1,74 € | 0,45 € | 0 | 4,0 giorni | 0,37 € |
| IBEX 35 | 11 | 82% | 1,36 | 1,45 € | −4,81 € | 0,31 € | 2,84 € | −5,16 € | 1 | 5,5 giorni | 3,28 € |
| China H-Shares | 2 | 100% | ∞ | 1,15 € | – | 1,15 € | 1,28 € | 1,03 € | 0 | 3,5 giorni | 0,28 € |
| Litecoin | 2 | 50% | 1,16 | 1,10 € | −0,95 € | 0,08 € | 1,10 € | −0,95 € | 1 | 7,0 giorni | 0,43 € |
| Ethereum | 1 | 0% | 0,00 | – | −1,82 € | −1,82 € | −1,82 € | −1,82 € | 1 | 13,0 giorni | 0,26 € |
| DAX | 9 | 56% | 0,85 | 2,06 € | −3,05 € | −0,21 € | 3,64 € | −10,36 € | 3 | 6,7 giorni | 2,28 € |
| Oro | 4 | 50% | 0,56 | 1,27 € | −2,25 € | −0,49 € | 2,36 € | −4,46 € | 1 | 7,2 giorni | 0,24 € |
| Euro Stoxx 50 | 11 | 64% | 0,55 | 0,43 € | −1,37 € | −0,23 € | 1,06 € | −2,55 € | 2 | 5,2 giorni | 1,03 € |
| Bitcoin | 4 | 75% | 0,36 | 0,89 € | −7,51 € | −1,21 € | 1,38 € | −7,51 € | 1 | 7,0 giorni | 0,69 € |

"∞" vuol dire che non c'è stato nessun trade in perdita.

## Insieme sullo stesso conto da 50 €

| Portafoglio | Capitale finale | Rendimento | Calo max | Sharpe | Trade | Vincenti | Profit factor | Trade saltati | Rischio a trade: previsto / reale |
|---|---|---|---|---|---|---|---|---|---|
| I 16 insieme, 1x | **58,04 €** | +16,1% | −3,3% | 2,10 | 61 | 82% | 4,38 | 72 | 0,34% / 0,44% |
| I 16 insieme, 2x | **65,21 €** | +30,4% | −11,7% | 1,60 | 83 | 82% | 2,50 | 50 | 0,68% / 0,82% |
| S&P 500, Nasdaq, Dow, 1x | **57,88 €** | +15,8% | −2,4% | 2,23 | 14 | 100% | ∞ | 24 | 1,06% / 1,31% |
| S&P 500, Nasdaq, Dow, 2x | **63,99 €** | +28,0% | −6,8% | 1,54 | 17 | 100% | ∞ | 21 | 2,12% / 2,15% |

## Limiti

- **Scelta a posteriori:** gli strumenti sono scelti perché hanno guadagnato in 3 anni che comprendono anche questo. Chi avesse iniziato a dicembre 2025 non poteva conoscere questa lista.
- **Pochi trade:** da 1 a 14 per strumento. Con numeri così piccoli win rate, Sharpe e profit factor dicono poco: basta un trade per cambiarli.
- **Nikkei:** ho usato il contratto in yen. Con quello in dollari 50 € non bastano: nessun trade aperto.
- **Esclusi:** FTSE 100, Platino, Palladio hanno guadagnato nell'ultimo anno (+3,2%, +3,9%, +3,0% senza il vincolo del lotto minimo) ma sono in perdita sui 3 anni.
- **Mesi:** sono 13 perché dicembre 2025 e dicembre 2026 sono parziali. Sharpe e Sortino sono annualizzati dai rendimenti giornalieri.

Per riprodurre: `python scripts/rsi2_ultimo_anno.py dati/ .` L'elenco dei trade è in `risultati/rsi2_ultimo_anno_trade.csv`.
