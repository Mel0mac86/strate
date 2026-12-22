# Aprire ogni operazione due volte

<!-- avviso-revisione -->
> **Avviso (dicembre 2026):** questo report è superato da [REVISIONE.md](REVISIONE.md). I risultati valgono solo per il 2023–2026, il periodo su cui le strategie sono state scelte: sul 2004–2023 non reggono. I numeri che includono l'ORB sono inoltre troppo ottimisti (quelli corretti sono in `risultati/corretti/`). **Da non usare per operare con soldi veri.**
<!-- /avviso-revisione -->

**Configurazione:** quella del CAGR massimo di [MASSIMIZZA_CAGR.md](MASSIMIZZA_CAGR.md): RSI(2) + ORB con walk-forward e parametri fissi, rischio standard 4x il livello prudente. **Conto:** 50 € iniziali, micro-lotti, costi, swap, lotti minimi, margine ESMA e chiusura forzata reali. **Periodo:** dall'11/12/2023 al 10/12/2026, più 13 date di partenza (ogni 2 mesi da dicembre 2023 a dicembre 2025) e l'ultimo anno.

> Non è una consulenza finanziaria: sono risultati passati di un backtest. Con rischi così alti il conto può perdere quasi tutto.

Ogni volta che una strategia dà un segnale si aprono **due posizioni** invece di una. Ho provato quattro modi di farlo:

- **A. Due posizioni uguali:** stessa entrata e stessa uscita. Due da 4x raddoppiano il rischio; due da 2x lo dividono in due pezzi.
- **B. Uscita divisa:** la seconda posizione incassa prima con un take profit, la prima segue la regola normale.
- **C. Piramide:** la seconda si apre solo se il trade va in guadagno.
- **D. Media:** la seconda si apre solo se il trade va in perdita, a un prezzo migliore.

Unità di misura: per l'ORB **R** è la distanza fra ingresso e stop; per RSI(2) **ATR** è l'escursione media giornaliera dello strumento. Il **rischio effettivo per segnale** è il rischio davvero preso da tutte le posizioni del segnale, in multipli del livello prudente. Tiene conto del lotto minimo e del margine.

## In breve

1. **Nessuna variante batte la posizione singola da 4x.** È l'unica che resta in guadagno da tutte le 13 date di partenza senza chiusure forzate (CAGR mediano +92,9%). Le varianti con un CAGR più alto lo ottengono rischiando di più, e hanno partenze in perdita.
2. **Due posizioni uguali da 4x vogliono dire rischiare 8x.** CAGR mediano +76,2%, chiusura forzata ESMA in 10 partenze su 13, partenza peggiore −62,3% l'anno. È simile allo standard 8x di [MASSIMIZZA_CAGR.md](MASSIMIZZA_CAGR.md) (CAGR mediano +62,6%, chiusura forzata in 11 partenze su 13): rischiare di più non fa crescere il conto.
3. **Dividere i 4x in due posizioni da 2x sembra rendere di più, ma è un effetto del lotto minimo.** Dal 2023 fa 470,73 € invece di 372,13 €. Ogni posizione piccola viene arrotondata al lotto minimo più spesso (17,9% delle posizioni contro 6,4%), quindi il rischio effettivo sale da 3,57x a 3,90x. Il prezzo: la partenza peggiore passa da +25,3% a −17,0% l'anno e compaiono 2 partenze con chiusura forzata.
4. **Il CAGR più alto sul percorso dal 2023 è di due posizioni da 3x:** +118,6% (521,73 €), CAGR mediano +101,2%. Ma il rischio effettivo è 5,32x, la partenza peggiore fa −22,3% l'anno e il calo peggiore è −81,2%. È come lo standard 5–6x: a volte va meglio, a volte molto peggio.
5. **Il take profit sulla seconda posizione toglie guadagno.** Il guadagno medio per segnale scende per l'ORB da 0,090 R a 0,077 R e per RSI(2) da 0,409 ATR a 0,284–0,377 ATR. Il take profit taglia proprio i trade migliori, quelli che portano gran parte del guadagno.
6. **La piramide con 2x + 2x ha il calo peggiore più piccolo**, ma cresce poco. Partenza peggiore −9,7%, calo peggiore −64,9% (contro −70,9%), nessuna chiusura forzata. Il CAGR mediano però è solo +33,9%.
7. **A 8x il risultato è una lotteria.** Con 2 × 4x e take profit, spostare o no lo stop a pareggio lascia quasi uguale il guadagno medio dell'ORB (0,154 R contro 0,155 R). Eppure dal 2023 una versione finisce a 227,23 € e l'altra a 28,85 €: a quel rischio basta una sequenza diversa di trade per far scattare la chiusura forzata. Anche la media al ribasso con 4x + 4x ha chiusure forzate in 7 partenze su 13.

## 1. Risultati sul conto da 50 €

### Riferimento

| Variante | Rischio previsto per segnale | Rischio effettivo per segnale | Capitale finale | CAGR | Calo max | CAGR mediano (13 partenze) | Partenza peggiore | Partenze in perdita | Calo max peggiore | Partenze con chiusura forzata | Ultimo anno |
|---|---|---|---|---|---|---|---|---|---|---|---|
| **1 posizione da 4x (standard)** | 4x | 3,57x | 372,13 € | +95,3% | −48,7% | +92,9% | +25,3% | 0/13 | −70,9% | 0/13 | +65,9% |

### A. Due posizioni uguali

| Variante | Rischio previsto per segnale | Rischio effettivo per segnale | Capitale finale | CAGR | Calo max | CAGR mediano (13 partenze) | Partenza peggiore | Partenze in perdita | Calo max peggiore | Partenze con chiusura forzata | Ultimo anno |
|---|---|---|---|---|---|---|---|---|---|---|---|
| 2 × 4x | 8x | 6,56x | 273,27 € | +76,2% | −83,6% | +76,2% | −62,3% | 6/13 | −93,6% | 10/13 | −23,9% |
| 2 × 3x | 6x | 5,32x | 521,73 € | +118,6% | −67,9% | +101,2% | −22,3% | 1/13 | −81,2% | 2/13 | +106,2% |
| 2 × 2x | 4x | 3,90x | 470,73 € | +111,3% | −43,1% | +96,4% | −17,0% | 2/13 | −79,5% | 2/13 | +34,8% |
| 2 × 4x solo sull'ORB | 8x ORB, 4x RSI(2) | 6,55x | 336,93 € | +89,0% | −58,2% | +80,6% | −30,1% | 1/13 | −79,9% | 0/13 | +21,6% |
| 2 × 4x solo su RSI(2) | 8x RSI(2), 4x ORB | 4,31x | 31,65 € | −14,1% | −95,6% | −17,9% | −36,0% | 12/13 | −95,6% | 12/13 | −47,9% |

### B. Uscita divisa

| Variante | Rischio previsto per segnale | Rischio effettivo per segnale | Capitale finale | CAGR | Calo max | CAGR mediano (13 partenze) | Partenza peggiore | Partenze in perdita | Calo max peggiore | Partenze con chiusura forzata | Ultimo anno |
|---|---|---|---|---|---|---|---|---|---|---|---|
| 2 × 2x, la 2ª chiude a +0,5 ATR / +1R | 4x | 4,08x | 249,86 € | +71,0% | −51,7% | +48,3% | −33,4% | 3/13 | −94,0% | 3/13 | +9,5% |
| 2 × 2x, la 2ª chiude a +1 ATR / +2R | 4x | 4,01x | 263,82 € | +74,2% | −49,1% | +29,8% | −27,8% | 2/13 | −79,6% | 2/13 | +2,2% |
| 2 × 4x, la 2ª chiude a +0,5 ATR / +1R | 8x | 7,00x | 227,23 € | +65,7% | −88,6% | +65,7% | −29,8% | 4/13 | −92,3% | 8/13 | +9,7% |
| 2 × 4x, la 2ª chiude a +0,5 ATR / +1R, poi stop a pareggio (ORB) | 8x | 7,43x | 28,85 € | −16,8% | −96,3% | −16,8% | −28,7% | 7/13 | −96,3% | 8/13 | −25,9% |

### C. Piramide

| Variante | Rischio previsto per segnale | Rischio effettivo per segnale | Capitale finale | CAGR | Calo max | CAGR mediano (13 partenze) | Partenza peggiore | Partenze in perdita | Calo max peggiore | Partenze con chiusura forzata | Ultimo anno |
|---|---|---|---|---|---|---|---|---|---|---|---|
| 4x + 2ª da 4x se in guadagno (ORB a +0,5R) | 8x | 5,71x | 240,07 € | +68,8% | −60,9% | +65,1% | −44,4% | 5/13 | −87,6% | 1/13 | −24,6% |
| 4x + 2ª da 4x se in guadagno (ORB a +1R, stop a pareggio) | 8x | 5,32x | 104,79 € | +28,0% | −75,0% | −16,3% | −31,9% | 7/13 | −82,3% | 4/13 | −37,1% |
| 2x + 2ª da 2x se in guadagno (ORB a +0,5R) | 4x | 3,42x | 224,96 € | +65,1% | −39,6% | +33,9% | −9,7% | 3/13 | −64,9% | 0/13 | −4,0% |

### D. Media

| Variante | Rischio previsto per segnale | Rischio effettivo per segnale | Capitale finale | CAGR | Calo max | CAGR mediano (13 partenze) | Partenza peggiore | Partenze in perdita | Calo max peggiore | Partenze con chiusura forzata | Ultimo anno |
|---|---|---|---|---|---|---|---|---|---|---|---|
| 4x + 2ª da 4x se in perdita (ORB a −0,5R) | 8x | 5,68x | 216,44 € | +63,0% | −86,1% | +71,3% | −44,2% | 4/13 | −95,1% | 7/13 | −45,0% |
| 2x + 2ª da 2x se in perdita (ORB a −0,5R) | 4x | 3,36x | 279,90 € | +77,6% | −49,9% | +49,1% | −34,0% | 3/13 | −83,9% | 3/13 | +9,9% |

Per confronto, da [MASSIMIZZA_CAGR.md](MASSIMIZZA_CAGR.md) con una sola posizione: standard 5x CAGR mediano +89,9% e partenza peggiore −76,2%; 6x +101,8% e −41,7%; 8x +62,6% e −55,6%.

Raddoppiare solo l'ORB regge meglio che raddoppiare tutto: nessuna chiusura forzata, ma CAGR mediano +80,6%, sotto lo standard. Raddoppiare RSI(2) invece fa saltare il conto (12 partenze su 13 con chiusura forzata). RSI(2) apre su più indici insieme e nei giorni di crollo il margine non basta, come già visto in [MASSIMIZZA_CAGR.md](MASSIMIZZA_CAGR.md).

## 2. Il vantaggio di ogni struttura, prima dei costi

Questa tabella non dipende dal conto da 50 €: somma il risultato di tutte le posizioni di ogni segnale, pesate per la loro dimensione, in multipli del rischio di una posizione standard. Così si vede se la seconda posizione aggiunge davvero vantaggio o solo rischio.

| Variante | Seconde posizioni aperte | ORB: guadagno medio per segnale | RSI(2): guadagno medio per segnale | Posizioni arrotondate al lotto minimo |
|---|---|---|---|---|
| 1 posizione da 4x (standard) | 0 su 1619 | 0,090 R | 0,409 ATR | 6,4% |
| 2 × 4x | 1619 su 1619 | 0,179 R | 0,818 ATR | 4,9% |
| 2 × 3x | 1619 su 1619 | 0,135 R | 0,614 ATR | 9,9% |
| 2 × 2x | 1619 su 1619 | 0,090 R | 0,409 ATR | 17,9% |
| 2 × 4x solo sull'ORB | 1474 su 1619 | 0,179 R | 0,409 ATR | 5,8% |
| 2 × 4x solo su RSI(2) | 145 su 1619 | 0,090 R | 0,818 ATR | 24,2% |
| 2 × 2x, la 2ª chiude a +0,5 ATR / +1R | 1619 su 1619 | 0,077 R | 0,284 ATR | 27,3% |
| 2 × 2x, la 2ª chiude a +1 ATR / +2R | 1619 su 1619 | 0,077 R | 0,377 ATR | 23,6% |
| 2 × 4x, la 2ª chiude a +0,5 ATR / +1R | 1619 su 1619 | 0,154 R | 0,568 ATR | 15,3% |
| 2 × 4x, la 2ª chiude a +0,5 ATR / +1R, poi stop a pareggio (ORB) | 1619 su 1619 | 0,155 R | 0,568 ATR | 26,3% |
| 4x + 2ª da 4x se in guadagno (ORB a +0,5R) | 1033 su 1619 | 0,121 R | 0,533 ATR | 11,6% |
| 4x + 2ª da 4x se in guadagno (ORB a +1R, stop a pareggio) | 675 su 1619 | 0,091 R | 0,533 ATR | 21,8% |
| 2x + 2ª da 2x se in guadagno (ORB a +0,5R) | 1033 su 1619 | 0,060 R | 0,267 ATR | 28,9% |
| 4x + 2ª da 4x se in perdita (ORB a −0,5R) | 1044 su 1619 | 0,115 R | 0,660 ATR | 11,6% |
| 2x + 2ª da 2x se in perdita (ORB a −0,5R) | 1044 su 1619 | 0,058 R | 0,330 ATR | 27,0% |

Come leggerla:

- **Due posizioni uguali** raddoppiano esattamente guadagno e rischio: il vantaggio per unità di rischio non cambia.
- **Uscita divisa:** a parità di rischio (2 × 2x) il guadagno medio scende sotto quello della posizione singola, per entrambe le strategie.
- **Piramide e media:** la seconda posizione si apre solo in circa 64% e 64% dei segnali, quindi in media si rischia meno di 4x. Con 2x + 2x il guadagno per segnale resta sotto quello della posizione singola da 4x (ORB 0,060 e 0,058 R contro 0,090 R).

## 3. Cosa usare

| Obiettivo | Regola | Perché |
|---|---|---|
| CAGR massimo con rischio controllato | **Una posizione da 4x** | CAGR mediano +92,9%, nessuna partenza in perdita né chiusura forzata. |
| Se si vogliono comunque due posizioni | 2 × 2x (stesso rischio previsto) | Stesso segnale e stessa uscita; rende di più solo perché il lotto minimo alza il rischio a 3,90x, con partenza peggiore −17,0%. |
| Meno cali | Piramide 2x + 2x | Calo peggiore −64,9% e nessuna chiusura forzata, ma CAGR mediano solo +33,9%. |
| Da evitare | 2 × 4x, raddoppio di RSI(2), media al ribasso, stop a pareggio | Più rischio senza più crescita, e chiusure forzate frequenti. |

**Ipotesi del test.** Le barre a 5 minuti dell'ORB non dicono l'ordine dei prezzi dentro la barra. Se nella stessa barra sono toccati sia lo stop sia un altro livello, il test assume il caso peggiore: la seconda posizione si apre e poi lo stop scatta. Il take profit di RSI(2) usa il massimo del giorno, con chiusura al livello o all'apertura se c'è un gap oltre il livello. Le varianti sono state scelte guardando questi stessi dati: nel futuro conviene aspettarsi risultati più bassi.

## Come riprodurre

```
python scripts/doppia_posizione.py dati/ .        # 15 varianti x 15 percorsi
python scripts/report_doppia_posizione.py .       # questo report
```

File: `risultati/doppia_posizione.csv`.
