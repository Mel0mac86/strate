# Anti-martingala sul conto da 50 €

<!-- avviso-revisione -->
> **Avviso (dicembre 2026):** questo report è superato da [REVISIONE.md](REVISIONE.md). I risultati valgono solo per il 2023–2026, il periodo su cui le strategie sono state scelte: sul 2004–2023 non reggono. I numeri che includono l'ORB sono inoltre troppo ottimisti (quelli corretti sono in `risultati/corretti/`). **Da non usare per operare con soldi veri.**
<!-- /avviso-revisione -->

**Conto:** 50 € iniziali, broker con micro-lotti. Valgono le stesse regole di [CONTO_50_EURO.md](CONTO_50_EURO.md): lotti minimi, margine ESMA, chiusura forzata, swap e cambio reali.
**Periodo:** dall'11/12/2023 al 10/12/2026. Ogni regola è provata anche da 13 date di partenza (ogni 2 mesi da dicembre 2023 a dicembre 2025) e sull'ultimo anno.

> Non è una consulenza finanziaria: sono risultati passati di un backtest.

L'**anti-martingala** fa il contrario della martingala: **aumenta la posizione dopo una vincita e la riduce dopo una perdita**. L'idea è sfruttare le serie fortunate e rischiare poco in quelle sfortunate.

Funziona solo se le vincite tendono davvero a seguire altre vincite. Se i trade sono indipendenti, cambiare la dimensione in base all'ultimo risultato non aumenta il guadagno atteso: sposta solo il rischio.

## Regole provate

Il moltiplicatore si applica al rischio per trade del livello scelto (prudente, medio o aggressivo). Le vincite e le perdite si contano **separatamente per ogni strategia**: una perdita dell'ORB non riduce i trade di RSI(2).

| Regola | Come funziona |
|---|---|
| Standard (% fissa del conto) | rischio fisso in % del conto |
| Rischio fisso in € | Rischio fisso in € sul capitale iniziale (nessun reinvestimento) |
| Rischio in € ricalcolato ogni 6 mesi | Rischio fisso in €, ricalcolato sul conto ogni 6 mesi (alle date di revisione del walk-forward) |
| Paroli | raddoppia dopo ogni vincita, torna a 1x dopo 3 vincite di fila o dopo una perdita |
| Progressiva | ×1,5 dopo ogni vincita (max 3x), torna a 1x dopo una perdita |
| Difensiva | dimezza dopo ogni perdita (min 0,25x), torna a 1x dopo una vincita |
| Completa | ×1,5 dopo una vincita, ×0,5 dopo una perdita (fra 0,25x e 3x) |
| Curva del conto | 1,5x se il conto è sopra la sua media di 20 giorni, 0,5x se è sotto |

La regola **standard** è già una forma di anti-martingala, ma sul capitale: il rischio è una percentuale fissa del conto, quindi in euro cresce quando il conto sale e scende quando il conto cala. La regola **rischio fisso in €** serve come confronto: rischia sempre la stessa cifra, calcolata sui 50 € iniziali, e quindi non reinveste i guadagni.

Tutte le operazioni intraday dello stesso giorno (ORB su Nasdaq e S&P 500) sono dimensionate con il conto e la serie di vincite di inizio sessione. Il risultato di una non è noto quando si apre l'altra.

## 1. Le vincite seguono le vincite?

Trade della regola standard al livello medio, in ordine di chiusura, separati per strategia:

| Configurazione | Strategia | Trade | Win rate | Vince dopo una vincita | Vince dopo una perdita | Differenza significativa? | Rend. medio dopo vincita | Rend. medio dopo perdita | Autocorrelazione |
|---|---|---|---|---|---|---|---|---|---|
| consigliata | ORB | 1454 | 43,9% | 42,4% | 44,8% | no (z = −0,91) | −0,002% | 0,049% | −0,047 |
| consigliata | RSI(2) | 136 | 72,8% | 72,1% | 72,4% | no (z = −0,03) | 0,814% | 0,728% | −0,104 |
| precedente | ORB Nasdaq | 738 | 47,0% | 43,6% | 49,9% | no (z = −1,69) | −0,051% | 0,233% | −0,058 |
| precedente | RSI(2) | 164 | 73,8% | 75,0% | 66,7% | no (z = 0,96) | 0,653% | 0,664% | −0,130 |

"Differenza significativa" vuol dire che |z| ≥ 1,96, cioè che la differenza fra le due probabilità difficilmente è dovuta al caso, al 95%. Il rendimento è in % del conto al momento dell'ingresso.

## 2. Configurazione consigliata: RSI(2) + ORB, walk-forward con parametri fissi

| Livello | Regola | Capitale finale | Calo max | Rischio medio usato | Rend. annuo mediano (13 partenze) | Partenza peggiore | Partenze in perdita | Calo max peggiore | Rendimento / calo | Chiusure forzate | Ultimo anno |
|---|---|---|---|---|---|---|---|---|---|---|---|
| prudente | **Standard (% fissa del conto)** | 105,16 € | −14,1% | 1,00x | +15,6% | +5,0% | 0/13 | −14,1% | 1,11 | 0 | 55,61 € (+11,2%) |
| prudente | Rischio fisso in € | 69,96 € | −9,2% | 1,00x | +11,9% | +6,4% | 0/13 | −11,7% | 1,02 | 0 | 55,58 € (+11,2%) |
| prudente | Rischio in € ricalcolato ogni 6 mesi | 78,98 € | −9,1% | 1,00x | +14,5% | +5,5% | 0/13 | −11,7% | 1,24 | 0 | 55,18 € (+10,4%) |
| prudente | Paroli | 193,91 € | −36,4% | 1,76x | +27,8% | −24,5% | 1/13 | −61,4% | 0,45 | 0 | 36,63 € (−26,7%) |
| prudente | Progressiva | 115,60 € | −40,6% | 1,61x | +33,7% | −10,2% | 2/13 | −56,3% | 0,60 | 0 | 47,61 € (−4,8%) |
| prudente | Difensiva | 61,24 € | −8,5% | 0,64x | +8,4% | +3,3% | 0/13 | −9,7% | 0,87 | 0 | 55,40 € (+10,8%) |
| prudente | Completa | 87,24 € | −44,3% | 0,74x | +20,4% | −24,8% | 3/13 | −59,5% | 0,34 | 0 | 48,57 € (−2,9%) |
| prudente | Curva del conto | 61,37 € | −33,1% | 1,06x | +13,8% | +7,1% | 0/13 | −33,2% | 0,42 | 0 | 57,79 € (+15,6%) |
| medio | **Standard (% fissa del conto)** | 182,13 € | −36,3% | 1,00x | +53,9% | −5,3% | 1/13 | −48,3% | 1,12 | 0 | 52,82 € (+5,6%) |
| medio | Rischio fisso in € | 150,79 € | −17,5% | 1,00x | +45,8% | +33,2% | 0/13 | −19,1% | 2,40 | 0 | 67,71 € (+35,4%) |
| medio | Rischio in € ricalcolato ogni 6 mesi | 157,41 € | −38,4% | 1,00x | +46,6% | +20,7% | 0/13 | −55,3% | 0,84 | 0 | 70,12 € (+40,2%) |
| medio | Paroli | 260,15 € | −52,6% | 1,82x | +84,7% | −15,1% | 2/13 | −71,9% | 1,18 | 0 | 44,07 € (−11,9%) |
| medio | Progressiva | 119,42 € | −74,8% | 1,60x | +38,2% | −9,9% | 4/13 | −75,2% | 0,51 | 0 | 45,02 € (−10,0%) |
| medio | Difensiva | 120,27 € | −47,8% | 0,71x | +38,1% | +2,7% | 0/13 | −47,8% | 0,80 | 0 | 51,14 € (+2,3%) |
| medio | Completa | 113,12 € | −51,2% | 0,73x | +23,9% | −41,7% | 2/13 | −77,8% | 0,31 | 1 | 47,33 € (−5,3%) |
| medio | Curva del conto | 79,57 € | −38,9% | 0,96x | +16,8% | −8,5% | 2/13 | −51,6% | 0,33 | 0 | 51,32 € (+2,6%) |
| aggressivo | **Standard (% fissa del conto)** | 372,13 € | −48,7% | 1,00x | +92,9% | +25,3% | 0/13 | −70,9% | 1,31 | 0 | 82,95 € (+65,9%) |
| aggressivo | Rischio fisso in € | 204,14 € | −37,8% | 1,00x | +67,8% | −52,9% | 2/13 | −94,4% | 0,72 | 2 | 107,00 € (+114,0%) |
| aggressivo | Rischio in € ricalcolato ogni 6 mesi | 445,30 € | −32,7% | 1,00x | +99,9% | −78,1% | 2/13 | −94,8% | 1,05 | 2 | 102,41 € (+104,8%) |
| aggressivo | Paroli | 387,02 € | −78,8% | 1,79x | +53,6% | −51,7% | 5/13 | −94,9% | 0,56 | 9 | 17,92 € (−64,2%) |
| aggressivo | Progressiva | 213,57 € | −76,4% | 1,60x | −39,7% | −66,3% | 9/13 | −94,1% | −0,42 | 13 | 12,94 € (−74,1%) |
| aggressivo | Difensiva | 212,31 € | −45,2% | 0,64x | +45,9% | −0,4% | 1/13 | −72,3% | 0,63 | 0 | 53,40 € (+6,8%) |
| aggressivo | Completa | 44,32 € | −86,1% | 0,71x | −24,8% | −50,0% | 11/13 | −86,8% | −0,29 | 13 | 24,57 € (−50,9%) |
| aggressivo | Curva del conto | 267,30 € | −40,0% | 0,91x | +74,9% | −68,1% | 5/13 | −92,1% | 0,81 | 1 | 36,97 € (−26,1%) |

"Rischio medio usato" è la media del moltiplicatore sui trade eseguiti: sopra 1x la regola rischia in media più della standard. "Rendimento / calo" è il rendimento annuo mediano diviso per il calo massimo peggiore. Più è alto, più guadagno si ottiene per ogni punto di calo sopportato.

## 3. Configurazione precedente: RSI(2) + ORB + Trend oro/argento

| Livello | Regola | Capitale finale | Calo max | Rischio medio usato | Rend. annuo mediano (13 partenze) | Partenza peggiore | Partenze in perdita | Calo max peggiore | Rendimento / calo | Chiusure forzate | Ultimo anno |
|---|---|---|---|---|---|---|---|---|---|---|---|
| prudente | **Standard (% fissa del conto)** | 124,11 € | −23,5% | 1,00x | +23,2% | −3,1% | 1/13 | −40,9% | 0,57 | 0 | 48,51 € (−3,0%) |
| prudente | Rischio fisso in € | 119,86 € | −12,1% | 1,00x | +34,2% | +12,8% | 0/13 | −22,0% | 1,55 | 0 | 56,63 € (+13,3%) |
| prudente | Rischio in € ricalcolato ogni 6 mesi | 112,55 € | −23,4% | 1,00x | +14,8% | −2,6% | 1/13 | −38,7% | 0,38 | 0 | 48,77 € (−2,5%) |
| prudente | Paroli | 187,72 € | −27,2% | 1,74x | +59,1% | −8,6% | 2/13 | −60,1% | 0,98 | 0 | 45,75 € (−8,5%) |
| prudente | Progressiva | 172,14 € | −42,7% | 1,58x | +48,7% | +10,2% | 0/13 | −50,0% | 0,97 | 0 | 54,16 € (+8,3%) |
| prudente | Difensiva | 71,61 € | −22,7% | 0,85x | +17,1% | +8,9% | 0/13 | −23,0% | 0,74 | 0 | 60,45 € (+20,9%) |
| prudente | Completa | 60,78 € | −28,3% | 1,66x | +7,1% | −3,4% | 4/13 | −45,1% | 0,16 | 0 | 52,01 € (+4,0%) |
| prudente | Curva del conto | 142,53 € | −32,1% | 1,16x | +27,8% | +6,6% | 0/13 | −32,1% | 0,87 | 0 | 50,73 € (+1,5%) |
| medio | **Standard (% fissa del conto)** | 408,15 € | −29,2% | 1,00x | +62,6% | −32,5% | 1/13 | −54,3% | 1,15 | 0 | 33,30 € (−33,4%) |
| medio | Rischio fisso in € | 146,99 € | −18,8% | 1,00x | +42,4% | +27,0% | 0/13 | −35,4% | 1,20 | 0 | 65,72 € (+31,4%) |
| medio | Rischio in € ricalcolato ogni 6 mesi | 266,91 € | −37,1% | 1,00x | +47,8% | +2,0% | 0/13 | −45,2% | 1,06 | 0 | 54,59 € (+9,2%) |
| medio | Paroli | 909,29 € | −40,8% | 1,70x | +103,3% | −51,5% | 1/13 | −71,4% | 1,45 | 1 | 23,83 € (−52,3%) |
| medio | Progressiva | 284,73 € | −42,3% | 1,58x | +93,8% | −29,3% | 2/13 | −80,5% | 1,17 | 2 | 56,81 € (+13,6%) |
| medio | Difensiva | 173,98 € | −34,2% | 0,71x | +54,2% | +11,7% | 0/13 | −34,3% | 1,58 | 0 | 56,90 € (+13,8%) |
| medio | Completa | 171,11 € | −37,5% | 0,79x | +64,5% | −29,9% | 2/13 | −74,3% | 0,87 | 2 | 38,85 € (−22,3%) |
| medio | Curva del conto | 183,29 € | −57,8% | 1,05x | +69,0% | −7,8% | 2/13 | −57,8% | 1,19 | 0 | 43,11 € (−13,8%) |
| aggressivo | **Standard (% fissa del conto)** | 1.707,74 € | −48,8% | 1,00x | +201,1% | +23,2% | 0/13 | −83,3% | 2,41 | 1 | 86,33 € (+72,7%) |
| aggressivo | Rischio fisso in € | 255,21 € | −22,0% | 1,00x | +74,8% | +21,3% | 0/13 | −45,0% | 1,66 | 0 | 62,39 € (+24,8%) |
| aggressivo | Rischio in € ricalcolato ogni 6 mesi | 1.014,57 € | −39,0% | 1,00x | +132,2% | +44,3% | 0/13 | −79,1% | 1,67 | 1 | 102,55 € (+105,1%) |
| aggressivo | Paroli | 1.529,63 € | −73,0% | 1,72x | +143,2% | −39,9% | 3/13 | −84,9% | 1,69 | 13 | 49,35 € (−1,3%) |
| aggressivo | Progressiva | 840,48 € | −64,0% | 1,55x | +141,7% | −19,7% | 1/13 | −83,8% | 1,69 | 13 | 53,99 € (+8,0%) |
| aggressivo | Difensiva | 711,91 € | −37,8% | 0,71x | +129,2% | +26,3% | 0/13 | −68,5% | 1,89 | 0 | 73,29 € (+46,6%) |
| aggressivo | Completa | 193,74 € | −67,5% | 0,75x | +79,4% | −37,6% | 1/13 | −75,7% | 1,05 | 13 | 30,87 € (−38,3%) |
| aggressivo | Curva del conto | 1.156,22 € | −54,9% | 0,98x | +151,1% | +4,9% | 0/13 | −91,4% | 1,65 | 2 | 61,23 € (+22,5%) |

## 4. Confronto a parità di rischio

Una regola che rischia in media 1,8 volte di più guadagna di più quasi per forza. La domanda giusta è se guadagna di più **rispetto a rischiare semplicemente di più in modo costante**. Per ogni regola qui sotto c'è la regola standard al livello con rischio medio più vicino. Il calcolo è fatto al livello prudente della configurazione consigliata.

| Regola (livello prudente) | Rischio medio | Rend. annuo mediano | Calo max peggiore | Rendimento / calo | Standard con rischio simile | Rend. annuo mediano | Calo max peggiore | Rendimento / calo |
|---|---|---|---|---|---|---|---|---|
| Paroli | 1,76x | +27,8% | −61,4% | 0,45 | standard medio (2x) | +53,9% | −48,3% | 1,12 |
| Progressiva | 1,61x | +33,7% | −56,3% | 0,60 | standard medio (2x) | +53,9% | −48,3% | 1,12 |
| Difensiva | 0,64x | +8,4% | −9,7% | 0,87 | standard prudente (1x) | +15,6% | −14,1% | 1,11 |
| Completa | 0,74x | +20,4% | −59,5% | 0,34 | standard prudente (1x) | +15,6% | −14,1% | 1,11 |
| Curva del conto | 1,06x | +13,8% | −33,2% | 0,42 | standard prudente (1x) | +15,6% | −14,1% | 1,11 |

## 5. Conclusioni

1. **Le vincite non seguono le vincite.** In nessuna strategia la probabilità di vincere dopo una vincita è significativamente più alta che dopo una perdita. Per l'ORB è anzi un po' più bassa (42,4% contro 44,8%). Senza questa dipendenza l'anti-martingala non ha nulla da sfruttare.
2. **Aumentare dopo le vincite (Paroli, progressiva) fa guadagnare di più solo perché si rischia di più.** A parità di rischio medio fa peggio. Il Paroli al livello prudente rischia in media 1,76 volte di più e ha un rendimento mediano di +27,8% con un calo fino al 61,4%. La regola standard al livello medio rischia 2 volte di più, ma rende +53,9% con un calo fino al 48,3%.
3. **Al livello aggressivo l'anti-martingala porta alla rovina.** Con Paroli, progressiva e completa, la chiusura forzata ESMA scatta in 9–13 partenze su 13. Dopo 2–3 vincite di fila il rischio arriva a 2–4 volte il normale, e la perdita che segue colpisce proprio la posizione più grande.
4. **Ridurre dopo le perdite (difensiva) o seguire la curva del conto dà risultati che cambiano da una configurazione all'altra.** Nella configurazione precedente la difensiva al livello medio va meglio della standard: +54,2% mediano, nessuna partenza in perdita. Nella consigliata, invece, rende meno della standard (+38,1% contro +53,9%) con un calo simile. La curva del conto va peggio della standard nella configurazione consigliata. Con 50 € il rischio dimezzato finisce spesso sotto il lotto minimo, e molti trade vengono saltati: parte di queste differenze dipende da quali trade si saltano, non dalla regola.
5. **La sorpresa è il contrario dell'anti-martingala: il rischio fisso in €, senza reinvestire.** Al livello medio della configurazione consigliata non perde da nessuna partenza: la peggiore fa +33,2% l'anno, con un calo massimo del 19,1%. Il motivo è che, quando il conto cresce, lo stesso rischio in € diventa una percentuale sempre più piccola: il conto si "protegge" da solo. Il prezzo è che cresce più piano, perché i guadagni non vengono reinvestiti. Al livello aggressivo il vantaggio sparisce: quando il conto scende sotto i 50 €, la stessa cifra in € diventa un rischio troppo alto. La versione che ricalcola il rischio ogni 6 mesi perde gran parte del vantaggio.

**In pratica:** l'anti-martingala non migliora queste strategie, quindi resta la regola standard (rischio in % fissa del conto) della configurazione consigliata in [OTTIMIZZAZIONE.md](OTTIMIZZAZIONE.md). Chi vuole un conto più stabile può rischiare una cifra fissa in € al livello medio e alzarla solo di rado, per esempio quando il conto è raddoppiato. Questa regola esatta non è stata testata: ricalcolarla ogni 6 mesi ha già tolto buona parte della stabilità.

> **Attenzione a un errore comune nei backtest dell'anti-martingala.** Nella prima versione di questo test il Paroli portava 50 € a oltre 2.000 € al livello medio. Il simulatore, però, dimensionava il trade ORB sull'S&P 500 conoscendo già il risultato del trade sul Nasdaq dello stesso giorno, che va quasi sempre nella stessa direzione. Corretto l'errore, il vantaggio è sparito. Se un'anti-martingala sembra miracolosa, quasi sempre usa un'informazione che nella realtà non si ha ancora.

## Come riprodurre

```
python scripts/download_data.py dati/
python scripts/anti_martingala.py dati/ .     # 48 configurazioni x 15 percorsi
python scripts/report_anti_martingala.py .    # questo report
```

File prodotti in `risultati/`:
- `anti_martingala.csv`: tutte le configurazioni;
- `anti_martingala_curve.csv.gz`: le curve del conto;
- `anti_martingala_dipendenza_trade.json`: le statistiche sulla sequenza dei trade.
