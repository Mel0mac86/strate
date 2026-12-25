# ORB: test, miglioramento e confronto con la strategia B

**Conto:** 50 €, costi inclusi, micro-contratti da 0,01, margine ESMA. Ultimi 5 anni = 11/12/2021 – 10/12/2026.

> Non è una consulenza finanziaria: sono risultati passati di un backtest.

## In breve

- **L'ORB classica non è affidabile.** Sul Nasdaq ha guadagnato negli ultimi 5 anni (profit factor 1,18), ma perdeva nei 18 prima (0,96) e nell'ultimo anno porta 50 € a 27,91 € con rischio 4%.
- **Aggiungere filtri non l'ha migliorata.** La variante scelta sui dati fino al 2021 ha portato 50 € a 34,46 € nei 5 anni dopo.
- **Una versione diversa, la "zona di rumore", ha tenuto:** profit factor 1,24 prima del 2021 e 1,22 dopo.
- **Da sola, negli ultimi 5 anni, non batte B** a parità di calo, ma **insieme rendono di più:** B 2% + zona di rumore 4% porta 50 € a 284,73 €, calo 23%. B da sola al 4% fa 213,17 €, calo 42%.

## Le regole

**ORB classica** (Nasdaq 100): alle 10:00 di New York si segnano massimo e minimo dei primi 30 minuti. Si compra se il prezzo rompe il massimo, si vende se rompe il minimo. Stop dall'altro lato del range, uscita alle 16:00.

**Zona di rumore** (Nasdaq 100 + S&P 500), da uno studio di Zarattini, Aziz e Barbon del 2024, qui senza il filtro VWAP perché mancano i volumi:

1. Per ogni ora si calcola di quanto il prezzo si allontana di solito dall'apertura (media degli ultimi 14 giorni), moltiplicato per 1,5.
2. Limite alto = il maggiore fra apertura di oggi e chiusura di ieri, più quel movimento. Limite basso = il minore dei due, meno quel movimento.
3. Ogni 30 minuti, dalle 10:00 alle 15:30 di New York: compra se il prezzo è sopra il limite alto, vende allo scoperto se è sotto quello basso.
4. Esce quando, a uno di questi controlli, il prezzo è rientrato nella zona, oppure alle 16:00. Nessuna posizione di notte, quindi niente swap. Non c'è uno stop fisso.

**Strategia B:** RSI(2) sotto 15 e prezzo sopra la media a 100 giorni, esce con RSI sopra 70, solo acquisti, Nasdaq 100 + S&P 500.

Il rischio è la perdita allo stop per l'ORB, un movimento medio giornaliero (ATR) per zona di rumore e B: le percentuali non sono quindi uguali fra loro, conta il calo massimo.

## Come ho scelto

588 varianti (durata del range, direzione, trend, gap, ampiezza del range, volatilità, obiettivo, stop) su Nasdaq, S&P 500 e insieme. Scelta fatta **solo sul 2004–2021**, verifica sui 5 anni dopo.

| Strategia | PF 2004–2021 | PF ultimi 5 anni | Trade ultimi 5 anni |
|---|---|---|---|
| ORB classica, Nasdaq 100 | 0,96 | 1,18 | 1235 |
| ORB classica, Nasdaq + S&P 500 | 0,94 | 1,14 | 2472 |
| Migliore ORB con filtri: ORB 60 minuti, gap, volatilità alta, stop a metà range, Nasdaq + S&P 500 | 1,17 | 1,04 | 734 |
| Zona di rumore ×1,5, Nasdaq + S&P 500 | 1,24 | 1,22 | 1446 |

## Ultimi 5 anni, da 50 €

| Conto | Finale | Rendimento annuo | Calo massimo | PF | Sharpe | Trade | Vincenti |
|---|---|---|---|---|---|---|---|
| ORB base 2% | 192,39 € | 31% | −33% | 1,11 | 0,93 | 1234 | 47% |
| ORB base 4% | 504,79 € | 59% | −64% | 1,05 | 0,97 | 1235 | 47% |
| ORB migliorata 2% | 34,46 € | −7% | −76% | 0,97 | −0,00 | 729 | 43% |
| Rumore 4% | 127,31 € | 21% | −39% | 1,18 | 0,84 | 1446 | 41% |
| Rumore 6% | 179,66 € | 29% | −52% | 1,14 | 0,85 | 1442 | 41% |
| B 2% | 145,75 € | 24% | −34% | 2,50 | 0,94 | 109 | 79% |
| B 4% | 213,17 € | 34% | −42% | 2,59 | 0,98 | 110 | 79% |
| B 2% + Rumore 4% | 284,73 € | 42% | −23% | 1,31 | 1,24 | 1555 | 43% |
| B 4% + Rumore 4% | 577,76 € | 63% | −50% | 1,41 | 1,24 | 1555 | 43% |

## Ultimi 3 anni, da 50 €

| Conto | Finale | Rendimento annuo | Calo massimo | PF | Sharpe | Trade | Vincenti |
|---|---|---|---|---|---|---|---|
| ORB base 2% | 103,63 € | 27% | −32% | 1,11 | 0,90 | 740 | 46% |
| ORB base 4% | 131,28 € | 38% | −60% | 1,05 | 0,79 | 741 | 47% |
| ORB migliorata 2% | 20,82 € | −25% | −70% | 0,82 | −0,53 | 408 | 42% |
| Rumore 4% | 91,74 € | 22% | −40% | 1,18 | 0,76 | 853 | 39% |
| Rumore 6% | 89,39 € | 21% | −54% | 1,13 | 0,65 | 850 | 39% |
| B 2% | 108,89 € | 30% | −38% | 2,28 | 0,91 | 73 | 81% |
| B 4% | 168,69 € | 50% | −49% | 2,88 | 1,12 | 76 | 82% |
| B 2% + Rumore 4% | 175,86 € | 52% | −29% | 1,36 | 1,26 | 929 | 42% |
| B 4% + Rumore 4% | 247,96 € | 71% | −41% | 1,46 | 1,32 | 928 | 42% |

## Ultimo anno, da 50 €

| Conto | Finale | Rendimento annuo | Calo massimo | PF | Sharpe | Trade | Vincenti |
|---|---|---|---|---|---|---|---|
| ORB base 2% | 26,04 € | −48% | −61% | 0,81 | −1,30 | 199 | 45% |
| ORB base 4% | 27,91 € | −44% | −61% | 0,88 | −0,57 | 240 | 45% |
| ORB migliorata 2% | 55,29 € | 11% | −33% | 1,07 | 0,43 | 142 | 44% |
| Rumore 4% | 50,39 € | 1% | −28% | 1,01 | 0,18 | 251 | 34% |
| Rumore 6% | 64,74 € | 29% | −32% | 1,19 | 0,72 | 272 | 36% |
| B 2% | 59,52 € | 19% | −13% | 36,12 | 1,12 | 15 | 87% |
| B 4% | 93,71 € | 87% | −21% | 4,76 | 1,47 | 24 | 79% |
| B 2% + Rumore 4% | 61,64 € | 23% | −20% | 1,18 | 0,69 | 276 | 37% |
| B 4% + Rumore 4% | 108,60 € | 117% | −28% | 1,65 | 1,49 | 298 | 40% |

## 22 anni, da 50 €

| Conto | Finale | Rendimento annuo | Calo massimo | PF | Sharpe | Trade | Vincenti |
|---|---|---|---|---|---|---|---|
| ORB base 2% | 5,96 € | −9% | −91% | 0,95 | −0,07 | 3824 | 41% |
| ORB base 4% | 1,29 € | −15% | −97% | 0,89 | −0,10 | 2353 | 41% |
| ORB migliorata 2% | 3.045 € | 21% | −78% | 1,05 | 0,60 | 3274 | 41% |
| Rumore 4% | 4.504 € | 23% | −43% | 1,17 | 0,87 | 6114 | 39% |
| Rumore 6% | 17.224 € | 30% | −56% | 1,14 | 0,85 | 6041 | 39% |
| B 2% | 818,58 € | 14% | −41% | 2,15 | 0,66 | 455 | 73% |
| B 4% | 9.283 € | 27% | −76% | 2,14 | 0,71 | 455 | 73% |
| B 2% + Rumore 4% | 88.461 € | 40% | −46% | 1,30 | 1,13 | 6561 | 42% |
| B 4% + Rumore 4% | 878.995 € | 56% | −53% | 1,40 | 1,05 | 6528 | 42% |

Su 22 anni gli importi grandi sono teorici: nessun broker esegue senza limiti a quelle dimensioni. Nessuno di questi conti ha avuto chiusure forzate.

## Metriche complete, ultimi 5 anni

| Metrica | ORB base 4% | Rumore 4% | B 2% | B 4% | B 2% + Rumore 4% |
|---|---|---|---|---|---|
| Volatilità annua | 71% | 25% | 26% | 35% | 31% |
| Sharpe | 0,97 | 0,84 | 0,94 | 0,98 | 1,24 |
| Sortino | 1,82 | 1,75 | 1,42 | 1,49 | 2,32 |
| Max drawdown (€) | −779,63 € | −56,60 € | −37,40 € | −56,54 € | −51,12 € |
| Calmar (CAGR / max DD) | 0,92 | 0,53 | 0,69 | 0,80 | 1,81 |
| Durata max drawdown (giorni) | 608 | 589 | 366 | 394 | 262 |
| Mesi positivi | 51% | 54% | 61% | 57% | 66% |
| Mese migliore | 83% | 19% | 17% | 19% | 24% |
| Mese peggiore | −32% | −10% | −19% | −24% | −12% |
| Vincita media (€) | 15,51 € | 0,88 € | 1,86 € | 3,06 € | 1,48 € |
| Perdita media (€) | −12,82 € | −0,51 € | −2,78 € | −4,47 € | −0,87 € |
| Expectancy per trade (€) | 0,37 € | 0,05 € | 0,88 € | 1,48 € | 0,15 € |
| Trade migliore (€) | 289,35 € | 12,42 € | 10,20 € | 13,82 € | 22,07 € |
| Trade peggiore (€) | −47,30 € | −3,25 € | −18,04 € | −24,42 € | −20,93 € |
| Max perdite consecutive | 10 | 20 | 3 | 3 | 20 |
| Spread+slippage pagati (€) | 451,59 € | 39,48 € | 1,92 € | 3,78 € | 66,93 € |
| Swap pagati (€) | 0,00 € | 0,00 € | 21,82 € | 40,52 € | 31,89 € |

## Anno per anno, 5 anni

| Anno | ORB base 4% | Rumore 4% | B 2% | B 4% | B 2% + Rumore 4% |
|---|---|---|---|---|---|
| 2022 | +124% (116,83 €) | +43% (77,75 €) | −0% (50,91 €) | −5% (53,64 €) | +41% (77,71 €) |
| 2023 | +55% (180,57 €) | +16% (90,23 €) | +28% (64,92 €) | +27% (67,92 €) | +42% (110,67 €) |
| 2024 | +224% (585,61 €) | +32% (119,27 €) | +48% (96,34 €) | +75% (118,62 €) | +87% (206,86 €) |
| 2025 | +37% (801,56 €) | −9% (108,57 €) | +13% (108,74 €) | +21% (143,85 €) | +1% (209,04 €) |
| 2026 | −37% (504,79 €) | +17% (127,31 €) | +34% (145,75 €) | +48% (213,17 €) | +36% (284,73 €) |

Il 2022 parte dal conto a fine dicembre 2021. Il 2026 arriva al 10/12.

## Partendo in momenti diversi: 69 conti da 5 anni

Un conto nuovo da 50 € ogni 3 mesi dal 2004. I periodi si sovrappongono, quindi non sono prove indipendenti.

| Conto | Finale mediano | Peggiore | Migliore | In perdita | Calo peggiore | Batte B 2% | Batte B 4% |
|---|---|---|---|---|---|---|---|
| ORB base 2% | 38,49 € | 10,62 € | 332,69 € | 64% | −82% | 20% | 7% |
| ORB base 4% | 16,37 € | 1,73 € | 1.382 € | 70% | −97% | 16% | 16% |
| ORB migliorata 2% | 122,67 € | 34,46 € | 901,52 € | 9% | −76% | 61% | 46% |
| Rumore 4% | 163,56 € | 90,55 € | 280,55 € | 0% | −43% | 77% | 48% |
| Rumore 6% | 244,00 € | 118,33 € | 477,87 € | 0% | −56% | 96% | 67% |
| B 2% | 101,94 € | 62,09 € | 174,65 € | 0% | −46% | – | 1% |
| B 4% | 178,05 € | 66,99 € | 612,16 € | 0% | −76% | 99% | – |
| B 2% + Rumore 4% | 284,73 € | 176,96 € | 597,41 € | 0% | −46% | 100% | 87% |
| B 4% + Rumore 4% | 496,33 € | 206,71 € | 1.469 € | 0% | −54% | 100% | 100% |

## Quanto è solida la zona di rumore

| Prova | PF 2004–2021 | PF ultimi 5 anni |
|---|---|---|
| Normale | 1,24 | 1,22 |
| Costi doppi | 1,14 | 1,13 |
| Costi tripli | 1,05 | 1,04 |
| 5 minuti di ritardo | 1,18 | 1,15 |
| 15 minuti di ritardo | 1,16 | 1,20 |
| Costi fissi in punti | 0,86 | 1,20 |

Con 13 combinazioni di parametri vicine il profit factor resta sopra 1: 1,04–1,30 prima e 1,03–1,27 dopo. Con B si muove in modo quasi indipendente (correlazione giornaliera −0,08).

## Limiti

- **I costi decidono tutto.** Sono circa 290 trade l'anno con un margine piccolo: con costi tripli il guadagno sparisce quasi del tutto.
- **Con costi fissi in punti, uguali a quelli di oggi, prima del 2021 perdeva** (PF 0,86). Il risultato lungo vale solo se in passato lo spread era più piccolo in proporzione al prezzo.
- **L'ultimo anno è debole:** da sola al 4% porta 50 € a 50,39 €.
- **La verifica non è del tutto vergine:** lo studio è del 2024 e i suoi autori conoscevano già parte degli ultimi 5 anni.
- **I livelli di rischio della coppia sono esempi,** non scelti in anticipo su dati separati.
- **Va automatizzata:** 12 controlli al giorno fra le 10:00 e le 15:30 di New York.

Per riprodurre: `python scripts/orb_migliorata.py dati/ .`, `python scripts/orb_contro_b.py dati/ .` e `python scripts/report_orb.py .` (circa 1 minuto in tutto). `orb_contro_b.py` richiede i risultati di `pf_conto.py`.
