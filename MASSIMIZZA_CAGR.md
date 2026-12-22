# Massimizzare il CAGR del conto da 50 €

<!-- avviso-revisione -->
> **Avviso (dicembre 2026):** questo report è superato da [REVISIONE.md](REVISIONE.md). I risultati valgono solo per il 2023–2026, il periodo su cui le strategie sono state scelte: sul 2004–2023 non reggono. I numeri che includono l'ORB sono inoltre troppo ottimisti (quelli corretti sono in `risultati/corretti/`). **Da non usare per operare con soldi veri.**
<!-- /avviso-revisione -->

**Configurazione:** quella consigliata, cioè RSI(2) + ORB con walk-forward e parametri fissi ([OTTIMIZZAZIONE.md](OTTIMIZZAZIONE.md)). **Conto:** 50 € iniziali, broker con micro-lotti, costi, swap, lotti minimi, margine ESMA e chiusura forzata reali. **Periodo:** dall'11/12/2023 al 10/12/2026.

> Non è una consulenza finanziaria: sono risultati passati di un backtest. Massimizzare il CAGR vuol dire accettare cali molto profondi: leggi la sezione 2 prima di scegliere un livello.

Ogni variante è provata partendo l'11/12/2023, poi da 13 date di partenza (ogni 2 mesi da dicembre 2023 a dicembre 2025) e infine sull'ultimo anno. Il **rischio effettivo** è il rischio davvero preso in media, in multipli del livello prudente. Tiene conto del lotto minimo e del margine.

## In breve

1. **Il CAGR non cresce all'infinito con il rischio.** Sul conto da 50 € il massimo robusto è a **4x** il rischio prudente, cioè il livello aggressivo: CAGR mediano +92,9%, nessuna partenza in perdita, nessuna chiusura forzata. Oltre 4x il CAGR smette di crescere in modo affidabile. Partendo dal 2023 scende: +87,9% a 5x e +79,0% a 6x, contro +95,3% a 4x. Il CAGR mediano sale di poco (+101,8% a 6x). Intanto la chiusura forzata ESMA scatta in 2 partenze su 13 a 5x, in 3 a 6x e in tutte a 10x.
2. **Il bootstrap conferma il limite.** Su 5.000 scenari il CAGR mediano più alto è a 6x (+104,1%). Il valore teorico di Kelly, cioè il rischio che massimizza la crescita, è 5,7x. Ma già a 5x la probabilità di un calo oltre l'80% sale al 9,8%, a 6x al 26,2%. A 4x è il 2,0%. Inoltre il bootstrap non conta margine e chiusura forzata, che sul conto vero tolgono crescita prima.
3. **La variante migliore trovata: ridurre il peso dell'ORB.** Al livello aggressivo, RSI(2) a peso pieno e ORB a metà peso dà quasi lo stesso CAGR mediano dello standard (+84,7% contro +92,9%). Ma la partenza peggiore guadagna +42,2% l'anno invece di +25,3%, e il calo peggiore è −64,8% invece di −70,9%. Attenzione: il peso è stato scelto guardando questi stessi dati.
4. **Aumentare il peso di RSI(2) fa saltare il conto.** RSI(2) apre posizioni su più indici insieme, quindi raddoppiarne il rischio esaurisce il margine nei giorni di crollo. La chiusura forzata scatta in 7–13 partenze su 13.
5. **Rischio a gradini e volatilità obiettivo non battono lo standard al livello aggressivo.** Il rischio a gradini a 2x è invece una buona versione "tranquilla" (sezione 3).
6. **Martingala morbida e D'Alembert hanno i CAGR più alti** (sezione 5), ma solo grazie all'ordine fortunato dei trade di questi 3 anni (vedi [MARTINGALA.md](MARTINGALA.md)). Non sono una base affidabile per il futuro.

## 1. Scala del rischio standard: conto da 50 € e bootstrap

Rischio in % fissa del conto. 1x è il livello prudente, 2x il medio, 4x l'aggressivo.

| Variante | Capitale finale | CAGR | Calo max | Rischio effettivo | CAGR mediano (13 partenze) | Partenza peggiore | Partenze in perdita | Calo max peggiore | Partenze con chiusura forzata | Ultimo anno |
|---|---|---|---|---|---|---|---|---|---|---|
| Standard 1x | 105,16 € | +28,1% | −14,1% | 1,24x | +15,6% | +5,0% | 0/13 | −14,1% | 0/13 | +11,2% |
| Standard 2x | 182,13 € | +53,9% | −36,3% | 2,28x | +53,9% | −5,3% | 1/13 | −48,3% | 0/13 | +5,6% |
| Standard 3x | 322,30 € | +86,2% | −31,3% | 2,79x | +60,5% | −23,4% | 1/13 | −74,7% | 0/13 | +26,1% |
| **Standard 4x** | 372,13 € | +95,3% | −48,7% | 3,57x | +92,9% | +25,3% | 0/13 | −70,9% | 0/13 | +65,9% |
| Standard 5x | 331,30 € | +87,9% | −64,3% | 4,39x | +89,9% | −76,2% | 2/13 | −95,0% | 2/13 | +92,2% |
| Standard 6x | 286,44 € | +79,0% | −77,1% | 5,15x | +101,8% | −41,7% | 1/13 | −92,7% | 3/13 | +76,0% |
| Standard 8x | 317,67 € | +85,3% | −80,1% | 6,74x | +62,6% | −55,6% | 4/13 | −92,6% | 11/13 | +124,8% |
| Standard 10x | 370,06 € | +95,0% | −82,9% | 8,11x | −47,0% | −68,9% | 8/13 | −96,0% | 13/13 | −66,0% |

**Bootstrap a blocchi:** i rendimenti giornalieri del portafoglio (motore percentuale, stesse scelte walk-forward) sono rimescolati a blocchi di circa 20 giorni in 5.000 scenari di 3 anni. Il rischio è costante, senza i limiti di margine e di lotto del conto vero.

A 1x la volatilità annua è 20,6% e il rendimento medio 24,0%, quindi il rischio teorico di Kelly è 5,7x.

| Rischio | CAGR nel periodo reale | CAGR mediano | CAGR nel 5% peggiore | Prob. di chiudere in perdita | Prob. calo oltre 50% | Prob. calo oltre 80% |
|---|---|---|---|---|---|---|
| 1x | +24,5% | +24,6% | +7,6% | 0,6% | 0,0% | 0,0% |
| 2x | +48,6% | +49,0% | +11,2% | 1,1% | 2,3% | 0,0% |
| 3x | +70,4% | +71,3% | +10,6% | 2,1% | 24,4% | 0,2% |
| 4x | +87,7% | +89,2% | +5,4% | 3,6% | 63,5% | 2,0% |
| 5x | +98,8% | +100,5% | −3,6% | 6,1% | 90,5% | 9,8% |
| 6x | +102,3% | +104,1% | −14,8% | 9,4% | 98,7% | 26,2% |
| 8x | +85,4% | +88,6% | −41,7% | 19,0% | 100,0% | 68,8% |
| 10x | +43,4% | +45,9% | −66,5% | 33,9% | 100,0% | 93,8% |
| 12x | −8,6% | −7,0% | −84,5% | 52,2% | 100,0% | 99,5% |
| 15x | −72,0% | −70,5% | −97,5% | 81,6% | 100,0% | 100,0% |

Il CAGR mediano sale fino a circa 6x, poi crolla. Oltre quel punto ogni perdita pesa più di quanto le vincite recuperino. È il motivo per cui "rischiare il doppio" non vuol dire "guadagnare il doppio". Il CAGR medio resta alto più a lungo, ma solo perché pochi scenari fortunatissimi alzano la media.

Molti trader usano **metà del rischio di Kelly**: circa 3x, con CAGR mediano +71,3% e probabilità di un calo oltre il 50% del 24,4%. Si rinuncia a una parte della crescita per evitare quasi sempre i cali più profondi. Sul conto da 50 €, però, 3x è andato peggio di 4x: la partenza peggiore ha fatto −23,4% l'anno. Su un conto così piccolo i singoli percorsi sono irregolari, quindi la differenza fra 3x e 4x non va presa come una regola.

## 2. Pesi diversi fra RSI(2) e ORB (rischio di base 4x)

"RSI(2) 2x, ORB 1x" vuol dire RSI(2) a 8x il rischio prudente e ORB a 4x.

| Variante | Capitale finale | CAGR | Calo max | Rischio effettivo | CAGR mediano (13 partenze) | Partenza peggiore | Partenze in perdita | Calo max peggiore | Partenze con chiusura forzata | Ultimo anno |
|---|---|---|---|---|---|---|---|---|---|---|
| **Standard 4x** | 372,13 € | +95,3% | −48,7% | 3,57x | +92,9% | +25,3% | 0/13 | −70,9% | 0/13 | +65,9% |
| RSI(2) 2x, ORB 1x | 203,47 € | +59,7% | −78,5% | 3,54x | +63,5% | −52,0% | 5/13 | −97,2% | 8/13 | +113,9% |
| RSI(2) 3x, ORB 1x | 608,51 € | +130,2% | −72,1% | 3,53x | +87,8% | −78,0% | 1/13 | −91,6% | 13/13 | −78,3% |
| RSI(2) 2x, ORB 0.5x | 271,55 € | +75,8% | −83,7% | 4,32x | +86,9% | −37,6% | 4/13 | −95,4% | 7/13 | +226,8% |
| **RSI(2) 1x, ORB 0.5x** | 358,24 € | +92,9% | −40,1% | 4,17x | +84,7% | +42,2% | 0/13 | −64,8% | 0/13 | +103,2% |
| RSI(2) 1x, ORB 1.5x | 295,31 € | +80,8% | −48,3% | 3,51x | +80,8% | +27,8% | 0/13 | −72,6% | 0/13 | +77,5% |
| RSI(2) 2x, ORB 1.5x | 373,33 € | +95,5% | −76,4% | 3,45x | +81,3% | −39,6% | 3/13 | −87,9% | 10/13 | +129,6% |
| RSI(2) 3x, ORB 1.5x | 544,26 € | +121,7% | −76,9% | 3,49x | +90,2% | −72,1% | 1/13 | −92,7% | 13/13 | −62,2% |

Ogni combinazione con RSI(2) sopra il peso normale finisce in chiusure forzate. Ridurre l'ORB a metà, invece, toglie poco CAGR mediano e migliora la partenza peggiore e il calo peggiore.

## 3. Rischio fisso in € a gradini

Il rischio in € resta fisso e si ricalcola sul conto solo quando questo raddoppia o si dimezza rispetto all'ultimo ricalcolo. È una via di mezzo fra la regola standard e il rischio fisso in €, che in [ANTI_MARTINGALA.md](ANTI_MARTINGALA.md) era risultato il più stabile.

| Variante | Capitale finale | CAGR | Calo max | Rischio effettivo | CAGR mediano (13 partenze) | Partenza peggiore | Partenze in perdita | Calo max peggiore | Partenze con chiusura forzata | Ultimo anno |
|---|---|---|---|---|---|---|---|---|---|---|
| Gradini 2x (ricalcolo a ×2 / ×0,5) | 168,15 € | +49,9% | −49,0% | 2,28x | +56,7% | +32,9% | 0/13 | −53,3% | 0/13 | +35,4% |
| Gradini 4x (ricalcolo a ×2 / ×0,5) | 388,23 € | +98,1% | −27,6% | 2,79x | +76,4% | −35,8% | 2/13 | −79,4% | 2/13 | +78,7% |
| Gradini 6x (ricalcolo a ×2 / ×0,5) | 173,90 € | +51,6% | −78,3% | 4,32x | +112,7% | −18,2% | 2/13 | −78,8% | 4/13 | +187,1% |
| Standard 2x | 182,13 € | +53,9% | −36,3% | 2,28x | +53,9% | −5,3% | 1/13 | −48,3% | 0/13 | +5,6% |

A 2x i gradini funzionano: CAGR mediano simile allo standard 2x, e nessuna partenza in perdita invece di una. A 4x e 6x no: dopo un raddoppio il rischio in € sale di colpo, e un calo subito dopo colpisce con la posizione più grande.

## 4. Volatilità obiettivo

Il rischio di ogni trade è moltiplicato per il rapporto fra la volatilità voluta e la volatilità del conto negli ultimi 60 giorni, con un moltiplicatore fra 0,25x e 4x. Così si rischia di più quando il conto oscilla poco e meno quando oscilla tanto.

| Variante | Capitale finale | CAGR | Calo max | Rischio effettivo | CAGR mediano (13 partenze) | Partenza peggiore | Partenze in perdita | Calo max peggiore | Partenze con chiusura forzata | Ultimo anno |
|---|---|---|---|---|---|---|---|---|---|---|
| Vol. obiettivo 40% (base 2x, molt. 0,25–4) | 159,40 € | +47,2% | −39,9% | 2,17x | +50,5% | −7,8% | 3/13 | −60,8% | 0/13 | −16,2% |
| Vol. obiettivo 60% (base 4x, molt. 0,25–4) | 289,97 € | +79,7% | −36,9% | 3,25x | +76,6% | −16,0% | 2/13 | −78,4% | 0/13 | +85,2% |
| Vol. obiettivo 80% (base 4x, molt. 0,25–4) | 252,95 € | +71,7% | −40,4% | 3,67x | +63,3% | −41,3% | 2/13 | −79,6% | 0/13 | +71,3% |
| Vol. obiettivo 100% (base 4x, molt. 0,25–4) | 313,93 € | +84,6% | −64,0% | 3,99x | +59,6% | +22,3% | 0/13 | −79,3% | 0/13 | +59,2% |

Nessuna versione batte lo standard 4x. Queste strategie fanno pochi trade al giorno, quindi la volatilità del conto cambia di colpo e il moltiplicatore insegue il passato.

## 5. Martingale a 4x (solo per confronto)

| Variante | Capitale finale | CAGR | Calo max | Rischio effettivo | CAGR mediano (13 partenze) | Partenza peggiore | Partenze in perdita | Calo max peggiore | Partenze con chiusura forzata | Ultimo anno |
|---|---|---|---|---|---|---|---|---|---|---|
| Martingala morbida 4x | 679,51 € | +138,8% | −60,9% | 5,94x | +130,4% | +47,5% | 0/13 | −76,7% | 0/13 | +131,5% |
| D'Alembert 4x | 575,12 € | +125,9% | −65,8% | 6,95x | +115,3% | +42,2% | 0/13 | −73,5% | 0/13 | +105,6% |
| Martingala sul conto 4x | 579,72 € | +126,5% | −49,6% | 4,12x | +124,7% | −46,2% | 2/13 | −86,3% | 2/13 | +155,1% |

Sul percorso reale hanno i CAGR più alti di tutto il test. Ma rischiano in media 4–7 volte il livello prudente, e la sequenza dei trade di questi 3 anni è stata eccezionalmente favorevole. Il Monte Carlo di [MARTINGALA.md](MARTINGALA.md) rimescola gli stessi trade dell'ORB in ordine casuale. Al livello aggressivo la martingala morbida ha il 37,5% di probabilità di un calo oltre l'80%, la D'Alembert il 76,1%, la regola standard lo 0,3%.

## 6. Cosa usare per il CAGR massimo

| Obiettivo | Regola | Perché |
|---|---|---|
| CAGR massimo con rischio ancora controllato | **Standard 4x** (livello aggressivo) | CAGR mediano +92,9%, nessuna partenza in perdita né chiusura forzata. È il punto oltre cui rischiare di più non fa più crescere il conto. |
| Stesso CAGR, caso peggiore migliore | RSI(2) a 4x, ORB a 2x | CAGR mediano +84,7%, partenza peggiore +42,2%. Il peso è scelto sugli stessi dati: è un'indicazione, non una certezza. |
| Crescita forte con meno rischio | Standard 3x (metà Kelly) | Nel bootstrap il CAGR mediano è +71,3% e la probabilità di un calo oltre l'80% lo 0,2%. Sul conto da 50 € però la partenza peggiore ha fatto −23,4% l'anno. |
| Da evitare | Oltre 4x, RSI(2) sopra il peso normale, martingale | Il CAGR non sale, oppure sale solo grazie alla fortuna, e le chiusure forzate diventano frequenti. |

Anche il livello 4x ha avuto cali fino al 70,9% in qualche partenza, e nel bootstrap ha il 63,5% di probabilità di un calo oltre il 50%. Va usato solo con soldi che si è pronti a perdere. Inoltre le 4 strategie sono state scelte guardando questi stessi 3 anni ([STRATEGIE.md](STRATEGIE.md)): nel futuro conviene aspettarsi un CAGR più basso.

## Come riprodurre

```
python scripts/massimizza_cagr.py dati/ .        # 25 varianti x 15 percorsi + bootstrap
python scripts/report_massimizza_cagr.py .       # questo report
```

File: `risultati/massimizza_cagr.csv`, `risultati/massimizza_cagr_bootstrap.json`.
