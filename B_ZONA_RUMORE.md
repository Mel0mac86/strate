# Expert Advisor MT4: strategia B 2% + zona di rumore 4%

File: [`mql4/B_ZONA_RUMORE.mq4`](mql4/B_ZONA_RUMORE.mq4)

> Non è una consulenza finanziaria: i risultati sono un backtest. Provalo prima in demo.

**Stato:** il file è stato provato in un emulatore di MT4, dove ripete tutti i trade del backtest. **Non è ancora stato compilato in MetaEditor**, che qui non è disponibile: se compilando compare un errore, basta mandarmi il messaggio.

## Installazione

1. In MT4: *File → Apri cartella dati → MQL4 → Experts*, copia lì `B_ZONA_RUMORE.mq4`.
2. Aprilo in MetaEditor e premi F7 per compilarlo.
3. Apri due grafici, **Nasdaq 100** e **S&P 500**, e attacca l'EA a entrambi con le stesse impostazioni. Il timeframe non conta.
4. Attiva *AutoTrading* e, nelle proprietà dell'EA, *Consenti trading automatico*.
5. Apri una volta i grafici M5 e D1 di tutti e due e scorri indietro: servono almeno un mese di candele a 5 minuti e 160 candele giornaliere.
6. Il computer deve restare acceso e collegato, almeno dalle 15:30 alle 22:00 italiane, e all'apertura della giornata (mezzanotte italiana) per la strategia B. Meglio un VPS.

## Cosa controllare prima

- **`OffsetServerNY` (predefinito 7):** ore di differenza fra il server del broker e New York. Con un server GMT+2 d'inverno e GMT+3 d'estate è 7. Se non torna con l'orologio del PC, sul grafico compare un avviso e la zona di rumore non apre trade.
- **`ServerOraLegaleUE`:** metti `true` se il server cambia l'ora con l'Europa invece che con gli USA.
- **`SimboliAmmessi`:** se il broker chiama i due indici in modo diverso, aggiungi il nome. Su altri simboli l'EA non apre trade.
- **Spread:** la zona di rumore vive di margini piccoli. Se lo spread supera lo 0,03% del prezzo (`MaxSpreadZona`) non entra. Nel backtest era circa 0,01%.
- **Hedging:** le due strategie possono avere posizioni opposte sullo stesso indice. Serve un conto che lo permetta, come quasi tutti gli MT4 europei.

## Quanto capitale serve

Calcolato con la volatilità del 10/12/2026. Sotto queste cifre il lotto minimo rischia più di 3 volte il previsto e l'EA salta il trade. L'EA mostra sul grafico il valore esatto per il tuo broker.

| Lotto minimo del broker | Zona, S&P 500 | Zona, Nasdaq | B, S&P 500 | B, Nasdaq |
|---|---|---|---|---|
| 0,01 contratti (1 punto = 0,01 $) | 12 € | 69 € | 25 € | 138 € |
| 0,1 contratti (1 punto = 0,10 $) | 125 € | 688 € | 250 € | 1.377 € |
| 1 contratti (1 punto = 1,00 $) | 1.248 € | 6.883 € | 2.496 € | 13.766 € |

- **Con 50 € serve un broker con lotti da 0,01 contratti,** e anche così oggi il Nasdaq verrebbe in gran parte saltato finché il conto non cresce. Per fare tutti i trade servono circa 138 €.
- **Con il lotto minimo più comune, 0,1 contratti, 50 € non bastano:** in 3 anni sono diventati 43,12 €, con 0 trade di B invece di 76. Per fare tutti i trade servono circa 1.400 €.

## Metriche dell'EA nell'emulatore

Costi inclusi, fino al 10/12/2026.

| Metrica | 50 €, 5 anni | 50 €, 3 anni | 50 €, ultimo anno | 1.000 €, lotto 0,1, 3 anni | 1.000 €, lotto 0,1, ultimo anno |
|---|---|---|---|---|---|
| Capitale finale (€) | 272,16 € | 176,45 € | 78,42 € | 2.795 € | 1.571 € |
| Rendimento annuo composto (CAGR) | 40% | 52% | 57% | 41% | 57% |
| Max drawdown | −24% | −30% | −22% | −24% | −16% |
| Profit factor | 1,31 | 1,37 | 1,43 | 1,32 | 1,50 |
| Sharpe | 1,19 | 1,25 | 1,23 | 1,17 | 1,34 |
| Trade | 1559 | 932 | 291 | 932 | 308 |
| Win rate | 43% | 42% | 39% | 42% | 40% |
| Vincita media (€) | 1,41 € | 1,20 € | 0,84 € | 19,08 € | 14,12 € |
| Perdita media (€) | −0,80 € | −0,64 € | −0,37 € | −10,53 € | −6,19 € |
| Trade migliore (€) | 20,70 € | 12,42 € | 6,92 € | 220,81 € | 102,01 € |
| Trade peggiore (€) | −20,35 € | −17,46 € | −1,78 € | −203,54 € | −76,43 € |
| Mesi positivi | 64% | 62% | 54% | 59% | 62% |
| Mese peggiore | −13% | −15% | −11% | −13% | −4% |
| Guadagno di B | 127,28 € (109 trade) | 84,93 € (76 trade) | 9,46 € (15 trade) | 1.158 € (76 trade) | 370,24 € (24 trade) |
| Guadagno della zona di rumore | 94,88 € (1450 trade) | 41,52 € (856 trade) | 18,95 € (276 trade) | 636,82 € (856 trade) | 201,17 € (284 trade) |
| Backtest Python, stesso conto | 284,73 € | 175,86 € | 61,64 € | – | – |

**L'ultimo anno da 50 € va letto con cautela:** 78,42 € nell'EA e 61,64 € nel backtest. La differenza viene da pochi trade sul Nasdaq proprio al limite del lotto minimo, fatti in un caso e saltati nell'altro. Nessun conto ha avuto chiusure forzate.

## Le regole dell'EA

**Strategia B** (2% del conto su 1 ATR): compra all'apertura della giornata se alla chiusura precedente l'RSI(2) è sotto 15 e il prezzo sopra la media a 100 giorni. Vende all'apertura dopo che l'RSI ha superato 70.

**Zona di rumore** (4% del conto su 1 ATR): ogni 30 minuti, dalle 10:00 alle 15:30 di New York, compra se il prezzo è sopra la zona, vende allo scoperto se è sotto. La zona è 1,5 volte il movimento medio di quell'ora nelle ultime 14 sedute. Esce quando il prezzo rientra o alle 15:59. Non opera nei festivi e nelle sedute corte di New York.

**Rischio in % del conto:** si ricalcola a ogni trade sul conto del momento. "4% su 1 ATR" vuol dire che si perde il 4% se il prezzo va contro di un'escursione giornaliera media: **non è una perdita massima garantita**.

**Nessuno stop loss,** come nel backtest. Se il computer si spegne con una posizione aperta, nessuno la chiude. Per avere uno stop presso il broker imposta `StopEmergenzaZona = 2` (in ATR): in 22 anni non è mai scattato, quindi non costa niente. Per B lascia 0, oppure 10 come protezione estrema: uno stop a 5 ATR negli ultimi 5 anni costava poco (260,37 € invece di 272,16 €), ma nel 2004–2021 toglieva circa un terzo del guadagno di B ([PERDITE.md](PERDITE.md)).

## Prove fatte

Periodo 11/12/2021 – 10/12/2026, confronto trade per trade con il backtest (giorno, direzione, prezzo di entrata e di uscita).

| Prova | Risultato |
|---|---|
| Normale | 110 trade su 110 di B e 1.446 su 1.446 della zona di rumore identici |
| Riavvii continui dell'EA | identici, nessun doppione |
| Server con ora legale europea | identici |
| Terminale occupato due volte su tre | stessi trade, entrate e uscite al prezzo successivo. Una posizione chiusa la notte del 4/2/2026, perché mancavano i prezzi dopo le 15:40 |
| Ora del server impostata male | avviso sul grafico e nessun trade della zona di rumore |

L'EA fa 4 trade in più del backtest, tutti sul Nasdaq il 4/5/2022 e il 4/2/2026: in quei giorni nei dati mancano le candele prima delle 16:00 e il backtest non operava.

**Tester di MT4:** prova un solo simbolo alla volta, quindi i risultati saranno diversi da quelli del conto unico. Serve lo storico M5.

Per rifare le prove: `bash test_ea/esegui_zona.sh dati/ /tmp/ea_zona` (circa un minuto e mezzo). Confronto con le altre strategie: [ORB_CONTRO_B.md](ORB_CONTRO_B.md).
