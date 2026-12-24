# RSI(2) + trend su oro e rame: Expert Advisor e metriche

**File:** `mql4/RSI2_TREND.mq4`. **Conto:** 50 €, 11/12/2023 – 10/12/2026. **Costi:** spread, slippage e swap, con lotti minimi, margine ESMA e chiusura forzata.

> Non è una consulenza finanziaria: sono risultati passati di un backtest.

**Le due strategie, solo acquisti:**

- **RSI(2)** su 11 indici, oro e rame: compra se l'RSI a 2 periodi chiude sotto 10 con il prezzo sopra la media a 200 giorni; vende dopo la prima chiusura sopra la media a 5 giorni.
- **Trend Donchian 55/20** su oro e rame: compra se la chiusura supera il massimo dei 55 giorni prima; vende se scende sotto il minimo dei 20 giorni prima.

## In breve

- **Come richiesto (2% a trade su entrambe):** 50 € → 168,58 €, calo massimo del 79% e una chiusura forzata il 07/04/2025.
- **Con 50 € aggiungere il trend peggiora il risultato:** RSI(2) da sola al 2% arrivava a 233,72 €. Il trend sull'oro guadagna (32,99 €) e sul rame perde (−22,48 €), ma soprattutto occupa margine e fa scattare la chiusura forzata nel crollo di aprile 2025.
- **Versione più equilibrata (RSI(2) all'1%, trend al 2%):** 50 € → 195,36 €, calo del 50% e nessuna chiusura forzata. Le impostazioni sono in `mql4/RSI2_TREND_prudente.set`.

## Metriche degli ultimi 3 anni, 50 €

| Metrica | RSI(2) 2%, senza trend | **Come richiesto: RSI(2) 2% + trend 2%** | Equilibrata: RSI(2) 1% + trend 2% | Solo trend 2% |
|---|---|---|---|---|
| Capitale finale (€) | 233,72 € | 168,58 € | 195,36 € | 89,69 € |
| Guadagno netto (€) | 183,72 € | 118,58 € | 145,36 € | 39,69 € |
| Rendimento totale | 367,4% | 237,2% | 290,7% | 79,4% |
| Rendimento annuo composto (CAGR) | 67,2% | 49,9% | 57,5% | 21,5% |
| Volatilità annua | 85,1% | 83,6% | 55,4% | 35,9% |
| Sharpe | 0,97 | 0,92 | 1,07 | 0,71 |
| Sortino | 1,77 | 1,31 | 1,63 | 0,95 |
| Max drawdown | −70,7% | −79,1% | −50,0% | −36,6% |
| Max drawdown (€) | −97,63 € | −120,66 € | −50,00 € | −51,71 € |
| Calmar (CAGR / max DD) | 0,95 | 0,63 | 1,15 | 0,59 |
| Durata max drawdown (giorni) | 420 | 370 | 246 | 314 |
| Mesi positivi | 75,7% | 70,3% | 62,2% | 43,2% |
| Mese migliore | 27,9% | 40,1% | 33,1% | 23,9% |
| Mese peggiore | −20,1% | −77,3% | −20,5% | −19,6% |
| Trade | 353 | 356 | 319 | 11 |
| Trade al mese | 9,94 | 10,02 | 8,98 | 0,36 |
| Win rate | 71,1% | 71,3% | 72,1% | 54,5% |
| Profit factor | 1,68 | 1,33 | 1,90 | 2,42 |
| Vincita media (€) | 1,81 € | 1,87 € | 1,33 € | 11,27 € |
| Perdita media (€) | −2,64 € | −3,50 € | −1,81 € | −5,59 € |
| Rapporto vincita/perdita | 0,68 | 0,53 | 0,74 | 2,02 |
| Expectancy per trade (€) | 0,52 € | 0,33 € | 0,46 € | 3,61 € |
| Expectancy per trade (% conto) | 0,6% | 0,7% | 0,5% | 6,9% |
| Trade migliore (€) | 13,34 € | 20,02 € | 40,04 € | 40,04 € |
| Trade peggiore (€) | −19,62 € | −23,82 € | −15,14 € | −7,57 € |
| Max perdite consecutive | 8 | 8 | 7 | 3 |
| Durata media (giorni) | 4,97 | 7,27 | 7,61 | 84,73 |
| Spread+slippage pagati (€) | 17,41 € | 16,59 € | 10,98 € | 0,58 € |
| Swap pagati (€) | 52,27 € | 70,75 € | 47,22 € | 19,59 € |
| Saltati per lotto minimo | 4 | 12 | 57 | 0 |
| Saltati per margine | 8 | 8 | 0 | 0 |
| Chiusure forzate ESMA | 0 | 1 | 0 | 0 |
| Data chiusura forzata | – | 07/04/2025 | – | – |
| Trade RSI2 | 353 | 345 | 308 | 0 |
| Guadagno RSI2 (€) | 183,72 € | 108,07 € | 119,32 € | 0,00 € |
| Win rate RSI2 | 71,1% | 71,9% | 72,7% | – |
| Trade TREND | 0 | 11 | 11 | 11 |
| Guadagno TREND (€) | 0,00 € | 10,50 € | 26,04 € | 39,69 € |
| Win rate TREND | – | 54,5% | 54,5% | 54,5% |
| **Finale dell'EA nell'emulatore** | 244,23 € | 169,75 € | 197,23 € | – |

## Ultimo anno e 23 anni

Conti nuovi da 50 €.

| Rischio RSI(2) / trend | Ultimo anno | 3 anni | Calo 3 anni | 23 anni | Rend. annuo 23 anni | Calo 23 anni | Chiusure forzate 23 anni |
|---|---|---|---|---|---|---|---|
| 2,0% / 0,0% | 105,79 € | 233,72 € | −71% | 246,21 € | +7,2% | −95% | 5 |
| 2,0% / 1,0% | 98,83 € | 65,07 € | −81% | 205,28 € | +6,3% | −94% | 6 |
| **2,0% / 2,0%** | 94,33 € | 168,58 € | −79% | 469,64 € | +10,2% | −94% | 6 |
| **1,0% / 2,0%** | 59,30 € | 195,36 € | −50% | 1.706 € | +16,6% | −72% | 0 |
| 1,0% / 1,0% | 62,42 € | 112,19 € | −43% | 913,45 € | +13,5% | −71% | 0 |
| 0,5% / 1,0% | 58,36 € | 100,32 € | −31% | 456,17 € | +10,1% | −44% | 0 |
| 0,0% / 2,0% | 41,96 € | 89,69 € | −37% | 268,39 € | +7,6% | −59% | 0 |

Nell'ultimo anno il trend ha perso: da solo 50 € → 41,96 €, con 3 trade tutti in perdita. Il conto aperto l'11/12/2025 non entra nei trend già in corso, come fa l'EA.

## Anno per anno

| Periodo | RSI(2) 2% | RSI(2) 2% + trend 2% | RSI(2) 1% + trend 2% |
|---|---|---|---|
| 11/12/2023 – fine 2024 | +72,9% (86,44 €) | +125,7% (112,85 €) | +53,9% (76,95 €) |
| 2025 | +23,3% (106,58 €) | −25,5% (84,12 €) | +67,9% (129,15 €) |
| 2026 fino al 10/12 | +119,3% (233,72 €) | +100,4% (168,58 €) | +51,3% (195,36 €) |

## Quanto porta ogni strumento

| Strumento | Strategia | Trade (2% + 2%) | Guadagno (2% + 2%) | Trade (1% + 2%) | Guadagno (1% + 2%) |
|---|---|---|---|---|---|
| Oro | Trend | 5 | 32,99 € | 5 | 50,65 € |
| Dow Jones | RSI(2) | 26 | 17,13 € | 8 | 29,67 € |
| S&P 500 | RSI(2) | 37 | 39,03 € | 38 | 21,94 € |
| Nikkei 225 | RSI(2) | 26 | 28,13 € | 26 | 21,55 € |
| Nasdaq 100 | RSI(2) | 26 | 19,83 € | 11 | 18,33 € |
| Russell 2000 | RSI(2) | 28 | 15,60 € | 28 | 10,86 € |
| Rame | RSI(2) | 20 | −2,34 € | 21 | 6,70 € |
| Hong Kong 33 | RSI(2) | 24 | 10,41 € | 25 | 5,15 € |
| IBEX 35 | RSI(2) | 29 | 5,38 € | 29 | 4,83 € |
| AEX (Olanda) | RSI(2) | 28 | −11,17 € | 28 | 4,70 € |
| Oro | RSI(2) | 20 | 6,00 € | 21 | 3,16 € |
| China H-Shares | RSI(2) | 24 | 4,21 € | 24 | 1,45 € |
| Euro Stoxx 50 | RSI(2) | 28 | −13,60 € | 28 | −3,73 € |
| DAX | RSI(2) | 29 | −10,55 € | 21 | −5,29 € |
| Rame | Trend | 6 | −22,48 € | 6 | −24,61 € |

## Perché il 2% è fragile

Con 13 strumenti legati fra loro il conto usa quasi tutto il margine. Quando più trade partono lo stesso giorno, chi arriva primo prende il margine rimasto. Ho rifatto i 3 anni cambiando solo quell'ordine, 40 volte:

| Rischio RSI(2) / trend | Peggiore | Mediano | Migliore | Con chiusura forzata |
|---|---|---|---|---|
| 2% / 0% | 57,19 € | 232,97 € | 254,13 € | 35% |
| 2% / 2% | 163,92 € | 169,26 € | 179,54 € | 100% |
| 1% / 2% | 195,36 € | 195,48 € | 195,48 € | 0% |

Anche il +67,2% l'anno di RSI(2) da sola è quindi in parte fortuna: nel 35% dei casi lo stesso conto subiva la chiusura forzata, e con 10.000 € succede già nell'ordine normale (+17,7% l'anno).

## Prova dell'Expert Advisor

Il vero file `.mq4` in un emulatore di MT4, sui prezzi a 5 minuti dei 13 strumenti, con spread e swap.

| Prova (50 €) | Rischio | Finale EA | Finale backtest | Trade uguali |
|---|---|---|---|---|
| Normale | 2% / 0% | 244,23 € | 233,72 € | 349 su 353 |
| Normale | 2% / 2% | 169,75 € | 168,58 € | 353 su 356 |
| Normale | 1% / 2% | 197,23 € | 195,36 € | 318 su 319 |
| Terminale riavviato spesso | 1% / 2% | 197,23 € | – | – |
| Terminale spesso occupato | 1% / 2% | 194,93 € | – | – |
| Entra 60 minuti dopo l'apertura | 1% / 2% | 161,39 € | – | – |

L'EA **non è stato compilato in MetaEditor** né provato su un vero MT4.

### Con i lotti minimi di un normale broker MT4

Il backtest usa micro-contratti (0,01 di indice, 0,01 once d'oro). Molti broker MT4 partono da 0,1 contratti di indice e 1 oncia d'oro; per il rame ho ipotizzato 100 libbre.

| Capitale | Rischio | Finale in 3 anni | Trade aperti | Strumenti usati | Calo max | Chiusure forzate |
|---|---|---|---|---|---|---|
| 50 € | 2% / 2% | 58,44 € | 83 | 5 su 13 | −65% | 0 |
| 1.000 € | 2% / 2% | 1.245 € | 350 | 13 su 13 | −83% | 1 |
| 5.000 € | 2% / 2% | 13.207 € | 369 | 13 su 13 | −81% | 1 |
| 50 € | 1% / 2% | 62,26 € | 53 | 3 su 13 | −28% | 0 |
| 1.000 € | 1% / 2% | 4.026 € | 373 | 13 su 13 | −59% | 0 |
| 5.000 € | 1% / 2% | 19.835 € | 376 | 13 su 13 | −57% | 0 |

Con 50 € su un broker così la strategia non è quella del backtest: la maggior parte dei trade viene saltata.

## Come usarlo

1. Copia `RSI2_TREND.mq4` in `MQL4/Experts` e compilalo in MetaEditor (F7).
2. Apri un grafico per ognuno dei 13 strumenti e attacca l'EA a tutti, con le stesse impostazioni. Il timeframe non conta.
3. Le impostazioni predefinite sono 2% e 2%, come richiesto. Per la versione equilibrata premi *Carica* e scegli `RSI2_TREND_prudente.set`.
4. Se il tuo broker chiama oro o rame in un altro modo, aggiungi il nome in `SimboliTrend`.
5. Servono almeno 300 candele giornaliere per ogni strumento: scorri indietro il grafico D1.
6. Usa un broker con chiusura giornaliera alle 17:00 di New York (server GMT+2/+3). Se ci sono candele di domenica l'EA mostra un avviso.
7. Prova prima su un conto demo.

## Limiti

- **Senno di poi:** strumenti e strategia di trend sono scelti perché hanno guadagnato proprio in questi anni. Con i 13 strumenti scelti a fine 2023, RSI(2) al 2% finiva a 15,02 € (vedi [INDICI_METALLI.md](INDICI_METALLI.md)).
- **Pochi trade di trend:** 11 in 3 anni. Guadagna solo sull'oro (32,99 €); sul rame perde (−22,48 €).
- **Nessuno stop:** le uscite si decidono solo alla chiusura giornaliera.

Per riprodurre: `python scripts/rsi2_trend.py dati/ . <cartella_lavoro>` e `python scripts/report_rsi2_trend.py .`
