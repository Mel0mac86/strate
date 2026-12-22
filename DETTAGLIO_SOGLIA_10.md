# Conto da 50 €: dai 100 € in poi capitale di rischio del 10%

<!-- avviso-revisione -->
> **Avviso (dicembre 2026):** questo report è superato da [REVISIONE.md](REVISIONE.md). I risultati valgono solo per il 2023–2026, il periodo su cui le strategie sono state scelte: sul 2004–2023 non reggono. I numeri che includono l'ORB sono inoltre troppo ottimisti (quelli corretti sono in `risultati/corretti/`). **Da non usare per operare con soldi veri.**
<!-- /avviso-revisione -->

**Configurazione:** RSI(2) + ORB con walk-forward e parametri fissi, regola normale a 4x il livello prudente ([MASSIMIZZA_CAGR.md](MASSIMIZZA_CAGR.md)). **Conto:** 50 € iniziali, micro-lotti, costi, swap, lotti minimi, margine ESMA e chiusura forzata reali. **Periodo:** dall'11/12/2023 al 10/12/2026, più 13 date di partenza (ognuna da 50 €) e l'ultimo anno.

> Non è una consulenza finanziaria: sono risultati passati di un backtest.

**La regola:** si parte da 50 € con la regola normale. Quando il conto arriva a 100 € si passa a un capitale di rischio del 10% e non si torna più indietro. "Capitale di rischio del 10%" si può intendere in tre modi, e li ho provati tutti:

1. **10% del conto a trade:** ogni trade rischia il 10% del conto del momento, cioè la perdita se il prezzo arriva allo stop (ORB) o si muove contro di 1 ATR, l'escursione media giornaliera (RSI(2)).
2. **10 € fissi a trade:** ogni trade rischia il 10% dei 100 € della soglia, cioè sempre 10 €.
3. **10% del conto come margine:** ogni posizione impegna come margine il 10% del conto del momento. Con il margine ESMA del 5% sugli indici vuol dire una posizione grande 2 volte il conto.

Per confronto: con la regola normale a 4x un trade RSI(2) rischia circa il 3,8% del conto e un trade ORB l'1,3% ([SOGLIA_RISCHIO_FISSO.md](SOGLIA_RISCHIO_FISSO.md)).

## In breve

| | Normale 4x | 1. 10% del conto a trade | 2. 10 € fissi a trade | 3. 10% del conto come margine |
|---|---|---|---|---|
| **Dall'11/12/2023:** 100 € raggiunti il | regola invariata | 09/08/2024 | 09/08/2024 | 09/08/2024 |
| Massimo raggiunto | 380,08 € (17/11/2026) | 165,51 € (07/11/2024) | 567,63 € (16/06/2026) | 300,00 € (09/11/2026) |
| Capitale finale (10/12/2026) | **372,13 €** | **11,06 €** | **435,31 €** | **297,20 €** |
| CAGR | +95,3% | −39,6% | +105,8% | +81,2% |
| Calo massimo | −48,7% | −96,1% | −70,6% | −27,2% |
| Chiusure forzate ESMA | 0 | 3 | 0 | 0 |
| Rischio medio a trade dopo i 100 € (RSI(2) / ORB) | — | 9,8% / 5,1% | 4,0% / 3,2% | 2,7% / 0,8% |
| **13 date di partenza:** CAGR mediano | +92,9% | −51,2% | +87,3% | +99,8% |
| Partenza peggiore (CAGR) | +25,3% | −75,7% | −75,5% | +29,5% |
| Partenze che finiscono sotto i 50 € | 0/13 | 13/13 | 6/13 | 0/13 |
| Partenze con chiusura forzata | 0/13 | 13/13 | 7/13 | 0/13 |
| Calo massimo peggiore | −70,9% | −98,1% | −95,4% | −70,9% |
| **Ultimo anno** (dall'11/12/2025) | +65,9% | −77,4% | −85,4% | +73,5% |

1. **Rischiare il 10% del conto a trade distrugge il conto, sempre.** Tutte le 13 partenze arrivano a 100 €, e in tutte poi scatta la chiusura forzata. Tutte finiscono intorno a 11 €.
2. **10 € fissi a trade è una lotteria.** Sul percorso dal 2023 arriva a 435,31 €, più della regola normale. Ma 6 partenze su 13 finiscono sotto i 50 € e l'ultimo anno fa −85,4%. Quando il conto scende, 10 € diventano una percentuale sempre più grande del conto: nelle partenze andate male un trade RSI(2) arrivava a rischiare il 14–16% del conto.
3. **Il 10% del conto come margine non fa mai saltare il conto e sui numeri va meglio della regola normale.** Nessuna chiusura forzata e nessuna partenza sotto i 50 €. CAGR mediano +99,8% contro +92,9%, partenza peggiore +29,5% contro +25,3%. Sul percorso dal 2023 finisce più in basso (297,20 € contro 372,13 €), ma con un calo massimo di −27,2% invece di −48,7%.
4. **Attenzione: il vantaggio del margine al 10% è in gran parte fortuna.** Viene quasi tutto dalle 4 partenze del 2025 che arrivano a 100 € fra ottobre 2025 e febbraio 2026: finiscono fra 194,72 € e 221,55 €, contro 117,26 €–135,83 € della regola normale. In quelle partenze la regola normale salta quasi tutti i 7 trade RSI(2) sul Nikkei (JP225): con un conto così piccolo anche il lotto minimo rischierebbe troppo. Con il margine al 10% le posizioni sono più grandi e quei trade si aprono. Hanno reso circa 61 €, che spiegano da soli circa tre quarti della differenza. Nelle 4 partenze più vecchie, dove anche la regola normale apre quei trade, il margine al 10% finisce sotto la regola normale.
5. **Il margine fissa la grandezza della posizione, non il rischio.** Una posizione vale 2 volte il conto. Quando i mercati sono agitati il rischio sale: sul percorso dal 2023 un trade RSI(2) rischiava in media il 2,7%, ma in qualche partenza un singolo trade è arrivato al 18,1% del conto.

## 1. Cosa succede con il 10% del conto a trade (dall'11/12/2023)

- **09/08/2024:** il conto arriva a 100 € dopo 242 giorni con la regola normale. Da qui ogni trade rischia il 10%.
- **07/11/2024:** massimo a 165,51 €. Con il 10% a trade il conto sale in fretta.
- **20/12/2024:** chiusura forzata ESMA. Il conto passa da 74,77 € a 55,40 € (−25,9% in un giorno).
- **10/03/2025:** chiusura forzata ESMA. Il conto passa da 44,34 € a 21,80 € (−50,8% in un giorno).
- **09/03/2026:** chiusura forzata ESMA. Il conto passa da 52,51 € a 27,87 € (−46,9% in un giorno).
- **10/12/2026:** il conto finisce a 11,06 €, con un minimo di 6,42 €.

Dopo i 100 € la percentuale di trade vincenti resta la stessa (47,7%): le strategie non sono peggiorate. Il conto salta solo perché ogni trade rischia troppo. Con il 10% a trade bastano pochi trade perdenti di fila, o una giornata storta su più indici insieme, per consumare il margine.

## 2. Il conto, trimestre per trimestre (dall'11/12/2023)

| Fine trimestre | Normale 4x | 10% del conto a trade | 10 € fissi a trade | 10% come margine |
|---|---|---|---|---|
| 12/2023 | 51,35 € | 51,35 € | 51,35 € | 51,35 € |
| 03/2024 | 46,81 € | 46,81 € | 46,81 € | 46,81 € |
| 06/2024 | 71,02 € | 71,02 € | 71,02 € | 71,02 € |
| 09/2024 | 88,84 € | 65,65 € | 70,96 € | 99,69 € |
| 12/2024 | 136,30 € | 47,65 € | 130,66 € | 109,04 € |
| 03/2025 | 133,84 € | 46,13 € | 296,87 € | 120,18 € |
| 06/2025 | 117,84 € | 16,46 € | 158,39 € | 115,13 € |
| 09/2025 | 150,18 € | 23,27 € | 194,80 € | 135,42 € |
| 12/2025 | 235,32 € | 35,13 € | 292,71 € | 158,90 € |
| 03/2026 | 287,09 € | 26,53 € | 423,34 € | 183,70 € |
| 06/2026 | 330,54 € | 22,79 € | 473,26 € | 223,39 € |
| 09/2026 | 304,22 € | 8,15 € | 314,74 € | 241,36 € |
| 12/2026 | 372,13 € | 11,06 € | 435,31 € | 297,20 € |

## 3. Ogni data di partenza (sempre da 50 €)

Capitale al 10/12/2026 e, fra parentesi, il numero di chiusure forzate.

| Partenza | 100 € raggiunti il | Normale 4x | 10% del conto a trade | 10 € fissi a trade | 10% come margine |
|---|---|---|---|---|---|
| 11/12/2023 | 09/08/2024 | 372,13 € (0) | 11,06 € (3) | 435,31 € (0) | 297,20 € (0) |
| 01/02/2024 | 29/08/2024 | 372,14 € (0) | 11,06 € (2) | 300,08 € (1) | 285,43 € (0) |
| 01/04/2024 | 09/08/2024 | 374,86 € (0) | 11,06 € (3) | 467,60 € (0) | 305,89 € (0) |
| 01/06/2024 | 30/10/2024 | 374,84 € (0) | 11,75 € (3) | 359,27 € (0) | 285,69 € (0) |
| 01/08/2024 | 16/01/2025 | 235,40 € (0) | 10,66 € (3) | 331,19 € (0) | 272,29 € (0) |
| 01/10/2024 | 14/02/2025 | 136,06 € (0) | 11,06 € (2) | 337,48 € (0) | 244,53 € (0) |
| 01/12/2024 | 17/06/2026 | 78,87 € (0) | 11,75 € (1) | 7,28 € (2) | 84,25 € (0) |
| 01/02/2025 | 17/06/2026 | 79,78 € (0) | 11,75 € (1) | 11,85 € (1) | 86,15 € (0) |
| 01/04/2025 | 09/02/2026 | 117,32 € (0) | 11,64 € (2) | 14,53 € (3) | 194,78 € (0) |
| 01/06/2025 | 09/02/2026 | 117,26 € (0) | 11,64 € (2) | 14,53 € (3) | 194,72 € (0) |
| 01/08/2025 | 21/10/2025 | 135,83 € (0) | 11,32 € (2) | 268,09 € (0) | 221,55 € (0) |
| 01/10/2025 | 09/02/2026 | 118,42 € (0) | 11,36 € (2) | 14,19 € (3) | 199,49 € (0) |
| 01/12/2025 | 17/06/2026 | 79,72 € (0) | 11,75 € (1) | 11,85 € (1) | 85,93 € (0) |
| 11/12/2025 (ultimo anno) | 16/06/2026 | 82,95 € (0) | 11,32 € (1) | 7,28 € (3) | 86,75 € (0) |

## 4. Altre percentuali di margine

Per capire se il 10% di margine è un buon punto o solo un caso fortunato, ho provato anche 5%, 15% e 20%, e il 10% fin dall'inizio invece che dai 100 €.

| Regola | CAGR mediano (13 partenze) | Partenza peggiore | Partenze sotto i 50 € | Partenze con chiusura forzata | Calo max peggiore | Dall'11/12/2023 | Ultimo anno | Rischio massimo di un trade dopo i 100 € | Trade sul Nikkei (JP225) |
|---|---|---|---|---|---|---|---|---|---|
| Normale 4x (nessun cambio) | +92,9% | +25,3% | 0/13 | 0/13 | −70,9% | 372,13 € | +65,9% | — | 36 |
| 5% del conto come margine da 100 € | +54,3% | +27,8% | 0/13 | 0/13 | −70,9% | 184,94 € | +65,9% | 8,2% | 1 |
| **10% del conto come margine da 100 €** | +99,8% | +29,5% | 0/13 | 0/13 | −70,9% | 297,20 € | +73,5% | 18,1% | 70 |
| 15% del conto come margine da 100 € | +108,3% | +69,3% | 0/13 | 0/13 | −70,9% | 303,36 € | +204,1% | 30,6% | 88 |
| 20% del conto come margine da 100 € | +100,8% | +77,5% | 0/13 | 0/13 | −70,9% | 313,90 € | +231,0% | 31,8% | 88 |
| 10% del conto come margine fin dall'inizio | +93,9% | −16,6% | 1/13 | 0/13 | −54,5% | 296,60 € | −16,8% | 17,4% | 71 |

Il rischio massimo e i trade sul Nikkei sono contati su tutte le 13 partenze.

- **5% di margine:** il conto è al sicuro, ma il CAGR mediano scende a +54,3%.
- **15% e 20% di margine:** sembrano ancora meglio (CAGR mediano +108,3% e +100,8%), ma è lo stesso effetto del Nikkei, ancora più forte: con posizioni più grandi si aprono i trade sul Nikkei anche nelle partenze più recenti. In cambio un singolo trade è arrivato a rischiare il 30,6% del conto con il 15% e il 31,8% con il 20%. Non è un vantaggio su cui contare.
- **10% di margine fin dall'inizio:** con il conto piccolo va peggio, perché 1 partenza su 13 finisce sotto i 50 €. Il cambio a 100 € serve.

## Conclusione

Se "capitale di rischio del 10%" vuol dire rischiare il 10% del conto a ogni trade, il test è chiaro: il conto salta in tutte le 13 partenze. Anche 10 € fissi a trade sono troppi appena il conto scende sotto i 100 €.

Se invece vuol dire impegnare il 10% del conto come margine per ogni posizione, dai 100 € in poi, il conto non salta mai: nessuna partenza sotto i 50 € e un calo massimo più piccolo sul percorso dal 2023. Il CAGR mediano più alto (+99,8% contro +92,9%) però viene quasi tutto da 7 trade sul Nikkei aperti grazie al lotto minimo, non da un vantaggio della regola. Non è una ragione sufficiente per preferirla alla regola normale a 4x.

Questi test usano gli stessi dati su cui sono stati misurati: nel futuro conviene aspettarsi risultati più bassi.

## Come riprodurre

```
python scripts/dettaglio_soglia_10.py dati/ .        # 4 regole x 14 partenze
python scripts/report_dettaglio_soglia_10.py .       # questo report
```

File: `risultati/dettaglio_soglia_10_partenze.csv`, `risultati/dettaglio_soglia_10_chiusure_forzate.csv`, `risultati/dettaglio_soglia_10_curve.csv`.
