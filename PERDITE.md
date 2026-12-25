# Trade in perdita: si possono evitare?

**Strategia:** B 2% + zona di rumore 4%, conto da 50 €, costi inclusi. Ultimi 5 anni = 11/12/2021 – 10/12/2026.

> Non è una consulenza finanziaria: sono risultati passati di un backtest.

## In breve

- **No, non in modo affidabile.** Ho provato 91 gruppi di trade da escludere e 35 uscite diverse. Negli ultimi 5 anni nessun rimedio portato sul conto ha guadagnato più della strategia com'è ora.
- **Le perdite della zona di rumore sono il costo per trovare i pochi trade buoni:** su 1446 trade, 439 arrivano a fine giornata e di solito guadagnano; gli altri 1007 escono prima e quasi sempre perdono poco. All'ingresso i due tipi non si distinguono.
- **Le perdite di B sono poche ma grandi:** 23 su 110, e 8 da sole fanno l'81% del totale perso. Gli stop però tolgono più guadagni che perdite.
- **La perdita che si può davvero ridurre è lo spread:** i costi si mangiano il 29% del guadagno lordo della zona di rumore.

## Da dove vengono le perdite (ultimi 5 anni)

| | Zona di rumore | Strategia B |
|---|---|---|
| Trade persi | 859 su 1446 | 23 su 110 |
| Somma delle perdite | −680,04 € | −84,33 € |
| Somma delle vincite | 783,70 € | 215,40 € |
| Perdita media | −0,15 ATR | −1,21 ATR |
| Vincita media | 0,27 ATR | 0,86 ATR |

ATR = escursione media di una giornata.

### Zona di rumore

| Come esce | Trade | Vincenti | Risultato totale |
|---|---|---|---|
| Il prezzo rientra nella zona | 1007 | 22% | −101,6 ATR |
| Arriva alla chiusura delle 16:00 | 439 | 84% | +130,2 ATR |

- Il 10% dei trade migliori porta +102,9 ATR su un guadagno netto di +28,6: basta perderne pochi per andare in rosso.
- Solo il 9% dei trade persi era stato in guadagno di almeno 0,25 ATR: ci sono pochi guadagni "lasciati sfuggire".
- I trade persi soltanto per colpa dei costi sono 27.

### Strategia B: le perdite peggiori

| Indice | Entrata | Uscita | Risultato |
|---|---|---|---|
| S&P 500 | 24/02/2025 | 18/03/2025 | −5,12 ATR |
| Nasdaq 100 | 24/02/2025 | 18/03/2025 | −5,04 ATR |
| S&P 500 | 21/09/2023 | 09/10/2023 | −3,08 ATR |
| S&P 500 | 19/01/2022 | 31/01/2022 | −2,67 ATR |
| Nasdaq 100 | 03/08/2023 | 22/08/2023 | −2,16 ATR |
| Nasdaq 100 | 14/10/2026 | 22/10/2026 | −1,86 ATR |
| Nasdaq 100 | 18/07/2024 | 01/08/2024 | −1,67 ATR |
| S&P 500 | 03/08/2023 | 15/08/2023 | −0,81 ATR |

Un trade perso dura in media 7,7 giorni di borsa, uno vinto 3,5. Ma chiudere dopo un certo numero di giorni non aiuta (tabella sotto): molti trade lunghi recuperano.

## Si possono riconoscere prima di entrare?

Ho diviso i trade per ora, direzione, indice, giorno, volatilità, trend, gap, trade precedente, conferma dell'altro indice e altro. Un filtro serve solo se i trade che toglie, tutti insieme, **perdono**. Regola: devono perdere sia nel 2004–2012 sia nel 2013–2021. Gli ultimi 5 anni servono solo da verifica.

Su 91 gruppi ne sono passati 3:

| Trade da escludere | 2004–2012 | 2013–2021 | Ultimi 5 anni | Confermato |
|---|---|---|---|---|
| B, quando il calo dal massimo di 20 giorni è piccolo | −2,9 ATR | −0,2 ATR | +16,5 ATR | **no, guadagnavano** |
| Zona, ingressi delle 13:00 | −2,3 ATR | −1,9 ATR | −1,8 ATR | sì, di poco |
| Zona, ingressi delle 13:30 | −0,6 ATR | −3,3 ATR | +4,7 ATR | **no, guadagnavano** |

Con così tanti gruppi, qualcuno passa per caso. Ho provato anche un modello che usa tutte le caratteristiche insieme. Misura: quante volte dà un voto più alto a un trade vinto che a uno perso (50% = come tirare a caso).

| | 2004–2021 | Ultimi 5 anni | Trade giudicati peggiori, ultimi 5 anni | Gli altri |
|---|---|---|---|---|
| Zona di rumore | 57% | **50%** | 0,020 ATR in media | 0,020 ATR in media |
| Strategia B | 61% | **55%** | 0,129 ATR in media | 0,567 ATR in media |

Per la zona di rumore è come lanciare una moneta. Per B i trade giudicati peggiori rendono meno, ma restano in guadagno: toglierli fa perdere soldi.

## Uscite diverse

Somma dei risultati in ATR; fra parentesi la differenza con la strategia com'è ora.

| Strategia | Uscita | 2004–2021 | Ultimi 5 anni |
|---|---|---|---|
| Zona | stop a 0,25 ATR | 126,3 (+10,6) | 23,9 (−4,7) |
| Zona | stop a 0,5 ATR | 115,4 (−0,2) | 26,3 (−2,2) |
| Zona | stop a 0,75 ATR | 114,7 (−0,9) | 28,7 (+0,1) |
| Zona | stop a 1 ATR | 115,3 (−0,4) | 28,6 (+0,0) |
| Zona | stop a 1,5 ATR | 115,6 (−0,1) | 28,6 (+0,0) |
| Zona | stop a 2 ATR | 115,7 (+0,0) | 28,6 (+0,0) |
| Zona | obiettivo a 0,5 ATR | 87,4 (−28,2) | 23,9 (−4,7) |
| Zona | obiettivo a 1 ATR | 110,1 (−5,6) | 23,0 (−5,5) |
| Zona | obiettivo a 1,5 ATR | 118,4 (+2,8) | 26,1 (−2,4) |
| Zona | obiettivo a 2 ATR | 116,4 (+0,7) | 26,0 (−2,6) |
| Zona | stop che segue il prezzo a 0,25 ATR | 62,7 (−53,0) | 19,3 (−9,3) |
| Zona | stop che segue il prezzo a 0,5 ATR | 107,6 (−8,0) | 24,8 (−3,8) |
| Zona | stop che segue il prezzo a 0,75 ATR | 109,5 (−6,2) | 22,0 (−6,6) |
| Zona | stop che segue il prezzo a 1 ATR | 117,8 (+2,2) | 27,1 (−1,5) |
| Zona | stop in pari dopo 0,25 ATR di guadagno | 105,9 (−9,8) | 27,0 (−1,6) |
| Zona | stop in pari dopo 0,5 ATR di guadagno | 114,4 (−1,2) | 26,9 (−1,7) |
| Zona | chiude dopo 15 minuti se è in perdita | 45,5 (−70,2) | 12,6 (−16,0) |
| Zona | chiude dopo 30 minuti se è in perdita | 81,9 (−33,8) | 19,6 (−9,0) |
| Zona | chiude dopo 60 minuti se è in perdita | 113,0 (−2,7) | 21,8 (−6,8) |
| B | stop a 1 ATR | 11,8 (−104,4) | 1,5 (−45,6) |
| B | stop a 1,5 ATR | 39,0 (−77,2) | 15,0 (−32,0) |
| B | stop a 2 ATR | 60,2 (−56,0) | 34,4 (−12,6) |
| B | stop a 3 ATR | 69,8 (−46,5) | 44,4 (−2,6) |
| B | stop a 4 ATR | 85,4 (−30,8) | 43,8 (−3,2) |
| B | stop a 5 ATR | 75,0 (−41,2) | 44,4 (−2,6) |
| B | stop a 6 ATR | 66,9 (−49,4) | 41,4 (−5,6) |
| B | stop a 8 ATR | 97,0 (−19,2) | 47,0 (+0,0) |
| B | stop a 10 ATR | 107,9 (−8,3) | 47,0 (+0,0) |
| B | chiude dopo 3 giorni | 2,8 (−113,5) | 19,1 (−28,0) |
| B | chiude dopo 5 giorni | 33,6 (−82,6) | 35,8 (−11,2) |
| B | chiude dopo 7 giorni | 74,3 (−42,0) | 43,5 (−3,5) |
| B | chiude dopo 10 giorni | 93,9 (−22,3) | 48,0 (+1,0) |
| B | chiude dopo 15 giorni | 113,3 (−2,9) | 45,8 (−1,2) |
| B | chiude al primo guadagno | 55,8 (−60,5) | 19,9 (−27,1) |
| B | chiude sotto la media a 100 giorni | 55,4 (−60,9) | 40,7 (−6,3) |

L'unica che migliorava in tutte e due le metà del 2004–2021 è lo stop a 0,25 ATR sulla zona, e negli ultimi 5 anni ha peggiorato.

Altri tipi di trailing stop, anche su B, sono in [TRAILING_STOP.md](TRAILING_STOP.md): lì una variante migliora di poco.

## Sul conto da 50 €

| Variante | 5 anni | Calo 5 anni | 3 anni | Ultimo anno | 22 anni (teorico) | Mediana di 69 conti da 5 anni | Batte la versione attuale |
|---|---|---|---|---|---|---|---|
| **Com'è ora** | 284,73 € | −23% | 175,86 € | 61,64 € | 88.461 € | 284,73 € | – |
| Zona senza ingressi 13:00 e 13:30 | 264,98 € | −26% | 165,14 € | 64,04 € | 131.027 € | 306,06 € | 77% |
| B senza cali piccoli dal massimo | 236,50 € | −25% | 150,54 € | 53,14 € | 75.796 € | 281,23 € | 61% |
| Tutti e due i filtri | 210,94 € | −26% | 140,89 € | 62,42 € | 103.480 € | 296,09 € | 64% |
| B a metà rischio con volatilità alta | 283,21 € | −22% | 141,75 € | 61,64 € | 95.464 € | 292,16 € | 55% |
| Stop di B a 2 ATR | 235,88 € | −28% | 137,80 € | 53,22 € | 22.023 € | 219,73 € | 6% |
| Stop di B a 5 ATR | 275,56 € | −27% | 175,49 € | 61,64 € | 32.187 € | 227,21 € | 1% |
| Stop di B a 8 ATR | 284,73 € | −23% | 175,86 € | 61,64 € | 57.943 € | 263,88 € | 1% |

I 69 conti partono ogni 3 mesi dal 2004, si sovrappongono e comprendono gli anni usati per scegliere i filtri: lì il vantaggio dei filtri è gonfiato. La prova che conta sono gli ultimi 5 anni.

"B a metà rischio con volatilità alta" l'ho aggiunta dopo aver visto i risultati, quindi non è una verifica indipendente. Rende quasi uguale nei 5 anni e meno nei 3.

## Correzione sullo stop di emergenza

Nelle istruzioni dell'EA avevo scritto che lo stop a 5 ATR su B costa poco. **Era vero solo per gli ultimi 5 anni.** Nel 2004–2021 toglieva il 35% del guadagno di B, perché chiudeva in perdita trade che poi recuperavano.

- **Zona di rumore, `StopEmergenzaZona = 2`:** non è mai scattato in 22 anni, quindi non costa niente. Conviene attivarlo.
- **Strategia B, `StopEmergenzaB`:** 0, oppure 10 come protezione estrema (toglieva il 7% nel 2004–2021 e niente negli ultimi 5 anni).

## Cosa fare

1. **Non aggiungere filtri.** Le perdite fanno parte del metodo.
2. **Scegliere un broker con spread basso:** è l'unica perdita che si evita con certezza.
3. **Se le perdite pesano troppo, abbassare il rischio,** non cambiare i segnali.

Per riprodurre: `python scripts/perdite.py dati/ .`, `python scripts/perdite_conto.py dati/ .` e `python scripts/report_perdite.py .` (meno di 1 minuto in tutto).
