# Expert Advisor MT4: RSI(2) + ORB, rischio fisso in % del conto, livello 4x

File: [`mql4/RSI2_ORB_4x.mq4`](mql4/RSI2_ORB_4x.mq4)

È la traduzione in MQL4 di RSI(2) + ORB a livello 4x, la configurazione con il CAGR più alto nei backtest sul 2023–2026 ([MASSIMIZZA_CAGR.md](MASSIMIZZA_CAGR.md)).

> **Usalo solo su conto demo.** Sulle finestre di 3 anni fra il 2004 e il 2023 questa configurazione ha perso soldi nel 59% dei casi, e nel 59% è scattata la chiusura forzata ([REVISIONE.md](REVISIONE.md)). Non è una consulenza finanziaria.

**Versione 2.00.** La logica è stata provata in un emulatore di MT4 (`test_ea/`) e riproduce i trade del backtest. **Non è ancora stato compilato in MetaEditor**, che qui non è disponibile. Se hai già installato la prima versione, sostituiscila: aveva difetti seri, elencati in [REVISIONE.md](REVISIONE.md).

**Configurazione più prudente:** per usare solo RSI(2) su S&P 500, Nasdaq e Dow con l'1% di rischio, carica `mql4/RSI2_3_indici_USA.set` nelle proprietà dell'EA. Prove e istruzioni sono in [PROVA_SOLIDA.md](PROVA_SOLIDA.md).

**Expert Advisor più recente:** `mql4/B_ZONA_RUMORE.mq4`, strategia B al 2% e zona di rumore al 4% su Nasdaq 100 e S&P 500. Dalla versione 1.10 ha l'uscita sul prezzo medio della giornata (`UscitaPrezzoMedio`). Istruzioni e metriche sono in [B_ZONA_RUMORE.md](B_ZONA_RUMORE.md).

**Secondo Expert Advisor:** `mql4/RSI2_TREND.mq4` usa RSI(2) su 11 indici, oro e rame, più un trend Donchian 55/20 su oro e rame. Istruzioni e metriche sono in [RSI2_TREND.md](RSI2_TREND.md).

## Le regole

**RSI(2) mean reversion** (candele giornaliere, solo long):

- **Entra** all'apertura del giorno se alla chiusura di ieri l'RSI a 2 periodi (Wilder) è sotto 10 e il prezzo è sopra la media mobile a 200 giorni.
- **Esce** all'apertura del giorno se alla chiusura di ieri il prezzo è sopra la media mobile a 5 giorni.
- **Nessuno stop**, come nel backtest. Il parametro `StopEmergenzaATR` permette di aggiungerne uno (per esempio 3 ATR), ma cambia i risultati rispetto al backtest.
- **Dimensione:** il rischio è misurato su 1 ATR, cioè la media semplice dell'escursione giornaliera degli ultimi 20 giorni.
- **Ingressi saltati:** come nel backtest, se un ingresso viene saltato (per esempio per il lotto minimo) non si rientra finché il segnale non esce e rientra.

**Opening Range Breakout 30 minuti** (solo Nasdaq 100):

- **Range:** massimo e minimo dalle 9:30 alle 10:00 di New York, calcolati dalle candele a 5 minuti.
- **Ordini:** dalle 10:00 un buy stop sul massimo e un sell stop sul minimo. Quando uno scatta, l'altro viene cancellato.
- **Stop:** sul lato opposto del range.
- **Uscita:** chiusura della posizione alle 15:59 di New York.
- **Frequenza:** un solo trade al giorno. Se l'EA parte quando il range è già stato rotto, quel giorno non entra.
- **Festivi USA e sedute corte:** non opera, perché il CFD chiude prima delle 16:00 e la posizione resterebbe aperta.
- **Dimensione:** il rischio è misurato sulla distanza fra ingresso e stop, cioè l'ampiezza del range.

**Rischio:** percentuale fissa del conto del momento (equity) a ogni trade, quindi il rischio in euro cresce e cala con il conto.

| Strategia | Rischio a livello 1x (prudente) | Rischio a livello 4x (impostato) |
|---|---|---|
| RSI(2) | 0,905% del conto a trade | **3,62%** |
| ORB | 0,784% del conto a trade | **3,14%** |

Il rischio dell'ORB è raddoppiato rispetto alla prima versione perché ora lavora su uno strumento invece di due: il rischio totale della strategia è lo stesso.

Come nel backtest:
- **Lotto minimo:** se la dimensione calcolata è sotto il lotto minimo, il lotto minimo si usa solo se rischia al massimo 3 volte il previsto, altrimenti il trade si salta.
- **Margine:** se il margine libero non basta, la posizione viene ridotta.

## Su quali grafici attaccarlo

La selezione walk-forward valida **dall'11/12/2026 al 10/06/2027**:

| Strumento | Nomi tipici sui broker | RSI(2) | ORB |
|---|---|---|---|
| S&P 500 | US500, SPX500, US500Cash | sì | no |
| Nasdaq 100 | NAS100, USTEC, US100 | sì | sì |
| Dow Jones | US30, DJ30, WS30 | sì | no |
| DAX | DE30, DE40, GER40 | sì | no |
| Nikkei | JP225, JPN225 | sì | no |

Attacca l'EA, con le stesse impostazioni, a un grafico di ciascuno dei 5 strumenti; il timeframe non conta. L'ORB parte da solo soltanto se il nome del simbolo contiene una delle sigle in `SimboliORB` (`NAS100,US100,USTEC,NDX,NAS`). Se il tuo broker chiama il Nasdaq in un altro modo, aggiungi il suo nome.

Ogni grafico gestisce solo il proprio strumento, ma tutti usano lo stesso conto: con il conto pieno di posizioni il margine può limitare i nuovi trade, come nel backtest.

## Impostazioni da controllare

1. **`OffsetServerNY`** (predefinito 7): ore di differenza fra l'ora del server del broker e New York.
   - **Broker GMT+2 d'inverno / GMT+3 d'estate:** è il caso più comune, il valore è 7.
   - **Come verificarlo:** la candela a 5 minuti delle 9:30 di New York deve essere quella dell'apertura di Wall Street, quella con il volume che sale di colpo.
   - **Controllo automatico:** se il valore non torna con l'orologio del PC, sul grafico compare un avviso.
   - **Ora legale:** se il server cambia l'ora con l'Europa e non con gli USA, imposta `ServerOraLegaleUE = true`. L'EA corregge da solo le settimane di marzo e fra ottobre e novembre in cui le date sono diverse.
2. **Candele giornaliere:** devono chiudere alle 17:00 di New York, come quelle usate nel backtest. È così sui broker GMT+2/GMT+3. Con un broker GMT+0 le chiusure giornaliere sono diverse e i segnali RSI(2) possono cambiare.
3. **Storico:**
   - servono almeno 260 candele giornaliere su ogni strumento, per la media a 200;
   - servono le candele a 5 minuti del giorno sul Nasdaq, e su tutti gli strumenti per riconoscere l'ora di apertura (menu *Strumenti → Archivio storico*, oppure apri il grafico M5).
4. **Lotti minimi:** con 50 € serve un broker che permetta lotti molto piccoli sugli indici, come nei backtest (micro-lotti). Con lotti minimi più grandi molti trade vengono saltati o rischiano più del previsto.
5. **Trading automatico:** attiva il pulsante *AutoTrading* e, nelle proprietà dell'EA, *Consenti trading automatico*.

## Ogni 6 mesi

La selezione di strumenti e rischi va rifatta ogni 6 mesi con i dati aggiornati: la prossima volta l'**11/06/2027**. Dopo quella data l'EA continua a funzionare, ma mostra un avviso sul grafico.

Per aggiornarla:
1. Scarica i dati nuovi: `python scripts/download_data.py dati/`.
2. Calcola le scelte: `python scripts/prossime_scelte.py dati/ 2027-06-11`. Lo script stampa gli strumenti e i valori di `RischioRSI2Base`, `RischioORBBase` e `ScadenzaSelezione` da copiare nell'EA.
3. Attacca l'EA solo agli strumenti indicati e, se cambiano quelli dell'ORB, aggiorna `SimboliORB`.

## Differenze rispetto al backtest

- **Costi:** il backtest ha usato spread, slippage e swap tipici. Sul tuo broker saranno diversi.
- **Apertura giornaliera:** all'apertura della candela giornaliera lo spread può essere largo. Con `MinutiDopoApertura` puoi aspettare qualche minuto prima di agire.
- **Prezzo di attivazione:** dal vivo un buy stop scatta sul prezzo ask e un sell stop sul bid, quindi con uno spread largo l'ORB entra un po' prima che nel backtest.
- **Rottura inseguita:** se il terminale era occupato e il prezzo è già oltre il range di più di metà della sua ampiezza (`MaxInseguimento`), l'EA rinuncia al trade.
- **Chiusura forzata:** la gestisce il broker con le sue regole (ESMA: 50% del margine).

## Installazione

1. In MetaTrader 4: *File → Apri cartella dati*, poi copia `RSI2_ORB_4x.mq4` in `MQL4/Experts`.
2. Apri MetaEditor, apri il file e premi **F7** per compilarlo. Se compaiono errori, mandameli.
3. Riavvia MT4 o aggiorna il Navigatore, poi trascina l'EA sui grafici.
4. **Strategy Tester:** prova uno strumento alla volta, modello *Ogni tick*, grafico M5. Il tester non condivide il conto fra più strumenti, quindi i risultati saranno diversi dal backtest del portafoglio.
