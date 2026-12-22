# Martingala sul conto da 50 €

<!-- avviso-revisione -->
> **Avviso (dicembre 2026):** questo report è superato da [REVISIONE.md](REVISIONE.md). I risultati valgono solo per il 2023–2026, il periodo su cui le strategie sono state scelte: sul 2004–2023 non reggono. I numeri che includono l'ORB sono inoltre troppo ottimisti (quelli corretti sono in `risultati/corretti/`). **Da non usare per operare con soldi veri.**
<!-- /avviso-revisione -->

**Conto:** 50 € iniziali, broker con micro-lotti. Valgono le stesse regole di [CONTO_50_EURO.md](CONTO_50_EURO.md): lotti minimi, margine ESMA, chiusura forzata, swap e cambio reali.
**Periodo:** dall'11/12/2023 al 10/12/2026. Ogni regola è provata anche da 13 date di partenza (ogni 2 mesi da dicembre 2023 a dicembre 2025) e sull'ultimo anno. Il banco di prova è lo stesso di [ANTI_MARTINGALA.md](ANTI_MARTINGALA.md).

> Non è una consulenza finanziaria: sono risultati passati di un backtest.

La **martingala** aumenta la posizione dopo ogni perdita, così la prima vincita recupera tutte le perdite precedenti. Il problema è la serie di perdite lunga: la posizione cresce in modo esponenziale (1, 2, 4, 8, 16…) e prima o poi supera ciò che il conto può sostenere.

## Regole provate

Il moltiplicatore si applica al rischio per trade del livello scelto (prudente, medio o aggressivo). Vincite e perdite si contano **separatamente per ogni strategia**. Tutte le operazioni intraday dello stesso giorno sono dimensionate con lo stato di inizio sessione, perché il risultato di una non è noto quando si apre l'altra. Se il margine libero non basta, la posizione viene ridotta a quella che il margine permette, come farebbe il broker.

| Regola | Come funziona |
|---|---|
| Standard (% fissa del conto) | rischio fisso in % del conto |
| Martingala classica (max 8x) | raddoppia dopo ogni perdita (max 8x), torna a 1x dopo una vincita |
| Martingala senza limite | raddoppia dopo ogni perdita (limite solo dal margine), torna a 1x dopo una vincita |
| Martingala morbida (×1,5, max 3x) | ×1,5 dopo ogni perdita (max 3x), torna a 1x dopo una vincita |
| D'Alembert | +0,5x dopo ogni perdita, −0,5x dopo ogni vincita (fra 1x e 3x) |
| Martingala sul conto | rischio doppio quando il conto è sotto più del 20% dal suo massimo |

## 1. C'è qualcosa da recuperare? Le vincite dopo le perdite

La martingala avrebbe un vantaggio reale solo se, dopo una perdita, la probabilità di vincere fosse più alta. Trade della regola standard al livello medio:

| Configurazione | Strategia | Trade | Win rate | Vince dopo una perdita | Vince dopo una vincita | Differenza significativa? |
|---|---|---|---|---|---|---|
| consigliata | ORB | 1454 | 43,9% | 44,8% | 42,4% | no (z = 0,91) |
| consigliata | RSI(2) | 136 | 72,8% | 72,4% | 72,1% | no (z = 0,03) |
| precedente | ORB Nasdaq | 738 | 47,0% | 49,9% | 43,6% | no (z = 1,69) |
| precedente | RSI(2) | 164 | 73,8% | 66,7% | 75,0% | no (z = −0,96) |

"Differenza significativa" vuol dire |z| ≥ 1,96, cioè una differenza che difficilmente è dovuta al caso, al 95%.

## 2. Configurazione consigliata: RSI(2) + ORB, walk-forward con parametri fissi

| Livello | Regola | Capitale finale | Calo max | Moltiplicatore medio chiesto | Moltiplicatore massimo chiesto | Rischio effettivo medio | Rend. annuo mediano (13 partenze) | Partenza peggiore | Partenze in perdita | Calo max peggiore | Rendimento / calo | Partenze con chiusura forzata | Ultimo anno |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| prudente | **Standard (% fissa del conto)** | 105,16 € | −14,1% | 1,00x | 1x | 1,24x | +15,6% | +5,0% | 0/13 | −14,1% | 1,11 | 0/13 | 55,61 € (+11,2%) |
| prudente | Martingala classica (max 8x) | 289,09 € | −39,1% | 3,43x | 8x | 3,27x | +35,5% | +14,8% | 0/13 | −46,4% | 0,77 | 0/13 | 67,81 € (+35,6%) |
| prudente | Martingala senza limite | 427,06 € | −57,3% | 19,10x | 1024x | 4,51x | +47,1% | +12,0% | 0/13 | −61,4% | 0,77 | 0/13 | 63,42 € (+26,8%) |
| prudente | Martingala morbida (×1,5, max 3x) | 146,60 € | −26,0% | 1,81x | 3x | 2,13x | +10,1% | +2,8% | 0/13 | −32,3% | 0,31 | 0/13 | 52,36 € (+4,7%) |
| prudente | D'Alembert | 151,76 € | −38,9% | 2,17x | 3x | 2,49x | +15,7% | −14,9% | 6/13 | −44,7% | 0,35 | 0/13 | 42,41 € (−15,2%) |
| prudente | Martingala sul conto | 105,16 € | −14,1% | 1,00x | 1x | 1,24x | +15,6% | +5,0% | 0/13 | −14,1% | 1,11 | 0/13 | 55,61 € (+11,2%) |
| medio | **Standard (% fissa del conto)** | 182,13 € | −36,3% | 1,00x | 1x | 2,28x | +53,9% | −5,3% | 1/13 | −48,3% | 1,12 | 0/13 | 52,82 € (+5,6%) |
| medio | Martingala classica (max 8x) | 1.097,94 € | −56,7% | 3,38x | 8x | 5,36x | +119,1% | −23,3% | 1/13 | −68,6% | 1,74 | 0/13 | 106,49 € (+113,0%) |
| medio | Martingala senza limite | 2.308,33 € | −66,0% | 16,84x | 1024x | 6,12x | +247,9% | −23,1% | 2/13 | −76,0% | 3,26 | 0/13 | 151,04 € (+202,1%) |
| medio | Martingala morbida (×1,5, max 3x) | 368,98 € | −37,7% | 1,79x | 3x | 3,30x | +78,2% | −24,7% | 1/13 | −71,7% | 1,09 | 0/13 | 56,12 € (+12,2%) |
| medio | D'Alembert | 346,76 € | −43,4% | 2,13x | 3x | 3,84x | +69,5% | −6,8% | 1/13 | −70,3% | 0,99 | 0/13 | 80,43 € (+60,9%) |
| medio | Martingala sul conto | 232,71 € | −27,9% | 1,05x | 2x | 2,24x | +70,4% | +8,7% | 0/13 | −46,7% | 1,51 | 0/13 | 54,62 € (+9,2%) |
| aggressivo | **Standard (% fissa del conto)** | 372,13 € | −48,7% | 1,00x | 1x | 3,56x | +92,9% | +25,3% | 0/13 | −70,9% | 1,31 | 0/13 | 82,95 € (+65,9%) |
| aggressivo | Martingala classica (max 8x) | 291,79 € | −95,8% | 3,31x | 8x | 7,96x | +101,9% | −37,5% | 4/13 | −95,8% | 1,06 | 8/13 | 250,93 € (+401,9%) |
| aggressivo | Martingala senza limite | 417,92 € | −95,9% | 12,64x | 512x | 8,16x | +120,1% | −37,5% | 4/13 | −96,5% | 1,24 | 9/13 | 323,22 € (+546,4%) |
| aggressivo | Martingala morbida (×1,5, max 3x) | 679,51 € | −60,9% | 1,78x | 3x | 5,96x | +130,4% | +47,5% | 0/13 | −76,7% | 1,70 | 0/13 | 115,73 € (+131,5%) |
| aggressivo | D'Alembert | 575,12 € | −65,8% | 2,13x | 3x | 6,96x | +115,3% | +42,2% | 0/13 | −73,5% | 1,57 | 0/13 | 102,80 € (+105,6%) |
| aggressivo | Martingala sul conto | 579,72 € | −49,6% | 1,18x | 2x | 4,12x | +124,7% | −46,2% | 2/13 | −86,3% | 1,44 | 2/13 | 127,53 € (+155,1%) |

Il **moltiplicatore chiesto** è quello voluto dalla regola. Il **rischio effettivo medio** è il rischio davvero preso, in multipli del rischio standard del livello prudente: tiene conto del lotto minimo e del margine, che spesso riducono la posizione voluta. "Rendimento / calo" è il rendimento annuo mediano diviso per il calo massimo peggiore.

## 3. Configurazione precedente: RSI(2) + ORB + Trend oro/argento

| Livello | Regola | Capitale finale | Calo max | Moltiplicatore medio chiesto | Moltiplicatore massimo chiesto | Rischio effettivo medio | Rend. annuo mediano (13 partenze) | Partenza peggiore | Partenze in perdita | Calo max peggiore | Rendimento / calo | Partenze con chiusura forzata | Ultimo anno |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| prudente | **Standard (% fissa del conto)** | 124,11 € | −23,5% | 1,00x | 1x | 1,53x | +23,2% | −3,1% | 1/13 | −40,9% | 0,57 | 0/13 | 48,51 € (−3,0%) |
| prudente | Martingala classica (max 8x) | 675,61 € | −40,4% | 2,33x | 8x | 2,19x | +21,0% | +6,2% | 0/13 | −87,5% | 0,24 | 1/13 | 56,79 € (+13,6%) |
| prudente | Martingala senza limite | 1.190,53 € | −39,4% | 2,83x | 32x | 2,40x | +56,8% | +10,3% | 0/13 | −55,8% | 1,02 | 0/13 | 55,21 € (+10,4%) |
| prudente | Martingala morbida (×1,5, max 3x) | 246,76 € | −29,0% | 1,50x | 3x | 1,49x | +25,0% | +3,9% | 0/13 | −40,7% | 0,61 | 0/13 | 52,91 € (+5,8%) |
| prudente | D'Alembert | 286,85 € | −28,6% | 2,00x | 3x | 1,80x | +31,1% | −9,6% | 1/13 | −42,1% | 0,74 | 0/13 | 45,15 € (−9,7%) |
| prudente | Martingala sul conto | 128,31 € | −20,8% | 1,01x | 2x | 1,53x | +32,9% | −3,1% | 1/13 | −29,4% | 1,12 | 0/13 | 48,51 € (−3,0%) |
| medio | **Standard (% fissa del conto)** | 408,15 € | −29,2% | 1,00x | 1x | 1,82x | +62,6% | −32,5% | 1/13 | −54,3% | 1,15 | 0/13 | 33,30 € (−33,4%) |
| medio | Martingala classica (max 8x) | 2.087,06 € | −60,0% | 2,31x | 8x | 3,98x | +112,1% | −36,6% | 2/13 | −88,2% | 1,27 | 3/13 | 31,10 € (−37,8%) |
| medio | Martingala senza limite | 2.631,15 € | −60,9% | 2,80x | 32x | 4,06x | +153,7% | −45,6% | 2/13 | −86,5% | 1,78 | 2/13 | 27,91 € (−44,2%) |
| medio | Martingala morbida (×1,5, max 3x) | 1.020,28 € | −39,2% | 1,48x | 3x | 2,74x | +76,3% | −28,1% | 3/13 | −86,8% | 0,88 | 1/13 | 67,14 € (+34,3%) |
| medio | D'Alembert | 1.526,44 € | −55,0% | 1,97x | 3x | 3,68x | +84,1% | −0,7% | 1/13 | −61,2% | 1,37 | 0/13 | 49,85 € (−0,3%) |
| medio | Martingala sul conto | 470,28 € | −30,5% | 1,02x | 2x | 1,84x | +81,7% | −26,9% | 2/13 | −52,7% | 1,55 | 0/13 | 36,83 € (−26,3%) |
| aggressivo | **Standard (% fissa del conto)** | 1.707,74 € | −48,8% | 1,00x | 1x | 3,76x | +201,1% | +23,2% | 0/13 | −83,3% | 2,41 | 1/13 | 86,33 € (+72,7%) |
| aggressivo | Martingala classica (max 8x) | 8.984,74 € | −67,4% | 2,32x | 8x | 6,44x | +331,2% | −19,3% | 1/13 | −85,9% | 3,86 | 8/13 | 98,37 € (+96,7%) |
| aggressivo | Martingala senza limite | 9.225,32 € | −67,1% | 2,82x | 32x | 6,44x | +333,8% | +99,6% | 0/13 | −74,7% | 4,47 | 8/13 | 98,37 € (+96,7%) |
| aggressivo | Martingala morbida (×1,5, max 3x) | 2.019,40 € | −78,7% | 1,48x | 3x | 5,36x | +210,2% | +24,6% | 0/13 | −86,0% | 2,44 | 6/13 | 77,48 € (+55,0%) |
| aggressivo | D'Alembert | 2.318,97 € | −85,3% | 1,96x | 3x | 6,88x | +186,3% | −13,7% | 1/13 | −86,7% | 2,15 | 8/13 | 77,95 € (+55,9%) |
| aggressivo | Martingala sul conto | 3.965,32 € | −62,8% | 1,27x | 2x | 4,64x | +279,9% | +56,0% | 0/13 | −85,2% | 3,29 | 1/13 | 119,55 € (+139,1%) |

## 4. Confronto a parità di rischio effettivo

Una regola che rischia di più guadagna di più quasi per forza. Per ogni martingala c'è la regola standard con il rischio effettivo medio più vicino, nella stessa configurazione:

| Configurazione | Regola | Livello | Rischio effettivo | Rend. annuo mediano | Calo max peggiore | Chiusure forzate | Standard più vicino | Rischio effettivo | Rend. annuo mediano | Calo max peggiore | Chiusure forzate |
|---|---|---|---|---|---|---|---|---|---|---|---|
| consigliata | Martingala classica (max 8x) | prudente | 3,27x | +35,5% | −46,4% | 0/13 | standard aggressivo | 3,56x | +92,9% | −70,9% | 0/13 |
| consigliata | Martingala senza limite | prudente | 4,51x | +47,1% | −61,4% | 0/13 | standard aggressivo | 3,56x | +92,9% | −70,9% | 0/13 |
| consigliata | Martingala morbida (×1,5, max 3x) | prudente | 2,13x | +10,1% | −32,3% | 0/13 | standard medio | 2,28x | +53,9% | −48,3% | 0/13 |
| consigliata | D'Alembert | prudente | 2,49x | +15,7% | −44,7% | 0/13 | standard medio | 2,28x | +53,9% | −48,3% | 0/13 |
| precedente | Martingala classica (max 8x) | prudente | 2,19x | +21,0% | −87,5% | 1/13 | standard medio | 1,82x | +62,6% | −54,3% | 0/13 |
| precedente | Martingala senza limite | prudente | 2,40x | +56,8% | −55,8% | 0/13 | standard medio | 1,82x | +62,6% | −54,3% | 0/13 |
| precedente | Martingala morbida (×1,5, max 3x) | prudente | 1,49x | +25,0% | −40,7% | 0/13 | standard prudente | 1,53x | +23,2% | −40,9% | 0/13 |
| precedente | D'Alembert | prudente | 1,80x | +31,1% | −42,1% | 0/13 | standard medio | 1,82x | +62,6% | −54,3% | 0/13 |

## 5. Il backtest è stato fortunato? Monte Carlo sull'ordine dei trade

Il backtest mostra una sola sequenza di trade. Per la martingala l'ordine conta più di tutto, perché la rovina arriva da una lunga serie di perdite. Ho preso i **738 trade reali dell'ORB sul Nasdaq** (30 minuti, costi inclusi, win rate 47,0%, guadagno medio 0,072 volte il rischio) e li ho rimescolati **5.000 volte**. I trade e il guadagno medio restano gli stessi, cambia solo l'ordine. Il rischio è in % del conto, con il limite di leva ESMA 1:20.

**Nel periodo reale la serie di perdite più lunga è stata di 5 trade. Con un ordine casuale la serie più lunga tipica è di 9.** Il periodo testato ha avuto serie di perdite insolitamente corte, cioè proprio le condizioni ideali per la martingala.

| Livello | Regola | Periodo reale: capitale × | Periodo reale: calo max | Ordine casuale: capitale × mediano | Ordine casuale: capitale × nel 5% peggiore | Prob. di chiudere in perdita | Prob. calo oltre 50% | Prob. calo oltre 80% | Su 100 ordini casuali, quanti fanno peggio del reale |
|---|---|---|---|---|---|---|---|---|---|
| prudente | Standard | 1,48 | −17,4% | 1,48 | 1,48 | 0,0% | 0,0% | 0,0% | 56 |
| prudente | Classica (max 8x) | 6,60 | −46,4% | 2,07 | 0,78 | 11,2% | 59,0% | 1,1% | 98 |
| prudente | Senza limite | 12,12 | −45,7% | 1,75 | 0,37 | 27,1% | 88,7% | 20,0% | 99 |
| prudente | Morbida | 2,63 | −28,0% | 1,79 | 1,33 | 0,2% | 0,7% | 0,0% | 98 |
| prudente | D'Alembert | 3,10 | −34,2% | 2,11 | 1,56 | 0,0% | 4,6% | 0,0% | 98 |
| medio | Standard | 2,05 | −32,1% | 2,05 | 2,05 | 0,0% | 0,9% | 0,0% | 9 |
| medio | Classica (max 8x) | 12,00 | −69,6% | 2,00 | 0,43 | 22,4% | 98,6% | 36,2% | 98 |
| medio | Senza limite | 14,45 | −70,6% | 1,86 | 0,32 | 27,9% | 99,1% | 46,7% | 98 |
| medio | Morbida | 5,48 | −49,0% | 2,61 | 1,45 | 0,5% | 49,3% | 0,2% | 98 |
| medio | D'Alembert | 6,74 | −57,5% | 3,16 | 1,78 | 0,0% | 82,9% | 2,6% | 99 |
| aggressivo | Standard | 3,21 | −55,0% | 3,21 | 3,21 | 0,0% | 63,9% | 0,3% | 73 |
| aggressivo | Classica (max 8x) | 12,44 | −83,6% | 1,49 | 0,24 | 35,3% | 100,0% | 83,4% | 98 |
| aggressivo | Senza limite | 12,44 | −83,6% | 1,56 | 0,25 | 33,6% | 100,0% | 83,0% | 98 |
| aggressivo | Morbida | 8,68 | −75,1% | 2,84 | 1,03 | 4,6% | 99,7% | 37,5% | 97 |
| aggressivo | D'Alembert | 9,57 | −83,8% | 2,29 | 0,91 | 7,2% | 100,0% | 76,1% | 100 |

Con la regola standard il capitale finale non dipende dall'ordine dei trade, perché ogni trade rischia la stessa percentuale. Cambia solo il calo massimo. Con la martingala invece l'ordine decide tutto.

## 6. Conclusioni

1. **Nel backtest la martingala sembra funzionare.** Ai livelli prudente e medio rende più della regola standard dello stesso livello, ed è questo che la fa sembrare una buona idea. Però rischia in media 2–4 volte di più. A parità di rischio effettivo (sezione 4) la regola standard rende quasi sempre di più.
2. **Ma è fortuna nell'ordine dei trade.** La sequenza reale è migliore di 97–100 ordini casuali su 100 per ogni tipo di martingala. Con gli stessi trade in ordine casuale, la martingala classica al livello medio ha un capitale finale mediano di 2,00 volte quello iniziale, praticamente uguale alla standard (2,05 volte). Però ha il 22,4% di probabilità di chiudere in perdita, contro lo 0,0% della standard. Ha anche il 36,2% di probabilità di un calo oltre l'80%, contro lo 0,0%.
3. **Non c'è un vantaggio statistico da sfruttare.** La probabilità di vincere dopo una perdita non è significativamente più alta (sezione 1). La martingala non aumenta il guadagno atteso: lo sposta da "tanti piccoli guadagni" a "rare perdite enormi".
4. **Al livello aggressivo il conto salta già nel backtest.** Si guardano classica, senza limite e D'Alembert sulle due configurazioni, cioè 6 casi. In 5 di questi la chiusura forzata ESMA scatta in 8–9 partenze su 13, con un calo massimo del 96,5%.
5. **Con 50 € la martingala ha un limite fisico.** Dopo 3–4 perdite di fila la posizione voluta supera il margine disponibile, e il broker la riduce. Quindi la prima vincita non recupera tutte le perdite, e il meccanismo si rompe proprio quando servirebbe.
6. **La martingala sul conto** raddoppia il rischio quando il conto è sotto più del 20% dal suo massimo. Al livello medio ha migliorato un po' i risultati in tutte e due le configurazioni. Il rendimento mediano passa da +53,9% a +70,4% nella consigliata e da +62,6% a +81,7% nella precedente. Ha funzionato perché in questi 3 anni ogni calo è stato recuperato. Ma è la stessa scommessa: se un calo non si recupera, si raddoppia il rischio nel momento peggiore. Al livello aggressivo della configurazione consigliata porta a chiusure forzate in 2 partenze su 13 e a un calo massimo del 86,3%.

**In pratica: la martingala non va usata con queste strategie.** Resta la regola standard (rischio in % fissa del conto) della configurazione consigliata in [OTTIMIZZAZIONE.md](OTTIMIZZAZIONE.md). Se si vuole rischiare di più, conviene alzare il livello in modo costante: dà lo stesso guadagno atteso con un rischio di rovina molto più basso.

## Come riprodurre

```
python scripts/download_data.py dati/
python scripts/martingala.py dati/ .     # 36 configurazioni x 15 percorsi
python scripts/martingala_montecarlo.py dati/ .   # 5.000 ordini casuali dei trade ORB
python scripts/report_martingala.py .    # questo report
```

File prodotti in `risultati/`: `martingala.csv`, `martingala_curve.csv.gz`, `martingala_dipendenza_trade.json`, `martingala_montecarlo.json`.
