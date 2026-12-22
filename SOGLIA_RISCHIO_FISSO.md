# Rischio fisso del 10% dopo una soglia del conto

<!-- avviso-revisione -->
> **Avviso (dicembre 2026):** questo report è superato da [REVISIONE.md](REVISIONE.md). I risultati valgono solo per il 2023–2026, il periodo su cui le strategie sono state scelte: sul 2004–2023 non reggono. I numeri che includono l'ORB sono inoltre troppo ottimisti (quelli corretti sono in `risultati/corretti/`). **Da non usare per operare con soldi veri.**
<!-- /avviso-revisione -->

**Configurazione:** quella del CAGR massimo, cioè RSI(2) + ORB con walk-forward e parametri fissi, livello 4x ([MASSIMIZZA_CAGR.md](MASSIMIZZA_CAGR.md)). **Conto:** 50 € iniziali, micro-lotti, costi, swap, lotti minimi, margine ESMA e chiusura forzata reali. **Periodo:** dall'11/12/2023 al 10/12/2026, più 13 date di partenza (ognuna da 50 €) e l'ultimo anno.

> Non è una consulenza finanziaria: sono risultati passati di un backtest.

**La regola:** si usa la regola normale a 4x finché il conto non arriva a una soglia (100, 150, 250 o 500 €, cioè 2, 3, 5 o 10 volte il capitale iniziale). Da lì in poi ogni trade rischia il 10%, e la soglia resta valida anche se poi il conto scende. Ho provato due versioni:

- **A. 10% del conto:** il 10% del conto del momento, quindi il rischio in euro continua a crescere col conto.
- **B. 10% in euro fisso:** il 10% del conto al momento della soglia, poi sempre la stessa cifra in euro. Per esempio, con la soglia a 100 € si rischiano 10 € a trade.

Per confronto ci sono anche il 5% e il 2% del conto. Il **rischio** di un trade è quanto si perde se il prezzo arriva allo stop (ORB) o si muove di 1 ATR contro, cioè dell'escursione media giornaliera (RSI(2)).

Con la regola normale a 4x ogni trade rischia in media il 3,8% del conto per RSI(2) e l'1,3% per l'ORB. Il 10% è più del doppio per RSI(2) e circa 7 volte tanto per l'ORB.

## In breve

1. **Il 10% del conto fa saltare il conto ogni volta.** In tutte le partenze che arrivano alla soglia scatta la chiusura forzata ESMA. Con la soglia a 100 € il conto sul percorso dal 2023 finisce a 11,06 €, con un calo massimo del 96,1%.
2. **Il motivo: il 10% a trade è troppo.** RSI(2) apre su più indici insieme, che spesso si muovono nella stessa direzione: un giorno storto colpisce tutte le posizioni insieme. Per l'ORB il 10% non si riesce nemmeno a raggiungere, perché lo stop è vicino e il margine ESMA blocca la posizione prima: il rischio vero si ferma intorno al 5,1%. Il 10% è anche oltre il rischio di massima crescita calcolato in [MASSIMIZZA_CAGR.md](MASSIMIZZA_CAGR.md), dove rischiare di più fa crescere il conto più lentamente.
3. **Il 10% fisso in euro è una lotteria.** Con 10 € fissi da 100 € il percorso dal 2023 arriva a 435,31 €, ma la chiusura forzata scatta in 7 partenze su 13 e l'ultimo anno fa −85,4%. Con 15 € fissi da 150 € il conto finisce a 7,28 €. Con un importo fisso, quando il conto scende la percentuale rischiata sale: nella versione da 15 € un trade RSI(2) ha rischiato in media il 21,0% del conto. È lo stesso meccanismo della martingala.
4. **La soglia di 500 € non viene mai raggiunta** in 3 anni da nessuna delle 13 partenze, quindi quella regola è uguale alla normale.
5. **Anche percentuali fisse più basse rendono meno della regola normale.** Il 5% e il 2% non fanno mai saltare il conto, ma il CAGR mediano scende fra +51,1% e +69,7%, contro +92,9%. Una percentuale uguale per tutti i trade dà all'ORB, che è la strategia più debole, tanto rischio quanto a RSI(2). La regola normale invece dà a RSI(2) quasi il triplo del rischio dell'ORB.

**Conclusione:** nessuna versione batte la regola normale a 4x (CAGR mediano +92,9%, nessuna partenza in perdita né chiusura forzata). Se l'obiettivo è proteggere i guadagni dopo una soglia, ha più senso abbassare il rischio, non portarlo al 10%: vedi la regola decrescente in [RISCHIO_CRESCENTE.md](RISCHIO_CRESCENTE.md).

## Risultati

Il **rischio a trade dopo la soglia** è quello davvero preso in media sul percorso dall'11/12/2023, in % del conto. È più basso del previsto quando il margine non permette posizioni più grandi.

| Regola | Soglia raggiunta il | Rischio a trade dopo la soglia (RSI(2) / ORB) | Capitale finale | CAGR | Calo max | Partenze che arrivano alla soglia | CAGR mediano (13 partenze) | Partenza peggiore | Calo max peggiore | Partenze con chiusura forzata | Ultimo anno |
|---|---|---|---|---|---|---|---|---|---|---|---|
| *Riferimento* | | | | | | | | | | | |
| **Standard 4x (nessuna soglia)** | mai | (3,8% / 1,3% regola normale) | 372,13 € | +95,3% | −48,7% | 0/13 | +92,9% | +25,3% | −70,9% | 0/13 | +65,9% |
| *A. 10% del conto dopo la soglia* | | | | | | | | | | | |
| 10% del conto fin dall'inizio | 11/12/2023 | 8,3% / 5,1% | 144,56 € | +42,5% | −93,0% | 13/13 | −51,2% | −77,7% | −98,5% | 13/13 | −78,0% |
| 4x, poi 10% del conto da 100 € | 09/08/2024 | 9,8% / 5,1% | 11,06 € | −39,6% | −96,1% | 13/13 | −51,2% | −75,7% | −98,1% | 13/13 | −77,4% |
| 4x, poi 10% del conto da 150 € | 20/11/2024 | 9,9% / 5,2% | 11,36 € | −39,0% | −94,2% | 7/13 | −39,0% | −65,8% | −98,7% | 7/13 | +65,9% |
| 4x, poi 10% del conto da 250 € | 06/01/2026 | 9,1% / 5,7% | 11,32 € | −39,1% | −98,6% | 5/13 | +28,8% | −46,8% | −98,6% | 5/13 | +65,9% |
| 4x, poi 10% del conto da 500 € | mai | (3,8% / 1,3% regola normale) | 372,13 € | +95,3% | −48,7% | 0/13 | +92,9% | +25,3% | −70,9% | 0/13 | +65,9% |
| *B. 10% in euro fisso dopo la soglia* | | | | | | | | | | | |
| 4x, poi 10% di 100 € = 10,00 € fissi a trade | 09/08/2024 | 4,0% / 3,2% | 435,31 € | +105,8% | −70,6% | 13/13 | +87,3% | −75,5% | −95,4% | 7/13 | −85,4% |
| 4x, poi 10% di 150 € = 15,00 € fissi a trade | 20/11/2024 | 21,0% / 6,5% | 7,28 € | −47,4% | −96,5% | 7/13 | +57,7% | −64,4% | −96,5% | 4/13 | +65,9% |
| 4x, poi 10% di 250 € = 25,00 € fissi a trade | 06/01/2026 | 6,5% / 4,5% | 562,66 € | +124,2% | −74,5% | 5/13 | +75,1% | −55,8% | −97,8% | 1/13 | +65,9% |
| 4x, poi 10% di 500 € = 50,00 € fissi a trade | mai | (3,8% / 1,3% regola normale) | 372,13 € | +95,3% | −48,7% | 0/13 | +92,9% | +25,3% | −70,9% | 0/13 | +65,9% |
| *C. Percentuali più basse (confronto)* | | | | | | | | | | | |
| 4x, poi 5% del conto da 100 € | 09/08/2024 | 4,4% / 3,8% | 172,49 € | +51,1% | −77,1% | 13/13 | +51,1% | +17,8% | −77,1% | 0/13 | +49,9% |
| 4x, poi 5% del conto da 250 € | 06/01/2026 | 4,7% / 4,0% | 274,63 € | +76,5% | −71,8% | 5/13 | +65,5% | +25,3% | −74,7% | 0/13 | +65,9% |
| 4x, poi 2% del conto da 100 € | 09/08/2024 | 2,1% / 1,8% | 196,79 € | +57,9% | −46,7% | 13/13 | +63,2% | +9,3% | −70,9% | 0/13 | +52,7% |
| 4x, poi 2% del conto da 250 € | 06/01/2026 | 1,8% / 1,8% | 283,80 € | +78,5% | −48,7% | 5/13 | +69,7% | +25,3% | −70,9% | 0/13 | +65,9% |

Le soglie e le percentuali sono state confrontate sugli stessi dati: è un'indicazione, non una regola ottimizzata.

## Come riprodurre

```
python scripts/soglia_rischio_fisso.py dati/ .        # 13 regole x 15 percorsi
python scripts/report_soglia_rischio_fisso.py .       # questo report
```

File: `risultati/soglia_rischio_fisso.csv`.
