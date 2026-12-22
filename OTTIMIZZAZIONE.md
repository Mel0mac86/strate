# Ottimizzazione: come spremere di più le strategie senza ingannarsi

<!-- avviso-revisione -->
> **Avviso (dicembre 2026):** questo report è superato da [REVISIONE.md](REVISIONE.md). I risultati valgono solo per il 2023–2026, il periodo su cui le strategie sono state scelte: sul 2004–2023 non reggono. I numeri che includono l'ORB sono inoltre troppo ottimisti (quelli corretti sono in `risultati/corretti/`). **Da non usare per operare con soldi veri.**
<!-- /avviso-revisione -->

**Conto:** 50 € iniziali, broker con micro-lotti. Valgono le stesse regole di [CONTO_50_EURO.md](CONTO_50_EURO.md): lotti minimi, margine ESMA, chiusura forzata, swap e cambio reali.
**Periodo:** dall'11/12/2023 al 10/12/2026. **Simulazioni:** 60 configurazioni, ognuna ripetuta da 13 date di partenza e sull'ultimo anno, in totale 900 percorsi.

> Non è una consulenza finanziaria: sono risultati passati di un backtest.

## In breve

1. **Ottimizzare i parametri peggiora i risultati.** Scegliere ogni 6 mesi la soglia RSI, i minuti dell'ORB o il canale Donchian migliori sul passato rende *meno*, fuori campione, che tenere i parametri "da manuale". I parametri migliori del passato sono in buona parte fortuna.
2. **Ottimizzare *su quali mercati* fare trading e *quanto rischiare* aiuta.** Con i parametri fissi, il walk-forward sceglie ogni 6 mesi gli strumenti e le famiglie con Sharpe passato sopra 0,3 e dosa il rischio. Così RSI(2) + ORB, nei tre profili consigliati della sezione 5, perde al massimo da 1 partenza su 13, e la partenza peggiore fa −5,3% l'anno.
3. **Il risultato "ottimizzato" che si vede di solito è un'illusione.** Se si scelgono i parametri guardando tutti i 3 anni ("in-sample"), 50 € diventano 8.461,32 €. Lo stesso metodo, applicato onestamente senza guardare il futuro, arriva al massimo a qualche centinaio di euro.
4. **Il freno sulle perdite serve poco.** Dimezzare il rischio quando il conto è sotto del 20% dal massimo riduce quasi sempre il guadagno e solo a volte migliora il caso peggiore.
5. **Configurazione consigliata:** RSI(2) + ORB, parametri fissi, strumenti scelti col walk-forward. Le regole sono nella sezione 5.

## 1. Come è stata fatta l'ottimizzazione

È stata costruita una libreria di **394 varianti**, con gli stessi costi reali del primo report:

| Famiglia | Strumenti | Parametri provati |
|---|---|---|
| RSI(2) mean reversion | 6 indici, oro, argento | soglia RSI 5/10/15/20/25 × uscita sopra SMA 3/5/10 × filtro di trend SMA 100/200 |
| Opening Range Breakout | Nasdaq, S&P 500 | range 15/30/45/60 min × target nessuno/1R/1,5R/2R × filtro di direzione nessuno/SMA50/SMA200 |
| Trend Donchian (solo long) | oro, argento, petrolio, Bitcoin | canali 20/10, 40/20, 55/20, 100/50 |
| Momentum (solo long) | tutti i 14 CFD | 63, 126 o 252 giorni |

**Walk-forward:** ogni 6 mesi (11/12/2023, 11/06/2024, … 11/06/2026) si guarda **solo il passato**, cioè dal 2021 per le strategie giornaliere e dal 2023 per l'ORB. Si sceglie:
- per ogni strumento, la variante con lo Sharpe migliore. Lo strumento si tiene solo se quello Sharpe supera 0,3;
- le famiglie da usare, quelle con Sharpe passato sopra 0,3;
- il rischio di ogni famiglia, dosato in modo che abbia il 15% di volatilità annua sui dati passati.

Poi la scelta si usa nei 6 mesi successivi, senza modificarla. Due versioni:
- **parametri ottimizzati**: si sceglie tutto, compresi soglia, minuti e canale;
- **parametri fissi**: i parametri restano quelli classici (RSI2 < 10 con uscita sopra la SMA5 e filtro SMA200; ORB 30 minuti con uscita alle 16:00; Donchian 55/20; momentum 12 mesi). Si scelgono solo strumenti, famiglie e rischio.

**Come confronto** ci sono due configurazioni:
- **in-sample**: le stesse scelte fatte guardando tutti i 3 anni. È un limite irraggiungibile, perché nella realtà il futuro non si conosce;
- **nessuna ottimizzazione**: la configurazione dei report precedenti, cioè RSI(2) + ORB + Trend oro/argento a rischi sommati.

**Robustezza:** ogni configurazione parte anche da 13 date diverse, ogni 2 mesi da dicembre 2023 a dicembre 2025, sempre con 50 € e sempre fino al 10/12/2026. Una configurazione buona deve guadagnare quasi sempre, non solo partendo nel giorno fortunato.

## 2. Il punto chiave: ottimizzare i parametri non paga

Motore percentuale, cioè senza i limiti di lotto del conto da 50 €, con tutte le famiglie e il 15% di volatilità per famiglia:

| Metodo | Rendimento totale in 3 anni | Sharpe |
|---|---|---|
| in-sample, cioè guardando il futuro | +595,0% | 1,82 |
| walk-forward, parametri ottimizzati | +102,5% | 0,71 |
| walk-forward, parametri fissi | +117,0% | 0,82 |

Il rendimento in-sample è circa 5 volte quello che si sarebbe ottenuto davvero. Tra i due walk-forward, **i parametri fissi battono quelli ottimizzati.** Il motivo è che i parametri ottimizzati sembrano meno rischiosi sul passato. Per questo il walk-forward dava a RSI(2) circa il doppio del rischio (fattore 14–17 invece di 8–9, vedi `risultati/ottimizzazione_scelte_*.csv`). Ma fuori campione quella calma non si ripete, e le perdite arrivano con una leva doppia.

Sul conto da 50 €, combinazione per combinazione (livello medio, senza freno):

| Combinazione | Metodo | Capitale finale | Calo max | Rend. annuo mediano (13 partenze) | Partenza peggiore | Partenze in perdita | Calo max peggiore | Partenze con chiusura forzata | Ultimo anno (50 € dall'11/12/2025) |
|---|---|---|---|---|---|---|---|---|---|
| solo RSI(2) | WF parametri fissi | 119,24 € | −46,7% | +44,5% | +17,9% | 0/13 | −47,4% | 0 | 59,16 € (+18,3%) |
| solo RSI(2) | WF parametri ottimizzati | 107,93 € | −63,4% | +11,0% | −34,6% | 6/13 | −71,3% | 0 | 32,36 € (−35,3%) |
| RSI(2) + ORB | WF parametri fissi | 182,13 € | −36,3% | +53,9% | −5,3% | 1/13 | −48,3% | 0 | 52,82 € (+5,6%) |
| RSI(2) + ORB | WF parametri ottimizzati | 171,72 € | −47,5% | −16,3% | −33,4% | 8/13 | −66,6% | 0 | 29,64 € (−40,7%) |
| RSI(2) + ORB + Trend | WF parametri fissi | 192,38 € | −36,4% | +56,2% | −8,0% | 2/13 | −47,5% | 0 | 46,91 € (−6,2%) |
| RSI(2) + ORB + Trend | WF parametri ottimizzati | 163,01 € | −45,4% | −30,3% | −76,5% | 9/13 | −90,4% | 5 | 28,17 € (−43,7%) |
| tutte le famiglie | WF parametri fissi | 221,65 € | −36,3% | +56,4% | −4,0% | 1/13 | −55,1% | 0 | 48,97 € (−2,1%) |
| tutte le famiglie | WF parametri ottimizzati | 183,87 € | −57,8% | −30,2% | −76,8% | 9/13 | −90,9% | 5 | 30,92 € (−38,2%) |

Con i parametri ottimizzati le combinazioni perdono da 6–9 partenze su 13. Con i parametri fissi da 0–2.

## 3. Tutte le configurazioni oneste (walk-forward, parametri fissi)

| Combinazione | Rischio | Freno | Capitale finale | Calo max | Rend. annuo mediano (13 partenze) | Partenza peggiore | Partenze in perdita | Calo max peggiore | Partenze con chiusura forzata | Ultimo anno (50 € dall'11/12/2025) |
|---|---|---|---|---|---|---|---|---|---|---|
| solo RSI(2) | prudente | no | 66,78 € | −8,0% | +9,7% | +7,9% | 0/13 | −9,5% | 0 | 57,89 € (+15,8%) |
| solo RSI(2) | prudente | sì | 66,78 € | −8,0% | +9,7% | +7,9% | 0/13 | −9,5% | 0 | 57,89 € (+15,8%) |
| solo RSI(2) | medio | no | 119,24 € | −46,7% | +44,5% | +17,9% | 0/13 | −47,4% | 0 | 59,16 € (+18,3%) |
| solo RSI(2) | medio | sì | 70,05 € | −41,2% | +37,3% | +4,0% | 0/13 | −51,3% | 0 | 59,16 € (+18,3%) |
| solo RSI(2) | aggressivo | no | 206,44 € | −60,3% | +62,7% | −41,6% | 2/13 | −93,1% | 2 | 103,05 € (+106,1%) |
| solo RSI(2) | aggressivo | sì | 191,56 € | −48,4% | +43,2% | −24,0% | 2/13 | −53,6% | 0 | 59,85 € (+19,7%) |
| RSI(2) + ORB | prudente | no | 105,16 € | −14,1% | +15,6% | +5,0% | 0/13 | −14,1% | 0 | 55,61 € (+11,2%) |
| RSI(2) + ORB | prudente | sì | 105,16 € | −14,1% | +15,6% | +5,0% | 0/13 | −14,1% | 0 | 55,61 € (+11,2%) |
| RSI(2) + ORB | medio | no | 182,13 € | −36,3% | +53,9% | −5,3% | 1/13 | −48,3% | 0 | 52,82 € (+5,6%) |
| RSI(2) + ORB | medio | sì | 161,85 € | −29,8% | +43,5% | −0,2% | 1/13 | −51,7% | 0 | 51,85 € (+3,7%) |
| RSI(2) + ORB | aggressivo | no | 372,13 € | −48,7% | +92,9% | +25,3% | 0/13 | −70,9% | 0 | 82,95 € (+65,9%) |
| RSI(2) + ORB | aggressivo | sì | 219,67 € | −42,0% | +38,7% | −10,5% | 2/13 | −65,7% | 0 | 58,69 € (+17,4%) |
| RSI(2) + ORB + Trend | prudente | no | 99,92 € | −22,7% | +17,0% | +7,6% | 0/13 | −22,7% | 0 | 53,96 € (+7,9%) |
| RSI(2) + ORB + Trend | prudente | sì | 98,88 € | −21,9% | +17,0% | +7,6% | 0/13 | −21,9% | 0 | 53,96 € (+7,9%) |
| RSI(2) + ORB + Trend | medio | no | 192,38 € | −36,4% | +56,2% | −8,0% | 2/13 | −47,5% | 0 | 46,91 € (−6,2%) |
| RSI(2) + ORB + Trend | medio | sì | 159,33 € | −32,5% | +47,2% | −7,9% | 3/13 | −47,9% | 0 | 47,25 € (−5,5%) |
| RSI(2) + ORB + Trend | aggressivo | no | 318,98 € | −51,2% | +72,9% | +8,0% | 0/13 | −70,9% | 0 | 65,74 € (+31,5%) |
| RSI(2) + ORB + Trend | aggressivo | sì | 205,59 € | −44,5% | +53,4% | −12,8% | 4/13 | −65,7% | 0 | 69,13 € (+38,3%) |
| tutte le famiglie | prudente | no | 150,45 € | −34,2% | +16,9% | +8,1% | 0/13 | −34,2% | 0 | 54,24 € (+8,5%) |
| tutte le famiglie | prudente | sì | 156,46 € | −28,6% | +16,9% | +9,0% | 0/13 | −28,6% | 0 | 54,71 € (+9,4%) |
| tutte le famiglie | medio | no | 221,65 € | −36,3% | +56,4% | −4,0% | 1/13 | −55,1% | 0 | 48,97 € (−2,1%) |
| tutte le famiglie | medio | sì | 229,61 € | −35,4% | +52,8% | −7,9% | 2/13 | −58,9% | 0 | 60,21 € (+20,4%) |
| tutte le famiglie | aggressivo | no | 76,07 € | −72,5% | +22,6% | −40,4% | 2/13 | −92,2% | 6 | 60,14 € (+20,3%) |
| tutte le famiglie | aggressivo | sì | 46,06 € | −84,6% | −2,7% | −23,5% | 10/13 | −89,6% | 6 | 48,69 € (−2,6%) |

"Partenza peggiore" è il rendimento annuo della peggiore fra le 13 date di partenza. "Calo max peggiore" è il calo dal massimo peggiore fra quelle partenze.

## 4. Confronto con la configurazione precedente e con l'in-sample

| Configurazione | Rischio | Capitale finale | Calo max | Rend. annuo mediano (13 partenze) | Partenza peggiore | Partenze in perdita | Calo max peggiore | Partenze con chiusura forzata | Ultimo anno (50 € dall'11/12/2025) |
|---|---|---|---|---|---|---|---|---|---|
| Precedente: RSI(2) + ORB + Trend, nessuna ottimizzazione | prudente | 124,11 € | −23,5% | +23,2% | −3,1% | 1/13 | −40,9% | 0 | 48,51 € (−3,0%) |
| **Nuova: RSI(2) + ORB, WF parametri fissi** | prudente | 105,16 € | −14,1% | +15,6% | +5,0% | 0/13 | −14,1% | 0 | 55,61 € (+11,2%) |
| In-sample, tutte le famiglie (bara) | prudente | 229,19 € | −23,3% | +52,7% | +28,0% | 0/13 | −28,3% | 0 | 64,80 € (+29,6%) |
| Precedente: RSI(2) + ORB + Trend, nessuna ottimizzazione | medio | 408,15 € | −29,2% | +62,6% | −32,5% | 1/13 | −54,3% | 0 | 33,30 € (−33,4%) |
| **Nuova: RSI(2) + ORB, WF parametri fissi** | medio | 182,13 € | −36,3% | +53,9% | −5,3% | 1/13 | −48,3% | 0 | 52,82 € (+5,6%) |
| In-sample, tutte le famiglie (bara) | medio | 1.359,34 € | −30,4% | +140,9% | +72,6% | 0/13 | −34,2% | 0 | 90,16 € (+80,3%) |
| Precedente: RSI(2) + ORB + Trend, nessuna ottimizzazione | aggressivo | 1.707,74 € | −48,8% | +201,1% | +23,2% | 0/13 | −83,3% | 1 | 86,33 € (+72,7%) |
| **Nuova: RSI(2) + ORB, WF parametri fissi** | aggressivo | 372,13 € | −48,7% | +92,9% | +25,3% | 0/13 | −70,9% | 0 | 82,95 € (+65,9%) |
| In-sample, tutte le famiglie (bara) | aggressivo | 8.461,32 € | −49,3% | +397,5% | +175,9% | 0/13 | −49,3% | 0 | 143,04 € (+186,1%) |

Partendo l'11/12/2023 la configurazione precedente guadagna di più. Però i suoi strumenti, cioè i 6 indici per RSI(2), il Nasdaq per l'ORB e oro e argento per il trend, sono stati scelti guardando proprio questi 3 anni. Contiene quindi un po' di "in-sample". La nuova configurazione invece sceglie solo con i dati del passato, e ha due vantaggi:
- **la partenza peggiore è molto meno grave.** Al livello medio la nuova fa −5,3% l'anno, la precedente −32,5%. Ai livelli prudente e aggressivo la nuova non perde da nessuna partenza;
- **nell'ultimo anno guadagna a ogni livello.** La precedente, al livello medio, ha perso il 33,4% del conto.

L'ottimizzazione non ha prodotto più guadagno. Ha prodotto **un guadagno più affidabile**.

## 5. Configurazione consigliata

**RSI(2) + ORB, parametri fissi, strumenti e rischio rivisti ogni 6 mesi con il walk-forward.** È la stessa configurazione a tre livelli di rischio. Si sceglie il livello in base a quanto calo si sopporta:

| Profilo | Rischio | Freno | Capitale finale | Calo max | Rend. annuo mediano (13 partenze) | Partenza peggiore | Partenze in perdita | Calo max peggiore | Partenze con chiusura forzata | Ultimo anno (50 € dall'11/12/2025) |
|---|---|---|---|---|---|---|---|---|---|---|
| **Tranquillo** | prudente | no | 105,16 € | −14,1% | +15,6% | +5,0% | 0/13 | −14,1% | 0 | 55,61 € (+11,2%) |
| **Bilanciato** | medio | no | 182,13 € | −36,3% | +53,9% | −5,3% | 1/13 | −48,3% | 0 | 52,82 € (+5,6%) |
| **Massimo rendimento** | aggressivo | no | 372,13 € | −48,7% | +92,9% | +25,3% | 0/13 | −70,9% | 0 | 82,95 € (+65,9%) |

Il profilo "massimo rendimento" ha guadagnato da 13 partenze su 13. Ha però avuto cali fino al 70,9%: in un momento qualsiasi il conto può valere meno di un terzo del suo massimo. Va usato solo con soldi che si è pronti a perdere.

Il freno sulle perdite non è incluso. Al livello medio riduce il rendimento mediano e non elimina la partenza in perdita (sezione 6). Per altri modi di variare la dimensione dei trade vedi [ANTI_MARTINGALA.md](ANTI_MARTINGALA.md).

### Regole

**RSI(2) sugli indici.** Si compra quando, alla chiusura giornaliera, l'RSI a 2 periodi è sotto 10 e il prezzo è sopra la media mobile a 200 giorni. L'ingresso è all'apertura successiva. Si esce all'apertura dopo la prima chiusura sopra la media a 5 giorni. Solo long.

**ORB.** Il range è quello dei primi 30 minuti dopo l'apertura di New York (9:30–10:00). Si entra con un ordine stop sulla rottura del massimo (long) o del minimo (short) del range. Lo stop è sul lato opposto del range. La posizione si chiude alle 16:00 di New York. Al massimo un trade al giorno. Se la stessa candela a 5 minuti rompe sia il massimo sia il minimo, quel giorno non si opera.

**Revisione ogni 6 mesi**, a giugno e dicembre. Per ogni strumento si calcola lo Sharpe della strategia su tutti i dati passati: dal 2021 per RSI(2), dal 2023 per l'ORB. Si tiene lo strumento solo se lo Sharpe supera 0,3. Poi si ridosa il rischio come nella tabella qui sotto. Lo script `scripts/report_ottimizzazione.py` rifà questo calcolo.

### Scelte per i prossimi 6 mesi (dall'11/12/2026), calcolate con tutti i dati fino al 10/12/2026

Il rischio per trade è la percentuale del conto che si perde se il prezzo va contro di **1 ATR(20)** per RSI(2), oppure se viene **colpito lo stop** per l'ORB. Se più posizioni sono aperte insieme, il rischio di ciascuna si somma.

| Famiglia | Strumento | Sharpe passato | Rischio per trade: prudente | medio | aggressivo |
|---|---|---|---|---|---|
| RSI(2) mean reversion | DE30 | 0,32 | 0,9% | 1,8% | 3,6% |
| RSI(2) mean reversion | JP225 | 0,52 | 0,9% | 1,8% | 3,6% |
| RSI(2) mean reversion | NAS100 | 0,58 | 0,9% | 1,8% | 3,6% |
| RSI(2) mean reversion | SPX500 | 0,93 | 0,9% | 1,8% | 3,6% |
| RSI(2) mean reversion | US30 | 0,57 | 0,9% | 1,8% | 3,6% |
| Opening Range Breakout | NAS100 | 0,87 | 0,4% | 0,8% | 1,6% |
| Opening Range Breakout | SPX500 | 0,37 | 0,4% | 0,8% | 1,6% |


## 6. Cosa non migliora, e limiti onesti

- **Aggiungere Trend e Momentum** al conto da 50 € non aiuta. Con i micro-lotti molti trade su petrolio, Bitcoin e valute sono troppo grandi per il conto, e il rischio totale diventa troppo alto. La combinazione "tutte" al livello aggressivo ha avuto chiusure forzate.
- **Il freno** riduce il guadagno mediano in quasi tutte le configurazioni. Migliora la partenza peggiore quando il rischio è alto rispetto al conto. Con la configurazione precedente al livello medio passa da −32,5% a −4,1% l'anno. Con RSI(2) + ORB al livello medio passa da −5,3% a −0,2%.
- **Le 4 strategie di partenza sono state scelte guardando gli stessi 3 anni** (vedi [STRATEGIE.md](STRATEGIE.md)). Il walk-forward toglie l'ottimizzazione *dentro* le strategie, ma non la scelta iniziale delle famiglie. Nel futuro conviene aspettarsi meno di quanto mostrato qui.
- **50 € sono pochissimi.** Il lotto minimo obbliga a saltare trade o a farli più grandi del voluto. Con versamenti mensili, anche piccoli, il conto supera prima la soglia oltre cui ogni trade ha la dimensione giusta. Il rischio per trade va calcolato sempre sul conto reale.
- **Costi reali diversi:** il risultato vale per spread, swap e micro-lotti simili a quelli simulati. Prima di aprire il conto, controlla nella scheda del broker spread, finanziamento overnight e dimensione minima.

## Come riprodurre

```
python scripts/download_data.py dati/
python scripts/ottimizza.py dati/ .               # 60 configurazioni x 14 percorsi, circa 40 minuti
python scripts/report_ottimizzazione.py dati/ .   # questo report e le scelte per il prossimo semestre
```

File prodotti in `risultati/`:
- `ottimizzazione_conto50.csv`: tutte le configurazioni;
- `ottimizzazione_curve.csv.gz`: le curve del conto;
- `ottimizzazione_percentuale.json`: il motore percentuale;
- `ottimizzazione_scelte_*.csv`: le scelte di ogni semestre per ogni metodo.
