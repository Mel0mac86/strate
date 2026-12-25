# Trailing stop provato in modi diversi

**Strategia:** B 2% + zona di rumore 4%, costi inclusi. Scelta sul 2004–2021, verifica sugli ultimi 5 anni (11/12/2021 – 10/12/2026).

> Non è una consulenza finanziaria: sono risultati passati di un backtest.

## In breve

- **I trailing stop classici peggiorano la strategia:** distanza fissa, dopo un certo guadagno, a percentuale, sui minimi precedenti. Nel 2004–2021 70 su 71 hanno guadagnato meno della versione attuale.
- **Uno funziona, sulla zona di rumore: uscire quando il prezzo torna oltre il prezzo medio della giornata.** Nei 5 anni 50 € diventano 315,78 € invece di 284,73 €, con lo stesso calo. Sull'ultimo anno però non aiuta (vedi sotto).
- **Su B, vendere non subito ma con un trailing a 1 ATR** ha superato la selezione, ma è fragile: funziona solo con certe distanze, migliora 10 anni su 23 e sul conto aggiunge poco. Lo lascerei fuori.

## L'uscita sul prezzo medio

Ai controlli ogni 30 minuti si guarda anche il prezzo medio della seduta, cioè la media dalle 9:30 di New York di (massimo + minimo + chiusura) / 3 delle candele a 5 minuti.

- **Acquisto:** esce se il prezzo è rientrato nella zona, come ora, **oppure se è sotto il prezzo medio**.
- **Vendita allo scoperto:** al contrario.
- Dopo l'uscita non rientra finché il segnale non cambia.

Il prezzo medio segue lentamente il mercato, quindi fa da trailing stop senza farsi buttare fuori dalle oscillazioni normali. Assomiglia al VWAP usato nello studio originale, che qui non si può calcolare perché mancano i volumi.

| Controllo ogni | 2004–2021 | Ultimi 5 anni |
|---|---|---|
| 5 minuti | 117,4 ATR (+1,8) | 30,6 ATR (+2,0) |
| 10 minuti | 125,2 ATR (+9,5) | 28,4 ATR (−0,2) |
| 15 minuti | 127,1 ATR (+11,4) | 34,0 ATR (+5,4) |
| 30 minuti | 121,0 ATR (+5,4) | 31,4 ATR (+2,8) |
| 60 minuti | 117,3 ATR (+1,7) | 30,6 ATR (+2,0) |

Fra parentesi la differenza con la versione attuale. Migliora nel 2004–2021 con ogni frequenza di controllo e in 4 casi su 5 dopo. Nella versione a 30 minuti migliora 17 anni su 23. **Il vantaggio però è piccolo:** cambia solo 67 trade su 1446 negli ultimi 5 anni, e pescando a caso le giornate il vantaggio sparisce nel 16% dei casi nel 2004–2021 e nell'8% dopo: è probabile, non certo.

## B: lasciar correre il guadagno

Quando l'RSI supera 70, invece di vendere si mette uno stop sotto il massimo raggiunto e si segue il prezzo.

| Distanza dello stop | 2004–2021 | Ultimi 5 anni |
|---|---|---|
| 0,1 ATR | 115,8 ATR (−0,4) | 49,9 ATR (+2,8) |
| 0,25 ATR | 117,8 ATR (+1,6) | 64,2 ATR (+17,1) |
| 0,5 ATR | 124,2 ATR (+8,0) | 62,4 ATR (+15,3) |
| 0,75 ATR | 132,4 ATR (+16,1) | 51,6 ATR (+4,6) |
| 0,9 ATR | 149,7 ATR (+33,5) | 55,0 ATR (+8,0) |
| 1 ATR | 140,8 ATR (+24,6) | 57,1 ATR (+10,1) |
| 1,1 ATR | 143,2 ATR (+27,0) | 54,9 ATR (+7,9) |
| 1,25 ATR | 134,1 ATR (+17,9) | 44,4 ATR (−2,6) |
| 1,5 ATR | 120,4 ATR (+4,2) | 27,7 ATR (−19,3) |
| 2 ATR | 114,3 ATR (−1,9) | 24,6 ATR (−22,4) |

Fra 0,25 e 1,1 ATR migliora, da 1,25 in poi negli ultimi 5 anni peggiora, perché la posizione resta aperta e fa perdere gli ingressi successivi. Quasi tutto il vantaggio viene da pochi periodi: i 5 giorni d'ingresso migliori valgono +28,1 ATR su +24,6 nel 2004–2021 e +18,2 su +10,1 dopo.

## Sul conto da 50 €

| Variante | 5 anni | Calo 5 anni | PF 5 anni | 3 anni | Ultimo anno | 22 anni (teorico) | Mediana di 69 conti da 5 anni | Batte la versione attuale |
|---|---|---|---|---|---|---|---|---|
| **Com'è ora** | 284,73 € | −23% | 1,31 | 175,86 € | 61,64 € | 88.461 € | 284,73 € | – |
| **Zona: uscita anche sul prezzo medio** | 315,78 € | −23% | 1,33 | 193,29 € | 76,50 € | 124.524 € | 314,06 € | 93% |
| B: lascia correre con trailing a 1 ATR | 292,41 € | −26% | 1,29 | 177,54 € | 62,43 € | 149.168 € | 316,22 € | 84% |
| Tutti e due | 338,37 € | −25% | 1,33 | 193,42 € | 69,96 € | 202.844 € | 347,63 € | 99% |
| Zona: trailing fisso a 0,25 ATR | 243,94 € | −20% | 1,34 | 142,35 € | 54,30 € | 15.208 € | 245,81 € | 17% |
| Zona: trailing a 0,5 ATR dopo 0,5 ATR di guadagno | 283,74 € | −33% | 1,31 | 162,80 € | 88,44 € | 50.212 € | 270,68 € | 29% |
| B: trailing fisso a 2 ATR | 143,06 € | −33% | 1,15 | 96,44 € | 51,82 € | 8.603 € | 176,15 € | 3% |
| B: trailing a 0,5 ATR dopo 1 ATR di guadagno | 220,58 € | −29% | 1,25 | 121,86 € | 62,19 € | 39.684 € | 250,21 € | 1% |

I 69 conti si sovrappongono e comprendono gli anni usati per la scelta: la prova che conta sono gli ultimi 5 anni.

**Correzione sull'ultimo anno.** Il salto da 61,64 € a 76,50 € non viene dalla regola: in quell'anno cambia solo 13 uscite, con effetto quasi nullo. Il resto è arrotondamento al lotto minimo su un conto molto piccolo. Nell'emulatore di MT4 l'Expert Advisor fa 77,66 € con l'uscita e 78,42 € senza; con 10.000 € sono 13.699 € e 13.903 €. Sui 5 anni invece il vantaggio resta: 63.909 € contro 56.830 €.

## Tutti gli 83 trailing provati

Somma dei risultati in ATR (escursioni medie giornaliere); fra parentesi la differenza con la versione attuale. In grassetto quelli che migliorano in tutte e due le metà del 2004–2021.

| Strategia | Trailing stop | 2004–2021 | Ultimi 5 anni |
|---|---|---|---|
| Zona | a 0,15 ATR dal massimo | 8,0 (−107,7) | 5,1 (−23,5) |
| Zona | a 0,25 ATR dal massimo | 62,7 (−53,0) | 19,3 (−9,3) |
| Zona | a 0,35 ATR dal massimo | 100,3 (−15,4) | 25,4 (−3,2) |
| Zona | a 0,5 ATR dal massimo | 107,6 (−8,0) | 24,8 (−3,8) |
| Zona | a 0,75 ATR dal massimo | 109,5 (−6,2) | 22,0 (−6,6) |
| Zona | a 1 ATR dal massimo | 117,8 (+2,2) | 27,1 (−1,5) |
| Zona | a 0,15 ATR dal massimo, solo dopo 0,25 ATR di guadagno | 59,7 (−56,0) | 14,4 (−14,2) |
| Zona | a 0,25 ATR dal massimo, solo dopo 0,25 ATR di guadagno | 74,6 (−41,0) | 21,5 (−7,1) |
| Zona | a 0,5 ATR dal massimo, solo dopo 0,25 ATR di guadagno | 107,7 (−8,0) | 25,6 (−3,0) |
| Zona | a 0,15 ATR dal massimo, solo dopo 0,5 ATR di guadagno | 77,6 (−38,0) | 24,1 (−4,5) |
| Zona | a 0,25 ATR dal massimo, solo dopo 0,5 ATR di guadagno | 80,3 (−35,4) | 23,4 (−5,2) |
| Zona | a 0,5 ATR dal massimo, solo dopo 0,5 ATR di guadagno | 102,8 (−12,8) | 25,5 (−3,1) |
| Zona | a 0,15 ATR dal massimo, solo dopo 1 ATR di guadagno | 104,4 (−11,3) | 23,4 (−5,2) |
| Zona | a 0,25 ATR dal massimo, solo dopo 1 ATR di guadagno | 103,1 (−12,6) | 22,9 (−5,7) |
| Zona | a 0,5 ATR dal massimo, solo dopo 1 ATR di guadagno | 108,9 (−6,7) | 25,5 (−3,1) |
| Zona | dopo 0,25 ATR di guadagno, restituisce al massimo il 30% | 65,2 (−50,4) | 10,1 (−18,5) |
| Zona | dopo 0,25 ATR di guadagno, restituisce al massimo il 50% | 73,5 (−42,1) | 15,4 (−13,2) |
| Zona | dopo 0,25 ATR di guadagno, restituisce al massimo il 70% | 97,0 (−18,7) | 25,0 (−3,6) |
| Zona | dopo 0,5 ATR di guadagno, restituisce al massimo il 30% | 77,8 (−37,9) | 19,9 (−8,7) |
| Zona | dopo 0,5 ATR di guadagno, restituisce al massimo il 50% | 88,8 (−26,8) | 23,7 (−4,9) |
| Zona | dopo 0,5 ATR di guadagno, restituisce al massimo il 70% | 104,4 (−11,3) | 26,7 (−1,9) |
| Zona | dopo 1 ATR di guadagno, restituisce al massimo il 30% | 107,9 (−7,7) | 22,3 (−6,3) |
| Zona | dopo 1 ATR di guadagno, restituisce al massimo il 50% | 107,2 (−8,5) | 27,4 (−1,2) |
| Zona | dopo 1 ATR di guadagno, restituisce al massimo il 70% | 110,4 (−5,2) | 28,9 (+0,3) |
| Zona | a 0,15 ATR, conta solo la chiusura della candela | 55,0 (−60,7) | 12,9 (−15,7) |
| Zona | a 0,25 ATR, conta solo la chiusura della candela | 91,5 (−24,2) | 27,0 (−1,6) |
| Zona | a 0,5 ATR, conta solo la chiusura della candela | 107,2 (−8,4) | 23,9 (−4,7) |
| Zona | a 0,75 ATR, conta solo la chiusura della candela | 114,3 (−1,4) | 28,9 (+0,4) |
| Zona | a 0,15 ATR, aggiornato ogni 30 minuti | 27,9 (−87,7) | 13,6 (−15,0) |
| Zona | a 0,25 ATR, aggiornato ogni 30 minuti | 62,3 (−53,4) | 25,7 (−2,9) |
| Zona | a 0,5 ATR, aggiornato ogni 30 minuti | 97,8 (−17,8) | 26,5 (−2,1) |
| Zona | sotto il minimo delle ultime 3 candele da 5 minuti | −27,1 (−142,8) | 0,8 (−27,8) |
| Zona | sotto il minimo delle ultime 6 candele da 5 minuti | 26,6 (−89,0) | 8,2 (−20,4) |
| Zona | sotto il minimo delle ultime 12 candele da 5 minuti | 64,4 (−51,3) | 17,8 (−10,8) |
| Zona | sotto il minimo delle ultime 24 candele da 5 minuti | 104,0 (−11,7) | 27,3 (−1,3) |
| Zona | a 0,15 ATR, solo dopo le 14:00 | 52,5 (−63,2) | 6,3 (−22,2) |
| Zona | a 0,25 ATR, solo dopo le 14:00 | 72,4 (−43,3) | 16,3 (−12,3) |
| Zona | a 0,5 ATR, solo dopo le 14:00 | 107,4 (−8,3) | 23,1 (−5,4) |
| Zona | a 0,15 ATR, solo dopo le 15:00 | 73,5 (−42,2) | 18,9 (−9,7) |
| Zona | a 0,25 ATR, solo dopo le 15:00 | 87,9 (−27,7) | 22,3 (−6,3) |
| Zona | a 0,5 ATR, solo dopo le 15:00 | 110,5 (−5,1) | 24,1 (−4,5) |
| Zona | sul limite della zona, controllato ogni 5 minuti | 74,9 (−40,8) | 15,3 (−13,3) |
| Zona | sul limite della zona, controllato ogni 15 minuti | 108,0 (−7,7) | 27,1 (−1,4) |
| Zona | **sul prezzo medio della giornata, controllato ogni 5 minuti** | 117,4 (+1,8) | 30,6 (+2,0) |
| Zona | **sul prezzo medio della giornata, controllato ogni 30 minuti** | 121,0 (+5,4) | 31,4 (+2,8) |
| Zona | tiene anche se rientra nella zona, stop a 0,25 ATR | 75,8 (−39,9) | 21,5 (−7,1) |
| Zona | tiene anche se rientra nella zona, stop a 0,5 ATR | 118,7 (+3,1) | 31,8 (+3,2) |
| Zona | tiene anche se rientra nella zona, stop a 0,75 ATR | 113,9 (−1,7) | 23,5 (−5,1) |
| Zona | tiene anche se rientra nella zona, stop a 1 ATR | 96,6 (−19,0) | 34,6 (+6,0) |
| Zona | tiene anche se rientra nella zona, stop a 1,5 ATR | 106,6 (−9,1) | 32,6 (+4,1) |
| B | a 1 ATR dal massimo | 13,8 (−102,4) | −2,1 (−49,1) |
| B | a 1,5 ATR dal massimo | 18,9 (−97,4) | 1,4 (−45,6) |
| B | a 2 ATR dal massimo | 36,3 (−79,9) | 8,9 (−38,1) |
| B | a 3 ATR dal massimo | 45,4 (−70,8) | 31,5 (−15,6) |
| B | a 4 ATR dal massimo | 75,0 (−41,2) | 44,0 (−3,0) |
| B | a 5 ATR dal massimo | 74,6 (−41,6) | 45,6 (−1,5) |
| B | a 0,25 ATR dal massimo, solo dopo 0,5 ATR di guadagno | 61,3 (−54,9) | 10,3 (−36,8) |
| B | a 0,5 ATR dal massimo, solo dopo 0,5 ATR di guadagno | 55,5 (−60,8) | 8,9 (−38,1) |
| B | a 1 ATR dal massimo, solo dopo 0,5 ATR di guadagno | 49,0 (−67,2) | 9,2 (−37,9) |
| B | a 0,25 ATR dal massimo, solo dopo 1 ATR di guadagno | 93,3 (−23,0) | 30,3 (−16,7) |
| B | a 0,5 ATR dal massimo, solo dopo 1 ATR di guadagno | 89,9 (−26,3) | 30,2 (−16,8) |
| B | a 1 ATR dal massimo, solo dopo 1 ATR di guadagno | 89,5 (−26,7) | 28,1 (−18,9) |
| B | a 0,25 ATR dal massimo, solo dopo 1,5 ATR di guadagno | 107,9 (−8,3) | 38,4 (−8,6) |
| B | a 0,5 ATR dal massimo, solo dopo 1,5 ATR di guadagno | 106,4 (−9,8) | 37,9 (−9,1) |
| B | a 1 ATR dal massimo, solo dopo 1,5 ATR di guadagno | 105,0 (−11,2) | 37,2 (−9,8) |
| B | dopo 0,5 ATR di guadagno, restituisce al massimo il 30% | 57,7 (−58,5) | 11,4 (−35,7) |
| B | dopo 0,5 ATR di guadagno, restituisce al massimo il 50% | 52,5 (−63,8) | 10,9 (−36,1) |
| B | dopo 0,5 ATR di guadagno, restituisce al massimo il 70% | 52,7 (−63,5) | 15,2 (−31,8) |
| B | dopo 1 ATR di guadagno, restituisce al massimo il 30% | 90,0 (−26,3) | 30,3 (−16,8) |
| B | dopo 1 ATR di guadagno, restituisce al massimo il 50% | 84,9 (−31,3) | 29,8 (−17,3) |
| B | dopo 1 ATR di guadagno, restituisce al massimo il 70% | 87,9 (−28,3) | 32,9 (−14,1) |
| B | a 1 ATR, conta solo la chiusura della candela | 26,1 (−90,1) | 17,8 (−29,2) |
| B | a 2 ATR, conta solo la chiusura della candela | 21,3 (−94,9) | 39,0 (−8,0) |
| B | a 3 ATR, conta solo la chiusura della candela | 64,4 (−51,8) | 41,8 (−5,2) |
| B | sotto il minimo di ieri | 0,2 (−116,0) | −5,7 (−52,7) |
| B | sotto il minimo degli ultimi 2 giorni | 0,7 (−115,6) | 4,7 (−42,3) |
| B | sotto il minimo degli ultimi 3 giorni | 3,3 (−113,0) | 2,4 (−44,6) |
| B | sotto il minimo degli ultimi 5 giorni | 2,6 (−113,6) | 8,7 (−38,3) |
| B | dopo RSI > 70 non vende, segue il prezzo a 0,5 ATR | 124,2 (+8,0) | 62,4 (+15,3) |
| B | **dopo RSI > 70 non vende, segue il prezzo a 1 ATR** | 140,8 (+24,6) | 57,1 (+10,1) |
| B | dopo RSI > 70 non vende, segue il prezzo a 1,5 ATR | 120,4 (+4,2) | 27,7 (−19,3) |
| B | dopo RSI > 70 non vende, segue il prezzo a 2 ATR | 114,3 (−1,9) | 24,6 (−22,4) |
| B | dopo RSI > 70 non vende, segue il prezzo a 3 ATR | 51,4 (−64,8) | 23,9 (−23,1) |

## Limiti

- Con 83 prove qualcuna può passare per caso. L'uscita sul prezzo medio è più credibile perché regge quasi sempre cambiando la frequenza di controllo e ha una logica già nota (il VWAP dello studio).
- Lo stop è calcolato su candele a 5 minuti per la zona e giornaliere per B: il percorso dentro la candela non si conosce, e nel dubbio ho contato il caso peggiore.
- L'uscita sul prezzo medio è nell'Expert Advisor `B_ZONA_RUMORE.mq4` dalla versione 1.10, con l'opzione `UscitaPrezzoMedio` ([B_ZONA_RUMORE.md](B_ZONA_RUMORE.md)).

Per riprodurre: `python scripts/trailing.py dati/ .`, `python scripts/trailing_conto.py dati/ .` e `python scripts/report_trailing.py .` (meno di 1 minuto in tutto).
