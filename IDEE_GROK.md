# Le 5 idee di Grok alla prova

**Strategia di partenza:** B 2% + zona di rumore 4%, costi inclusi. Ultimi 5 anni = 11/12/2021 – 10/12/2026.

> Non è una consulenza finanziaria: sono risultati passati di un backtest.

## In breve

- **Nessuna delle 5 idee vale l'aggiunta all'Expert Advisor.** Così come le ha scritte, quattro non superano la selezione. L'isteresi la supera, ma negli ultimi 5 anni il vantaggio è quasi zero.
- **La migliore resta l'uscita sul prezzo medio della giornata** trovata prima ([TRAILING_STOP.md](TRAILING_STOP.md)): 50 € → 315,78 € in 5 anni invece di 284,73 €.
- **L'idea 5 (B in due stadi) è la più interessante,** ma nel 2004–2012 peggiorava e con 50 € spesso non si può eseguire: una posizione da un lotto minimo non si divide a metà.

## La regola

Un'idea passa se migliora il risultato **sia** nel 2004–2012 **sia** nel 2013–2021. Gli ultimi 5 anni servono solo da verifica. Le idee 1 e 4 cambiano il rischio dei trade: le confronto a parità di rischio totale, altrimenti vincerebbe chi rischia di più.

## Risultati

Differenza con la strategia com'è ora, in ATR (escursioni medie giornaliere). In grassetto la versione scritta da Grok, sotto i valori vicini.

| Idea | 2004–2012 | 2013–2021 | Passa | Ultimi 5 anni | PF ultimi 5 anni (ora) | Anni migliori |
|---|---|---|---|---|---|---|
| **0. Uscita sul prezzo medio (già trovata)** | +2,8 | +2,6 | sì | +2,8 | 1,26 (1,22) | 17 su 23 |
| **1. Rischio per ora 5 / 4 / 2,5%** | −0,8 | +4,0 | no | −7,1 | 1,16 (1,22) | 10 su 23 |
| 1b. Al contrario: 2,5 / 4 / 5% | −0,6 | −4,3 | no | +6,8 | 1,30 (1,22) | 12 su 23 |
| **2. B solo se ATR20 ≤ 1,3 × ATR60** | −0,4 | +2,8 | no | −4,5 | 2,53 (2,69) | 3 su 23 |
| 2b. con 1,2 | +4,5 | +7,3 | sì | −6,2 | 2,49 (2,69) | 8 su 23 |
| 2c. con 1,5 | +0,0 | −1,6 | no | +0,0 | 2,69 (2,69) | 0 su 23 |
| **3. Isteresi 0,25** | +12,4 | +0,3 | sì | +0,6 | 1,22 (1,22) | 15 su 23 |
| 3b. con 0,15 | +10,8 | +4,1 | sì | +0,4 | 1,22 (1,22) | 14 su 23 |
| 3c. con 0,35 | +14,8 | +1,7 | sì | −0,3 | 1,20 (1,22) | 15 su 23 |
| **4. Conferma dell'altro indice 4 / 2 / 0%** | +9,3 | −5,6 | no | +6,3 | 1,26 (1,22) | 16 su 23 |
| 4b. 4 / 4 / 0% | +0,0 | −3,1 | no | +0,0 | 1,22 (1,22) | 18 su 23 |
| 4c. 4 / 0 / 0% | +27,6 | −10,5 | no | +18,7 | 1,31 (1,22) | 16 su 23 |
| **5. B in due stadi, trailing 0,75** | −1,7 | +17,0 | no | +5,7 | 2,67 (2,69) | 13 su 23 |
| 5b. trailing 0,5 | −2,1 | +8,9 | no | +7,3 | 2,78 (2,69) | 12 su 23 |
| 5c. trailing 1 | −1,9 | +21,5 | no | +3,9 | 2,44 (2,69) | 11 su 23 |

## Una per una

1. **Rischio per ora: no.** Nel 2004–2021 i trade delle 10:00–10:30 rendevano appena più degli altri (0,029 ATR a trade contro 0,023 dalle 13:30). Negli ultimi 5 anni è successo l'opposto: 0,005 contro 0,060. L'ora non è un criterio stabile, e infatti nemmeno il contrario (1b) supera la selezione.
2. **Filtro di volatilità su B: no.** Negli ultimi 5 anni avrebbe tolto 5 trade che insieme guadagnavano 4,5 ATR. Le 8 perdite peggiori sono arrivate con volatilità normale: ATR20/ATR60 fra 0,97 e 1,12, quindi il filtro non ne avrebbe evitata nessuna. La versione più severa (2b, con 1,2) supera la selezione, ma negli ultimi 5 anni peggiora.
3. **Isteresi in uscita: passa, ma non basta.** Bene nel 2004–2012, poi il vantaggio si riduce fino a +0,6 ATR in 5 anni. Nell'ultimo anno 50 € diventano 49,09 € invece di 61,64 €.
4. **Conferma dell'altro indice: no.** Alza il profit factor, ma nel 2013–2021 rendeva meno a parità di rischio. Con 50 €, inoltre, dimezzare il rischio fa saltare più trade per il lotto minimo.
5. **B in due stadi: quasi.** Migliora nel 2013–2021 e dopo, peggiora di poco nel 2004–2012. Il 408,54 € da 50 € è gonfiato: il simulatore apre due mezze posizioni, ognuna arrotondata al lotto minimo, e su B finisce per aprire dal 14% al 45% in più, secondo l'anno. Con 10.000 €, dove questo effetto quasi sparisce, il guadagno passa da 62.885 € a 69.570 €, come l'uscita sul prezzo medio (70.957 €).

## Sul conto

Versioni scritte da Grok, con i rischi indicati da lui.

| Variante | 50 €, 5 anni | Calo | 50 €, 3 anni | 50 €, ultimo anno | 10.000 €, 5 anni | Calo | Mediana di 69 conti da 5 anni (50 €) |
|---|---|---|---|---|---|---|---|
| Com'è ora | 284,73 € | −23% | 175,86 € | 61,64 € | 62.885 € | −26% | 284,73 € |
| 0. Uscita sul prezzo medio (già trovata) | 315,78 € | −23% | 193,29 € | 76,50 € | 70.957 € | −25% | 314,06 € |
| 1. Rischio per ora 5 / 4 / 2,5% | 234,21 € | −27% | 153,67 € | 66,78 € | 45.668 € | −30% | 298,26 € |
| 2. B solo se ATR20 ≤ 1,3 × ATR60 | 269,15 € | −24% | 166,46 € | 61,64 € | 57.601 € | −26% | 284,39 € |
| 3. Isteresi 0,25 | 299,95 € | −24% | 165,72 € | 49,09 € | 63.864 € | −29% | 315,12 € |
| 4. Conferma dell'altro indice 4 / 2 / 0% | 261,70 € | −25% | 184,83 € | 53,10 € | 59.121 € | −27% | 237,43 € |
| 5. B in due stadi, trailing 0,75 | 408,54 € | −28% | 172,25 € | 81,40 € | 69.570 € | −26% | 306,92 € |

I 69 conti si sovrappongono e comprendono gli anni usati per la selezione. Il risultato dell'ultimo anno da 50 € dipende molto dal lotto minimo: il vantaggio dell'uscita sul prezzo medio in quell'anno non viene dalla regola ([TRAILING_STOP.md](TRAILING_STOP.md)).

## Note

- **Non erano tutte nuove:** ora di ingresso e conferma dell'altro indice erano fra i 91 gruppi di [PERDITE.md](PERDITE.md), anche se come filtro e non come rischio ridotto. L'idea 5 è una variante di "lascia correre" di [TRAILING_STOP.md](TRAILING_STOP.md).
- **Idea 5, regola ambigua:** ho interpretato "successivo segnale di rientro in fuori" come la prossima volta che l'RSI(2) supera 70 dopo un nuovo ingresso, e i 12 giorni contati dalla vendita della prima metà.
- **Stop di emergenza:** Grok scrive di "lasciare" `StopEmergenzaZona = 2`, ma nell'Expert Advisor il valore di partenza è 0 (spento). Chi lo vuole deve impostarlo.
- **Rischio diverso:** nella tabella del conto l'idea 4 rischia in media meno delle altre, quindi parte della differenza viene da lì.
- **Troppe prove:** con questa sono più di 200 le varianti provate sugli stessi dati. Ogni nuova idea ha più probabilità di sembrare buona per caso.

Per riprodurre: `python scripts/idee_grok.py dati/ .` e `python scripts/report_idee_grok.py dati/ .` (meno di 1 minuto in tutto).
