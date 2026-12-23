# Un solo conto da 50 € per tutti i CFD in guadagno

**Strategia:** RSI(2), stesse regole ovunque. **Periodo:** dall'11/12/2025 al 10/12/2026. **Costi:** spread, slippage e swap inclusi, con lotti minimi, margine ESMA e chiusura forzata.

> Non è una consulenza finanziaria: sono risultati passati di un backtest.

**Gli 11 strumenti:** S&P 500, Nasdaq 100, Dow Jones, Russell 2000, IBEX 35, AEX (Olanda), Nikkei 225, Hong Kong 33, China H-Shares, Rame, Litecoin.

## Ultimo anno, per livello di rischio

| Rischio a trade | Capitale finale | Rendimento | Calo max | Sharpe | Trade | Vincenti | Profit factor | Trade saltati | Chiusure forzate |
|---|---|---|---|---|---|---|---|---|---|
| 0,5% | **66,43 €** | +32,9% | −2,8% | 2,83 | 63 | 87% | 12,82 | 39 | 0 |
| 1,0% | **75,07 €** | +50,1% | −5,0% | 2,79 | 67 | 88% | 8,76 | 35 | 0 |
| 2,0% | **125,45 €** | +150,9% | −33,1% | 1,77 | 93 | 83% | 2,65 | 9 | 0 |
| 3,0% | **233,80 €** | +367,6% | −29,0% | 2,31 | 100 | 83% | 3,15 | 2 | 0 |
| 5,0% | **179,83 €** | +259,7% | −60,0% | 1,64 | 90 | 79% | 1,86 | 12 | 1 |

Il 3% è il rischio usato nei conti separati di [RSI2_ULTIMO_ANNO.md](RSI2_ULTIMO_ANNO.md). Al 5% il margine finisce, scatta una chiusura forzata e il risultato peggiora.

## Perché questi numeri sono troppo belli

Gli 11 strumenti sono scelti **sapendo già** che avrebbero guadagnato in quest'anno. A dicembre 2025 si potevano conoscere solo i risultati passati. Stesso conto, stesso anno:

| Rischio a trade | Gli 11 scelti con il senno di poi | I 14 in guadagno fino a dicembre 2025 | Tutti i 26 CFD |
|---|---|---|---|
| 0,5% | 66,43 € | **62,63 €** | 59,14 € |
| 1,0% | 75,07 € | **57,13 €** | 45,14 € |
| 2,0% | 125,45 € | **60,25 €** | 29,12 € (chiusura forzata) |
| 3,0% | 233,80 € | **41,11 €** (chiusura forzata) | 38,57 € (chiusura forzata) |
| 5,0% | 179,83 € | **59,31 €** (chiusura forzata) | 28,76 € (chiusura forzata) |

La colonna in grassetto usa gli strumenti in guadagno nei 3 anni fino al 10/12/2025: S&P 500, Nasdaq 100, Dow Jones, Russell 2000, DAX, CAC 40, Euro Stoxx 50, AEX (Olanda), Nikkei 225, Hong Kong 33, Oro, Bitcoin, Ethereum, Litecoin.

## Gli stessi 11 strumenti negli anni passati

72 conti da 50 € di un anno, uno ogni 3 mesi dal 2005 al 2022.

| Rischio a trade | Capitale mediano dopo 1 anno | Peggiore | Migliore | Conti in perdita | Con chiusura forzata |
|---|---|---|---|---|---|
| 0,5% | **51,20 €** | 37,20 € | 62,50 € | 40% | 0% |
| 1,0% | **54,00 €** | 29,00 € | 86,30 € | 38% | 0% |
| 2,0% | **54,90 €** | 7,50 € | 123,30 € | 43% | 18% |
| 3,0% | **55,60 €** | 4,80 € | 166,70 € | 46% | 35% |
| 5,0% | **44,20 €** | 3,80 € | 273,70 € | 57% | 62% |

Non tutti gli 11 strumenti esistevano nei primi anni: entrano quando ci sono i dati.

## Ultimi 3 anni

Conto aperto l'11/12/2023 con gli stessi 11 strumenti.

| Rischio a trade | Capitale finale | Rend. annuo | Calo max | Trade | Chiusure forzate |
|---|---|---|---|---|---|
| 0,5% | **77,35 €** | +15,7% | −19,7% | 199 | 0 |
| 1,0% | **80,74 €** | +17,3% | −28,3% | 215 | 0 |
| 2,0% | **194,14 €** | +57,2% | −62,3% | 267 | 0 |
| 3,0% | **148,70 €** | +43,8% | −82,3% | 273 | 1 |
| 5,0% | **152,90 €** | +45,1% | −87,5% | 250 | 2 |

## Metriche complete dell'ultimo anno

| Metrica | Rischio 1% | Rischio 3% |
|---|---|---|
| Capitale finale (€) | 75,07 € | 233,80 € |
| Guadagno netto (€) | 25,07 € | 183,80 € |
| Rendimento totale | 50,1% | 367,6% |
| Rendimento annuo composto (CAGR) | 50,2% | 368,1% |
| Volatilità annua | 14,5% | 76,7% |
| Sharpe | 2,79 | 2,31 |
| Sortino | 6,52 | 4,92 |
| Max drawdown | −5,0% | −29,0% |
| Max drawdown (€) | −3,73 € | −80,92 € |
| Calmar (CAGR / max DD) | 9,98 | 12,69 |
| Mesi positivi | 92,3% | 84,6% |
| Mese migliore | 7,7% | 39,6% |
| Mese peggiore | 0,0% | −4,6% |
| Trade | 67 | 100 |
| Trade al mese | 5,95 | 8,77 |
| Win rate | 88,1% | 83,0% |
| Profit factor | 8,76 | 3,15 |
| Vincita media (€) | 0,48 € | 3,24 € |
| Perdita media (€) | −0,40 € | −5,03 € |
| Rapporto vincita/perdita | 1,19 | 0,65 |
| Expectancy per trade (€) | 0,37 € | 1,84 € |
| Expectancy per trade (% conto) | 0,6% | 1,7% |
| Trade migliore (€) | 1,43 € | 13,34 € |
| Trade peggiore (€) | −1,20 € | −18,29 € |
| Max perdite consecutive | 1 | 3 |
| Durata media (giorni) | 3,93 | 4,23 |
| Spread+slippage pagati (€) | 1,05 € | 9,54 € |
| Swap pagati (€) | 1,66 € | 19,78 € |
| Saltati per lotto minimo | 35 | 0 |
| Saltati per margine | 0 | 2 |
| Chiusure forzate ESMA | 0 | 0 |
| Rischio medio a trade | 1,0% | 3,0% |
| Massimo di posizioni insieme | 5 | 6 |

## Mese per mese

| Mese | Rischio 1% | Conto | Rischio 3% | Conto |
|---|---|---|---|---|
| 12/2025 | +4,1% | 52,03 € | +11,4% | 55,70 € |
| 01/2026 | +6,1% | 55,22 € | +39,6% | 77,78 € |
| 02/2026 | +7,7% | 59,45 € | +37,7% | 107,12 € |
| 03/2026 | +7,3% | 63,79 € | +8,6% | 116,29 € |
| 04/2026 | +2,9% | 65,66 € | +18,1% | 137,34 € |
| 05/2026 | +1,5% | 66,63 € | +5,2% | 144,42 € |
| 06/2026 | +2,3% | 68,17 € | +17,8% | 170,13 € |
| 07/2026 | +3,8% | 70,73 € | +12,3% | 191,05 € |
| 08/2026 | +1,0% | 71,43 € | +3,8% | 198,32 € |
| 09/2026 | +1,7% | 72,65 € | +8,9% | 216,05 € |
| 10/2026 | +2,5% | 74,49 € | +13,5% | 245,16 € |
| 11/2026 | +0,8% | 75,07 € | −4,6% | 233,80 € |
| 12/2026 | +0,0% | 75,07 € | +0,0% | 233,80 € |

Dicembre 2025 e dicembre 2026 sono parziali.

## Quanto ha portato ogni strumento

| Strumento | Trade (1%) | Guadagno (1%) | Trade (3%) | Guadagno (3%) |
|---|---|---|---|---|
| S&P 500 | 14 | 7,88 € | 14 | 43,25 € |
| Nikkei 225 | 14 | 5,40 € | 14 | 29,78 € |
| Rame | 9 | 3,55 € | 9 | 24,75 € |
| Dow Jones | 0 | 0,00 € | 13 | 23,52 € |
| Nasdaq 100 | 0 | 0,00 € | 11 | 21,26 € |
| Russell 2000 | 11 | 3,05 € | 11 | 16,28 € |
| IBEX 35 | 1 | 0,54 € | 12 | 9,63 € |
| AEX (Olanda) | 10 | 2,33 € | 10 | 9,27 € |
| Hong Kong 33 | 4 | 1,47 € | 3 | 3,41 € |
| China H-Shares | 2 | 0,77 € | 1 | 1,76 € |
| Litecoin | 2 | 0,08 € | 2 | 0,91 € |

## Limiti

- **Strumenti legati fra loro:** gli indici scendono insieme, quindi più posizioni aperte vogliono dire più rischio totale, non più sicurezza.
- **Risultato instabile:** con 50 € i lotti minimi decidono quali trade si aprono, quindi piccoli cambi di rischio spostano molto il risultato.
- **Nessuno stop** e spread in parte stimati, come in [RSI2_TUTTI_CFD.md](RSI2_TUTTI_CFD.md). Il Nikkei usa il contratto in yen.

Per riprodurre: `python scripts/conto_unico.py dati/ .`
