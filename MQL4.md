# Expert Advisor MT4: RSI(2) + ORB, rischio fisso in % del conto, livello 4x

File: [`mql4/RSI2_ORB_4x.mq4`](mql4/RSI2_ORB_4x.mq4)

È la traduzione in MQL4 della configurazione che nei backtest ha dato il CAGR più alto senza far saltare il conto ([MASSIMIZZA_CAGR.md](MASSIMIZZA_CAGR.md)): da 50 € a 372 € dall'11/12/2023 al 10/12/2026, CAGR mediano +92,9% su 13 date di partenza, ma con cali fino al 71%.

> Non è una consulenza finanziaria: sono risultati passati di un backtest. L'EA non è stato compilato né provato su MetaTrader in questo ambiente. Prima di usarlo con soldi veri: compilalo, provalo nello Strategy Tester e poi per qualche settimana su un conto demo.

## Le regole

**RSI(2) mean reversion** (candele giornaliere, solo long):

- **Entra** all'apertura del giorno se alla chiusura di ieri l'RSI a 2 periodi (Wilder) è sotto 10 e il prezzo è sopra la media mobile a 200 giorni.
- **Esce** all'apertura del giorno se alla chiusura di ieri il prezzo è sopra la media mobile a 5 giorni.
- **Nessuno stop**, come nel backtest. Il parametro `StopEmergenzaATR` permette di aggiungerne uno (per esempio 3 ATR), ma cambia i risultati rispetto al backtest.
- **Dimensione:** il rischio è misurato su 1 ATR, cioè la media semplice dell'escursione giornaliera degli ultimi 20 giorni.
- **Ingressi saltati:** come nel backtest, se un ingresso viene saltato (per esempio per il lotto minimo) non si rientra finché il segnale non esce e rientra.

**Opening Range Breakout 30 minuti** (solo Nasdaq 100 e S&P 500):

- **Range:** massimo e minimo dalle 9:30 alle 10:00 di New York, calcolati dalle candele a 5 minuti.
- **Ordini:** dalle 10:00 un buy stop sul massimo e un sell stop sul minimo. Quando uno scatta, l'altro viene cancellato.
- **Stop:** sul lato opposto del range.
- **Uscita:** chiusura della posizione alle 15:59 di New York.
- **Frequenza:** un solo trade al giorno.
- **Dimensione:** il rischio è misurato sulla distanza fra ingresso e stop, cioè l'ampiezza del range.

**Rischio:** percentuale fissa del conto del momento (equity) a ogni trade, quindi il rischio in euro cresce e cala con il conto.

| Strategia | Rischio a livello 1x (prudente) | Rischio a livello 4x (impostato) |
|---|---|---|
| RSI(2) | 0,905% del conto a trade | **3,62%** |
| ORB | 0,394% del conto a trade | **1,57%** |

Come nel backtest:
- **Lotto minimo:** se la dimensione calcolata è sotto il lotto minimo, il lotto minimo si usa solo se rischia al massimo 3 volte il previsto, altrimenti il trade si salta.
- **Margine:** se il margine libero non basta, la posizione viene ridotta.

## Su quali grafici attaccarlo

La selezione walk-forward valida **dall'11/12/2026 al 10/06/2027**:

| Strumento | Nomi tipici sui broker | RSI(2) | ORB |
|---|---|---|---|
| S&P 500 | US500, SPX500, US500Cash | sì | sì |
| Nasdaq 100 | NAS100, USTEC, US100 | sì | sì |
| Dow Jones | US30, DJ30, WS30 | sì | no |
| DAX | DE30, DE40, GER40 | sì | no |
| Nikkei | JP225, JPN225 | sì | no |

Attacca l'EA a un grafico di ciascuno dei 5 strumenti; il timeframe del grafico non conta. Sui grafici di Dow Jones, DAX e Nikkei imposta `AttivaORB = false`.

Ogni grafico gestisce solo il proprio strumento, ma tutti usano lo stesso conto: con il conto pieno di posizioni il margine può limitare i nuovi trade, come nel backtest.

## Impostazioni da controllare

1. **`OffsetServerNY`** (predefinito 7): ore di differenza fra l'ora del server del broker e New York.
   - **Broker GMT+2 d'inverno / GMT+3 d'estate:** è il caso più comune, il valore è 7.
   - **Come verificarlo:** la candela a 5 minuti delle 9:30 di New York deve essere quella dell'apertura di Wall Street, quella con il volume che sale di colpo.
   - **Settimane di marzo e novembre:** in alcune di queste settimane Europa e USA cambiano l'ora in date diverse, e può servire 6 invece di 7.
2. **Candele giornaliere:** devono chiudere alle 17:00 di New York, come quelle usate nel backtest. È così sui broker GMT+2/GMT+3. Con un broker GMT+0 le chiusure giornaliere sono diverse e i segnali RSI(2) possono cambiare.
3. **Storico:**
   - servono almeno 260 candele giornaliere su ogni strumento, per la media a 200;
   - servono le candele a 5 minuti del giorno su Nasdaq e S&P 500 (menu *Strumenti → Archivio storico*, oppure apri il grafico M5).
4. **Lotti minimi:** con 50 € serve un broker che permetta lotti molto piccoli sugli indici, come nei backtest (micro-lotti). Con lotti minimi più grandi molti trade vengono saltati o rischiano più del previsto.
5. **Trading automatico:** attiva il pulsante *AutoTrading* e, nelle proprietà dell'EA, *Consenti trading automatico*.

## Ogni 6 mesi

La selezione di strumenti e rischi va rifatta ogni 6 mesi con i dati aggiornati: la prossima volta l'**11/06/2027**. Dopo quella data l'EA continua a funzionare, ma mostra un avviso sul grafico.

Per aggiornarla:
1. Rifai la selezione con `scripts/ottimizza.py`, nella modalità "walk-forward, parametri fissi".
2. Aggiorna gli strumenti su cui è attaccato l'EA e gli input `RischioRSI2Base` e `RischioORBBase` (colonna `rischio_prudente` × 100).
3. Aggiorna `ScadenzaSelezione`.

## Differenze rispetto al backtest

- **Costi:** il backtest ha usato spread, slippage e swap tipici. Sul tuo broker saranno diversi.
- **Apertura giornaliera:** all'apertura della candela giornaliera lo spread può essere largo. Con `MinutiDopoApertura` puoi aspettare qualche minuto prima di agire.
- **Barre ambigue nell'ORB:** nel backtest i giorni in cui la stessa candela a 5 minuti toccava sia il massimo sia il minimo del range venivano saltati. Dal vivo vale l'ordine che scatta per primo.
- **Chiusura forzata:** la gestisce il broker con le sue regole (ESMA: 50% del margine).

## Installazione

1. In MetaTrader 4: *File → Apri cartella dati*, poi copia `RSI2_ORB_4x.mq4` in `MQL4/Experts`.
2. Apri MetaEditor, apri il file e premi **F7** per compilarlo. Se compaiono errori, mandameli.
3. Riavvia MT4 o aggiorna il Navigatore, poi trascina l'EA sui grafici.
4. **Strategy Tester:** prova uno strumento alla volta, modello *Ogni tick*, grafico M5. Il tester non condivide il conto fra più strumenti, quindi i risultati saranno diversi dal backtest del portafoglio.
