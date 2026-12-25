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
- **Con il lotto minimo più comune, 0,1 contratti, 50 € non bastano:** in 3 anni l'EA apre solo 8 trade di B invece di 76 e il risultato dipende dal caso: 129,75 € con l'uscita sul prezzo medio, 43,12 € senza. Per fare tutti i trade servono circa 1.400 €.

## Metriche dell'EA nell'emulatore

Costi inclusi, fino al 10/12/2026.

| Metrica | 50 €, 5 anni | 50 €, 3 anni | 50 €, ultimo anno | 1.000 €, lotto 0,1, 3 anni | 1.000 €, lotto 0,1, ultimo anno |
|---|---|---|---|---|---|
| Capitale finale (€) | 284,20 € | 193,90 € | 77,66 € | 2.882 € | 1.543 € |
| Rendimento annuo composto (CAGR) | 42% | 57% | 55% | 42% | 54% |
| Max drawdown | −23% | −26% | −19% | −23% | −16% |
| Profit factor | 1,32 | 1,40 | 1,42 | 1,32 | 1,48 |
| Sharpe | 1,24 | 1,37 | 1,21 | 1,24 | 1,29 |
| Trade | 1559 | 932 | 293 | 932 | 308 |
| Win rate | 43% | 42% | 39% | 42% | 40% |
| Vincita media (€) | 1,43 € | 1,27 € | 0,82 € | 19,60 € | 13,79 € |
| Perdita media (€) | −0,82 € | −0,66 € | −0,37 € | −10,85 € | −6,12 € |
| Trade migliore (€) | 23,46 € | 13,80 € | 6,92 € | 234,62 € | 102,01 € |
| Trade peggiore (€) | −20,35 € | −17,46 € | −1,78 € | −203,54 € | −76,43 € |
| Mesi positivi | 66% | 65% | 54% | 65% | 54% |
| Mese peggiore | −11% | −13% | −10% | −11% | −3% |
| Guadagno di B | 131,83 € (109 trade) | 89,50 € (76 trade) | 9,46 € (15 trade) | 1.213 € (76 trade) | 370,24 € (24 trade) |
| Guadagno della zona di rumore | 102,38 € (1450 trade) | 54,40 € (856 trade) | 18,20 € (278 trade) | 669,27 € (856 trade) | 172,68 € (284 trade) |
| Backtest Python, stesso conto | 315,78 € | 193,29 € | 76,50 € | – | – |

**L'ultimo anno da 50 € va letto con cautela:** 77,66 € nell'EA e 76,50 € nel backtest. La differenza viene da pochi trade sul Nasdaq proprio al limite del lotto minimo, fatti in un caso e saltati nell'altro. Nessun conto ha avuto chiusure forzate.

**Sui 5 anni l'EA resta circa il 10% sotto il backtest** (284,20 € contro 315,78 €), e lo stesso con 10.000 €. I trade sono gli stessi: cambia soprattutto il costo. Qui lo spread è fisso in punti, nel backtest è una percentuale del prezzo, quindi nel 2022–2024, con gli indici più bassi, l'EA paga di più. Il resto viene da 4 trade in più (vedi *Prove fatte*). Il numero dell'EA è il più prudente dei due.

## Uscita sul prezzo medio: accesa o spenta

L'opzione `UscitaPrezzoMedio` è **accesa** in partenza. Stesso EA, stessi costi:

| Conto | Accesa | Calo | Spenta | Calo |
|---|---|---|---|---|
| 50 €, 5 anni | 284,20 € | −23% | 272,16 € | −24% |
| 50 €, 3 anni | 193,90 € | −26% | 176,45 € | −30% |
| 50 €, ultimo anno | 77,66 € | −19% | 78,42 € | −22% |
| 10.000 €, 5 anni | 63.909 € | −26% | 56.830 € | −27% |
| 10.000 €, ultimo anno | 13.699 € | −13% | 13.902 € | −15% |

In 5 anni cambia 67 uscite su 1.446 e il guadagno cresce di poco. **Nell'ultimo anno non ha aiutato.** È un miglioramento piccolo e non certo: vedi [TRAILING_STOP.md](TRAILING_STOP.md).

## Le regole dell'EA

**Strategia B** (2% del conto su 1 ATR): compra all'apertura della giornata se alla chiusura precedente l'RSI(2) è sotto 15 e il prezzo sopra la media a 100 giorni. Vende all'apertura dopo che l'RSI ha superato 70.

**Zona di rumore** (4% del conto su 1 ATR): ogni 30 minuti, dalle 10:00 alle 15:30 di New York, compra se il prezzo è sopra la zona, vende allo scoperto se è sotto. La zona è 1,5 volte il movimento medio di quell'ora nelle ultime 14 sedute. Esce quando il prezzo rientra o alle 15:59. Con `UscitaPrezzoMedio` esce, sempre ai controlli ogni 30 minuti, anche se il prezzo torna oltre il prezzo medio della giornata (media di (massimo + minimo + chiusura) / 3 delle candele a 5 minuti dalle 9:30), e poi non rientra finché il segnale non cambia. Non opera nei festivi e nelle sedute corte di New York.

**Rischio in % del conto:** si ricalcola a ogni trade sul conto del momento. "4% su 1 ATR" vuol dire che si perde il 4% se il prezzo va contro di un'escursione giornaliera media: **non è una perdita massima garantita**.

**Nessuno stop loss,** come nel backtest. Se il computer si spegne con una posizione aperta, nessuno la chiude. Per avere uno stop presso il broker imposta `StopEmergenzaZona = 2` (in ATR): in 22 anni non è mai scattato, quindi non costa niente. Per B lascia 0, oppure 10 come protezione estrema: uno stop a 5 ATR negli ultimi 5 anni costava poco (270,24 € invece di 284,20 €), ma nel 2004–2021 toglieva circa un terzo del guadagno di B ([PERDITE.md](PERDITE.md)).

## Prove fatte

Periodo 11/12/2021 – 10/12/2026, confronto trade per trade con il backtest (giorno, direzione, prezzo di entrata e di uscita).

| Prova | Risultato |
|---|---|
| Normale | 110 trade su 110 di B e 1.446 su 1.446 della zona di rumore identici |
| Uscita sul prezzo medio spenta | identici al backtest senza quell'uscita |
| Riavvii continui dell'EA | identici, nessun doppione |
| Server con ora legale europea | identici |
| Terminale occupato due volte su tre | stessi trade, entrate e uscite al prezzo successivo. Una posizione chiusa la notte del 4/2/2026, perché mancavano i prezzi dopo le 15:40 |
| Ora del server impostata male | avviso sul grafico e nessun trade della zona di rumore |

L'EA fa 4 trade in più del backtest, tutti sul Nasdaq il 4/5/2022 e il 4/2/2026: in quei giorni nei dati mancano le candele prima delle 16:00 e il backtest non operava.

**Tester di MT4:** prova un solo simbolo alla volta, quindi i risultati saranno diversi da quelli del conto unico. Serve lo storico M5.

Per rifare le prove: `bash test_ea/esegui_zona.sh dati/ /tmp/ea_zona` (circa un minuto). Confronto con le altre strategie: [ORB_CONTRO_B.md](ORB_CONTRO_B.md).
