# Unire più strategie: si ottimizza il CAGR?

<!-- avviso-revisione -->
> **Avviso (dicembre 2026):** questo report è superato da [REVISIONE.md](REVISIONE.md). I risultati valgono solo per il 2023–2026, il periodo su cui le strategie sono state scelte: sul 2004–2023 non reggono. I numeri che includono l'ORB sono inoltre troppo ottimisti (quelli corretti sono in `risultati/corretti/`). **Da non usare per operare con soldi veri.**
<!-- /avviso-revisione -->

**Strategie:** le 4 famiglie dei report precedenti, cioè RSI(2) sugli indici, ORB su Nasdaq e S&P 500, Trend Donchian su oro e argento e Momentum su 14 CFD. Sono scelte con il walk-forward a parametri fissi della configurazione consigliata ([OTTIMIZZAZIONE.md](OTTIMIZZAZIONE.md)). **Combinazioni:** tutte le 15 possibili, ognuna a 6 livelli di rischio, da 1x a 6x il livello prudente. **Conto:** 50 € iniziali, micro-lotti, costi, swap, lotti minimi, margine ESMA e chiusura forzata reali. **Periodo:** dall'11/12/2023 al 10/12/2026, più 13 date di partenza (ogni 2 mesi da dicembre 2023 a dicembre 2025) e l'ultimo anno.

> Non è una consulenza finanziaria: sono risultati passati di un backtest.

A livello 1x ogni famiglia ha il rischio che le dava una volatilità del 15% sui dati passati, e i rischi delle famiglie si sommano. Una combinazione con più famiglie quindi rischia di più allo stesso livello: per questo ogni combinazione è provata a tutti i livelli e confrontata al suo livello migliore.

## In breve

1. **Sì, unire le strategie giuste alza il CAGR.** RSI(2) da solo, al suo livello migliore (3x), ha un CAGR mediano di +50,0%. L'ORB da solo è in perdita in almeno 5 partenze su 13 a ogni livello. Insieme, a 4x, fanno +92,9% di CAGR mediano, senza partenze in perdita né chiusure forzate.
2. **Il motivo è la diversificazione.** RSI(2) e ORB guadagnano in momenti diversi, quindi insieme il conto oscilla meno rispetto a quanto guadagna. Lo Sharpe passa da 0,98 (RSI(2)) e 0,56 (ORB) a 1,16 insieme. Con uno Sharpe più alto si può rischiare di più a parità di cali: il CAGR teorico massimo sale da +61,6% a +96,9%.
3. **Aggiungere altre strategie non aiuta.** Con il Trend il CAGR mediano migliore scende a +72,9%. Il Trend guadagna poco in questi 3 anni e porta via rischio alle altre due.
4. **Il Momentum peggiora tutto.** È molto volatile e apre posizioni su molti CFD insieme, quindi consuma margine. Ogni combinazione con RSI(2) e Momentum ha almeno una chiusura forzata già a 3x. Tutte e 4 le famiglie insieme reggono solo a 1x (+16,9% di CAGR mediano).
5. **Senza RSI(2) nessuna combinazione regge.** Tutte quelle senza RSI(2) hanno partenze in perdita a ogni livello di rischio.
6. **RSI(2) + Trend è la combinazione più regolare.** Nessuna partenza in perdita né chiusura forzata a tutti i livelli da 1x a 4x, e a 4x la partenza peggiore fa +29,4% l'anno. Il CAGR mediano però è più basso: +61,3%. RSI(2) + ORB invece è senza partenze in perdita solo a 1x e 4x: a 2x e 3x una partenza su 13 perde. Sul conto da 50 € i singoli livelli sono irregolari, quindi il vantaggio di 4x su 3x non va preso come una regola.

## 1. Il miglior livello di ogni combinazione

Per ogni combinazione: il livello con il CAGR mediano più alto fra quelli **senza partenze in perdita e senza chiusure forzate**.

| Combinazione | Livello migliore | Rischio effettivo | Capitale finale | CAGR | CAGR mediano (13 partenze) | Partenza peggiore | Calo max peggiore | Ultimo anno |
|---|---|---|---|---|---|---|---|---|
| **RSI(2) + ORB** | 4x | 3,57x | 372,13 € | +95,3% | +92,9% | +25,3% | −70,9% | +65,9% |
| RSI(2) + ORB + Trend | 4x | 3,54x | 318,98 € | +85,5% | +72,9% | +8,0% | −70,9% | +31,5% |
| RSI(2) + Trend | 4x | 3,64x | 273,91 € | +76,4% | +61,3% | +29,4% | −76,3% | +75,7% |
| RSI(2) + ORB + Momentum | 2x | 2,22x | 205,25 € | +60,2% | +59,8% | +3,2% | −51,4% | +6,5% |
| RSI(2) + Momentum | 2x | 2,90x | 150,82 € | +44,5% | +51,1% | +16,1% | −64,2% | +36,9% |
| RSI(2) | 3x | 3,39x | 156,92 € | +46,4% | +50,0% | +1,4% | −61,4% | +57,3% |
| RSI(2) + Trend + Momentum | 2x | 2,62x | 160,21 € | +47,5% | +45,3% | +5,9% | −59,6% | +6,1% |
| RSI(2) + ORB + Trend + Momentum | 1x | 1,31x | 150,45 € | +44,4% | +16,9% | +8,1% | −34,2% | +8,5% |
| ORB | nessuno | | | | | | | |
| Trend | nessuno | | | | | | | |
| Momentum | nessuno | | | | | | | |
| ORB + Trend | nessuno | | | | | | | |
| ORB + Momentum | nessuno | | | | | | | |
| Trend + Momentum | nessuno | | | | | | | |
| ORB + Trend + Momentum | nessuno | | | | | | | |

"Nessuno" vuol dire che a ogni livello c'è almeno una partenza in perdita o una chiusura forzata.

## 2. CAGR mediano a ogni livello di rischio

CAGR mediano sulle 13 date di partenza. Fra parentesi: partenze in perdita / partenze con chiusura forzata. In grassetto i livelli senza nessuna delle due.

| Combinazione | 1x | 2x | 3x | 4x | 5x | 6x |
|---|---|---|---|---|---|---|
| RSI(2) | **+9,7% (0/0)** | **+44,5% (0/0)** | **+50,0% (0/0)** | +62,7% (2/2) | +70,2% (3/3) | +85,2% (3/3) |
| ORB | −1,1% (7/0) | −1,3% (7/0) | −6,3% (7/0) | +13,1% (6/0) | +2,5% (5/0) | +1,8% (6/0) |
| Trend | +2,8% (2/0) | +4,2% (4/0) | +4,0% (4/0) | +3,6% (4/0) | +1,9% (4/0) | +3,1% (4/0) |
| Momentum | −0,8% (9/0) | +6,5% (3/0) | +1,7% (3/0) | +3,1% (3/0) | +1,2% (6/3) | −1,7% (7/4) |
| RSI(2) + ORB | **+15,6% (0/0)** | +53,9% (1/0) | +60,5% (1/0) | **+92,9% (0/0)** | +89,9% (2/2) | +101,8% (1/3) |
| RSI(2) + Trend | **+11,8% (0/0)** | **+35,5% (0/0)** | **+48,1% (0/0)** | **+61,3% (0/0)** | +76,8% (1/1) | +92,4% (1/1) |
| RSI(2) + Momentum | **+8,8% (0/0)** | **+51,1% (0/0)** | +54,2% (1/1) | +43,1% (3/5) | +23,4% (6/8) | +17,5% (6/8) |
| ORB + Trend | +5,4% (4/0) | −6,1% (7/0) | −3,6% (7/0) | +9,0% (6/0) | −0,4% (7/0) | −4,8% (7/0) |
| ORB + Momentum | +1,1% (6/0) | +1,4% (5/0) | −1,2% (7/0) | −26,8% (9/2) | −26,3% (11/6) | −14,4% (11/6) |
| Trend + Momentum | +2,1% (2/0) | +6,6% (3/0) | +5,7% (4/0) | +5,0% (4/0) | −6,9% (9/4) | −33,1% (11/6) |
| RSI(2) + ORB + Trend | **+17,0% (0/0)** | +56,2% (2/0) | +58,8% (2/0) | **+72,9% (0/0)** | +56,4% (1/1) | +66,9% (1/1) |
| RSI(2) + ORB + Momentum | **+16,4% (0/0)** | **+59,8% (0/0)** | +67,9% (2/2) | +55,9% (3/4) | +36,2% (5/8) | +33,2% (2/7) |
| RSI(2) + Trend + Momentum | **+11,6% (0/0)** | **+45,3% (0/0)** | +49,0% (1/1) | +63,0% (4/5) | +22,0% (6/8) | −28,3% (9/9) |
| ORB + Trend + Momentum | +7,2% (5/0) | −6,8% (7/0) | −9,0% (7/0) | −23,5% (11/4) | −36,9% (10/6) | −25,8% (13/6) |
| RSI(2) + ORB + Trend + Momentum | **+16,9% (0/0)** | +56,4% (1/0) | +43,4% (4/3) | +22,6% (2/6) | −2,3% (8/8) | −26,1% (8/11) |

## 3. Perché: volatilità e Sharpe di ogni combinazione

Motore percentuale a livello 1x, cioè senza lotti minimi né margine, sugli stessi 3 anni. Lo **Sharpe** misura quanto si guadagna per ogni unità di oscillazione. Il **rischio di massima crescita** (Kelly) è il livello oltre il quale rischiare di più fa crescere il conto più lentamente. Il **CAGR teorico** è quello che si avrebbe a quel livello se il futuro fosse uguale al passato: è un limite superiore, non un obiettivo.

| Combinazione | Volatilità a 1x | Rendimento medio a 1x | Sharpe | Rischio di massima crescita | CAGR teorico a quel rischio |
|---|---|---|---|---|---|
| RSI(2) | 16,6% | +16,3% | 0,98 | 5,9x | +61,6% |
| ORB | 13,8% | +7,7% | 0,56 | 4,0x | +16,8% |
| Trend | 11,5% | +2,4% | 0,21 | 1,8x | +2,1% |
| Momentum | 23,6% | +6,9% | 0,29 | 1,2x | +4,4% |
| **RSI(2) + ORB** | 20,6% | +24,0% | 1,16 | 5,7x | +96,9% |
| RSI(2) + Trend | 20,6% | +18,6% | 0,90 | 4,4x | +50,2% |
| RSI(2) + Momentum | 34,8% | +23,2% | 0,67 | 1,9x | +24,9% |
| ORB + Trend | 17,4% | +10,0% | 0,57 | 3,3x | +18,0% |
| ORB + Momentum | 26,2% | +14,6% | 0,56 | 2,1x | +16,8% |
| Trend + Momentum | 29,8% | +9,2% | 0,31 | 1,0x | +4,9% |
| RSI(2) + ORB + Trend | 23,5% | +26,2% | 1,11 | 4,7x | +86,0% |
| RSI(2) + ORB + Momentum | 35,9% | +30,8% | 0,86 | 2,4x | +44,5% |
| RSI(2) + Trend + Momentum | 39,4% | +25,5% | 0,65 | 1,6x | +23,2% |
| ORB + Trend + Momentum | 31,6% | +16,9% | 0,54 | 1,7x | +15,4% |
| RSI(2) + ORB + Trend + Momentum | 40,2% | +33,1% | 0,82 | 2,0x | +40,3% |

Sul conto vero il livello migliore è più basso di quello teorico (4x invece di 5,7x per RSI(2) + ORB) perché margine, chiusura forzata e lotti minimi tolgono crescita quando si rischia molto ([MASSIMIZZA_CAGR.md](MASSIMIZZA_CAGR.md)).

## 4. Conclusione

La combinazione che massimizza il CAGR resta **RSI(2) + ORB a 4x**: 372,13 € da 50 € in 3 anni, +92,9% di CAGR mediano, partenza peggiore +25,3% l'anno. Unire due strategie che guadagnano in momenti diversi aiuta molto; aggiungerne altre più deboli o più volatili toglie spazio a quelle buone.

Le famiglie e i livelli sono stati confrontati sugli stessi dati: il vantaggio della combinazione migliore nel futuro sarà probabilmente più piccolo. Anche a 4x, in qualche partenza, il conto è sceso fino al 70,9% sotto il massimo.

La "configurazione precedente" di [OTTIMIZZAZIONE.md](OTTIMIZZAZIONE.md) (RSI(2) + ORB + Trend senza walk-forward) aveva fatto molto di più, ma le sue strategie erano state scelte guardando tutti e 3 gli anni: quel risultato non è realistico.

## Come riprodurre

```
python scripts/combinazioni.py dati/ .        # 15 combinazioni x 6 livelli x 15 percorsi
python scripts/report_combinazioni.py .       # questo report
```

File: `risultati/combinazioni.csv`, `risultati/combinazioni_percentuale.csv`.
