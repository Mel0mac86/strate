# Rischio che cambia con la crescita del conto

<!-- avviso-revisione -->
> **Avviso (dicembre 2026):** questo report è superato da [REVISIONE.md](REVISIONE.md). I risultati valgono solo per il 2023–2026, il periodo su cui le strategie sono state scelte: sul 2004–2023 non reggono. I numeri che includono l'ORB sono inoltre troppo ottimisti (quelli corretti sono in `risultati/corretti/`). **Da non usare per operare con soldi veri.**
<!-- /avviso-revisione -->

**Configurazione:** quella del CAGR massimo, cioè RSI(2) + ORB con walk-forward e parametri fissi ([MASSIMIZZA_CAGR.md](MASSIMIZZA_CAGR.md)). **Conto:** 50 € iniziali, micro-lotti, costi, swap, lotti minimi, margine ESMA e chiusura forzata reali. **Periodo:** dall'11/12/2023 al 10/12/2026, più 13 date di partenza (ognuna da 50 €) e l'ultimo anno. In più, 5.000 scenari casuali costruiti rimescolando a blocchi i rendimenti giornalieri (bootstrap).

> Non è una consulenza finanziaria: sono risultati passati di un backtest.

Nelle regole normali la **percentuale** di rischio per trade resta fissa: quando il conto cresce aumentano gli euro rischiati, non la percentuale. Qui invece la percentuale cambia a scalini quando il conto supera 100 €, 200 € o 400 € (2, 4 o 8 volte il capitale iniziale), e torna indietro se il conto scende sotto la soglia.

- **Rischio crescente:** si parte da un livello e si sale quando il conto cresce.
- **Rischio decrescente:** il contrario. Si rischia di più quando il conto è piccolo e meno quando è cresciuto.

I livelli sono in multipli del livello prudente: 4x è il livello aggressivo, quello del CAGR massimo.

## In breve

1. **Alzare la percentuale quando il conto cresce abbassa il CAGR.** Tutte e 4 le regole crescenti hanno un CAGR mediano più basso del 4x costante, sia sulle 13 partenze sia nei 5.000 scenari. Per esempio 4x → 5x → 6x: CAGR mediano +82,3% contro +92,9%. Negli scenari casuali la probabilità di un calo oltre l'80% sale da 2,0% a 6,6%.
2. **Il motivo: si compra in alto e si vende in basso.** La regola aumenta l'esposizione dopo i guadagni e la riduce dopo le perdite. Ma un buon periodo non annuncia un altro buon periodo: lo si era già visto con l'anti-martingala ([ANTI_MARTINGALA.md](ANTI_MARTINGALA.md)). Così spesso il rischio sale poco prima di un calo, che colpisce posizioni più grandi.
3. **La regola opposta (rischio decrescente) alza il CAGR, ma con il conto piccolo rischia di farlo saltare.** 6x → 5x → 4x ha CAGR mediano +117,3% e arriva a 456,77 €. In cambio la chiusura forzata scatta in 2 partenze su 13, la partenza peggiore fa −41,7% l'anno e negli scenari casuali la probabilità di un calo oltre l'80% è del 15,4%. Tutte le regole decrescenti hanno almeno una partenza con chiusura forzata.
4. **A parità di rischio medio, scendere è meglio che salire.** 6x → 4x → 3x e 3x → 4x → 5x → 6x usano in media circa 4x, come il costante. Ma la prima ha CAGR mediano +99,5% negli scenari casuali, la seconda +66,6%. Il rischio alto pesa di più quando il conto è piccolo e una perdita costa pochi euro.
5. **Il 4x costante resta la scelta migliore se non si vuole far saltare il conto.** Solo due regole non hanno né partenze in perdita né chiusure forzate: il 4x costante e 4x → 5x → 6x, e il 4x costante ha il CAGR mediano più alto. Per chi accetta più rischio, 5x → 4x → 3x → 2x ha negli scenari casuali lo stesso CAGR mediano del 5x costante (+100,2% contro +100,5%), con una probabilità più bassa di un calo oltre l'80% (5,9% contro 9,8%). Però ha 2 partenze su 13 con chiusura forzata.

## 1. Risultati

Il **livello medio** è il livello richiesto in media per trade sul percorso dall'11/12/2023. Il **rischio effettivo** tiene conto anche di lotto minimo e margine.

| Regola | Livello medio | Rischio effettivo | Capitale finale | CAGR | CAGR mediano (13 partenze) | Partenza peggiore | Calo max peggiore | Partenze con chiusura forzata | Scenari: CAGR mediano | Scenari: 5% peggiore | Scenari: calo oltre 80% | Ultimo anno |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| *Riferimento: livello costante* | | | | | | | | | | | | |
| Costante 3x | 3,00x | 2,79x | 322,30 € | +86,2% | +60,5% | −23,4% | −74,7% | 0/13 | +71,3% | +10,6% | 0,2% | +26,1% |
| **Costante 4x** | 4,00x | 3,57x | 372,13 € | +95,3% | +92,9% | +25,3% | −70,9% | 0/13 | +89,2% | +5,4% | 2,0% | +65,9% |
| Costante 5x | 5,00x | 4,39x | 331,30 € | +87,9% | +89,9% | −76,2% | −95,0% | 2/13 | +100,5% | −3,6% | 9,8% | +92,2% |
| Costante 6x | 6,00x | 5,15x | 286,44 € | +79,0% | +101,8% | −41,7% | −92,7% | 3/13 | +104,1% | −14,8% | 26,3% | +76,0% |
| *Rischio crescente* | | | | | | | | | | | | |
| 4x → 5x da 100 € → 6x da 200 € | 5,01x | 4,45x | 320,57 € | +85,9% | +82,3% | +25,6% | −70,9% | 0/13 | +81,5% | +2,7% | 6,6% | +66,6% |
| 4x → 6x da 100 € → 8x da 200 € | 5,01x | 4,47x | 146,25 € | +43,0% | +61,4% | +25,0% | −77,8% | 2/13 | +59,6% | −0,3% | 20,5% | +99,6% |
| 3x → 4x da 100 € → 5x da 200 € → 6x da 400 € | 4,07x | 3,72x | 313,22 € | +84,4% | +68,2% | −23,4% | −74,7% | 0/13 | +66,6% | +8,6% | 1,4% | +26,1% |
| 2x → 4x da 100 € → 6x da 200 € | 3,78x | 3,51x | 228,22 € | +65,9% | +40,7% | −5,3% | −53,6% | 0/13 | +43,1% | +9,9% | 0,7% | +5,6% |
| *Rischio decrescente* | | | | | | | | | | | | |
| 6x → 5x da 100 € → 4x da 200 € | 4,76x | 4,15x | 456,77 € | +109,2% | +117,3% | −41,7% | −92,7% | 2/13 | +108,6% | −11,5% | 15,4% | +83,8% |
| 6x → 4x da 100 € → 3x da 200 € | 4,00x | 3,43x | 393,42 € | +99,0% | +105,2% | −41,7% | −92,7% | 2/13 | +99,5% | −9,6% | 12,4% | +126,4% |
| 8x → 6x da 100 € → 4x da 200 € | 5,01x | 4,37x | 665,49 € | +137,1% | +137,1% | −73,3% | −92,6% | 3/13 | +117,1% | −37,4% | 32,8% | +207,7% |
| 5x → 4x da 100 € → 3x da 200 € → 2x da 400 € | 3,83x | 3,33x | 393,24 € | +99,0% | +99,0% | −76,2% | −95,0% | 2/13 | +100,2% | −0,1% | 5,9% | +95,2% |

"Scenari" sono i 5.000 scenari casuali del bootstrap. Usano il motore percentuale, che non conta lotti minimi, margine e chiusura forzata: sul conto vero i livelli alti vanno un po' peggio. "5% peggiore" è il CAGR sotto cui finisce il 5% degli scenari.

## 2. Cosa usare

| Obiettivo | Regola | Perché |
|---|---|---|
| CAGR alto senza far saltare il conto | **4x costante** | CAGR mediano +92,9%, nessuna partenza in perdita né chiusura forzata, 2,0% di probabilità di un calo oltre l'80%. |
| Più CAGR, accettando di poter perdere quasi tutto | 5x → 4x → 3x → 2x | Scenari: CAGR mediano +100,2%, calo oltre l'80% nel 5,9% dei casi. Sul conto: partenza peggiore −76,2%. |
| Da evitare | Alzare la percentuale quando il conto cresce | CAGR più basso e cali più profondi. |

Le soglie (100, 200 e 400 €) e i livelli sono stati scelti a mano e confrontati sugli stessi dati: è un'indicazione, non una regola ottimizzata.

## Come riprodurre

```
python scripts/rischio_crescente.py dati/ .        # 12 regole x 15 percorsi + 5.000 scenari
python scripts/report_rischio_crescente.py .       # questo report
```

File: `risultati/rischio_crescente.csv`, `risultati/rischio_crescente_bootstrap.json`.
