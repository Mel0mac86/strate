# strate

Backtest di strategie di trading CFD su prezzi OANDA reali, con costi reali (spread, slippage, swap overnight).

## Da leggere per primo: [REVISIONE.md](REVISIONE.md)

Le strategie qui sotto hanno guadagnato molto fra dicembre 2023 e dicembre 2026, ma **sul 2004–2023 non reggono**. La configurazione più redditizia (RSI(2) + ORB a 4x) ha perso soldi nel 59% delle finestre di 3 anni. Quella configurazione non va usata con soldi veri.

**Strategie in guadagno su entrambi i periodi: [STRATEGIE_ROBUSTE.md](STRATEGIE_ROBUSTE.md)**: le poche, su 148 provate, che hanno guadagnato negli ultimi 3 anni e nel 2004–2023.

**RSI(2) su tutti i CFD: [RSI2_TUTTI_CFD.md](RSI2_TUTTI_CFD.md)**: la stessa strategia su 17 indici, 5 metalli e 4 crypto, da soli e in portafoglio.

**Ultimo anno con 50 €: [RSI2_ULTIMO_ANNO.md](RSI2_ULTIMO_ANNO.md)**: metriche complete dei 16 CFD in guadagno negli ultimi 3 anni, ognuno con il suo conto e tutti insieme.

**Un conto solo: [CONTO_UNICO.md](CONTO_UNICO.md)**: gli 11 CFD in guadagno nell'ultimo anno sullo stesso conto da 50 €, a 5 livelli di rischio, con il confronto senza il senno di poi.

**Conto unico con anti-martingala: [CONTO_UNICO_ANTI_MARTINGALA.md](CONTO_UNICO_ANTI_MARTINGALA.md)**: 5 regole che cambiano il rischio dopo vincite e perdite, anche a parità di rischio.

**La più redditizia in un anno: [MASSIMO_ANNUO.md](MASSIMO_ANNUO.md)**: 81 configurazioni sull'ultimo anno, poi la vincitrice provata su 21 anni separati.

**Tutti gli anni: [TUTTI_GLI_ANNI.md](TUTTI_GLI_ANNI.md)**: metriche totali e anno per anno dal 2003 al 2026 della configurazione più redditizia e della più solida.

**Prova della strategia più solida: [PROVA_SOLIDA.md](PROVA_SOLIDA.md)**: costi, partenze, parametri, ingressi a caso, leva, capitale minimo ed Expert Advisor in emulatore, con le istruzioni per la demo.

**Solo indici e metalli in guadagno: [INDICI_METALLI.md](INDICI_METALLI.md)**: RSI(2) su 11 indici, oro e rame con 50 €, metriche complete, 23 anni e confronto con le altre strategie.

**RSI(2) + trend su oro e rame: [RSI2_TREND.md](RSI2_TREND.md)**: Expert Advisor `mql4/RSI2_TREND.mq4` per 11 indici, oro e rame, metriche degli ultimi 3 anni con 50 € e prova nell'emulatore.

**La stessa prova con 100 €: [RSI2_TREND_100.md](RSI2_TREND_100.md)**: con e senza trend, a confronto con 50 €.

**Profit factor più alto degli ultimi 5 anni: [PROFIT_FACTOR.md](PROFIT_FACTOR.md)**: 71 varianti su 31 CFD, regole della vincente, conto da 50 € e quanto fidarsi del numero.

**Metriche complete della strategia B: [METRICHE_B.md](METRICHE_B.md)**: RSI(2) su Nasdaq e S&P 500, 50 €, anno per anno fino a 22 anni.

**Più guadagno con il profit factor più alto: [PF_E_GUADAGNO.md](PF_E_GUADAGNO.md)**: 254 combinazioni a 8 livelli di rischio su un conto da 50 €, con controllo su 22 anni.

**Strategia B al 4% con antimartingala: [B_ANTIMARTINGALA.md](B_ANTIMARTINGALA.md)**: 6 varianti contro il rischio fisso, fino a 22 anni.

**Strategia B al 4% con martingala: [B_MARTINGALA.md](B_MARTINGALA.md)**: 6 varianti e prova su 205 periodi di 5 anni dal 2004.

**Strategia B con rischio che cresce col conto: [B_RISCHIO_CRESCENTE.md](B_RISCHIO_CRESCENTE.md)**: scalini da 100 € e 200 €, prova su 205 periodi di 5 anni.

**Più guadagno negli ultimi 2 anni: [DUE_ANNI.md](DUE_ANNI.md)**: 844 combinazioni a 4 livelli di rischio, con controllo su altri periodi e sull'ordine dei trade.

**ORB contro strategia B: [ORB_CONTRO_B.md](ORB_CONTRO_B.md)**: ORB classica, 588 varianti scelte sul 2004-2021 e verificate sugli ultimi 5 anni, zona di rumore, conti da soli e insieme a B.

**Trade in perdita: [PERDITE.md](PERDITE.md)**: da dove vengono le perdite di B 2% + zona di rumore 4%, filtri e uscite diverse scelti sul 2004-2021 e verificati sugli ultimi 5 anni.

**Trailing stop: [TRAILING_STOP.md](TRAILING_STOP.md)**: 83 trailing diversi su B 2% + zona di rumore 4%, l'uscita sul prezzo medio della giornata e il conto da 50 €.

**Le 5 idee di Grok: [IDEE_GROK.md](IDEE_GROK.md)**: rischio per ora, filtro di volatilità, isteresi, conferma dell'altro indice e uscita in due stadi, provate su B 2% + zona di rumore 4%.

**Expert Advisor MT4, strategia B 2% + zona di rumore 4%: [B_ZONA_RUMORE.md](B_ZONA_RUMORE.md)** (`mql4/B_ZONA_RUMORE.mq4`): installazione, capitale minimo, metriche e prove.

**Expert Advisor MT4: [MQL4.md](MQL4.md)**: RSI(2) + ORB con rischio fisso in % del conto al livello 4x (`mql4/RSI2_ORB_4x.mq4`), solo per conto demo.

## Report sul periodo 2023–2026

Superati dalla revisione, restano come documentazione di quello che è stato provato.

**Risultati: [STRATEGIE.md](STRATEGIE.md)**: le 4 strategie che hanno reso di più fra dicembre 2023 e dicembre 2026.

**Conto da 50 €: [CONTO_50_EURO.md](CONTO_50_EURO.md)**: le stesse strategie da sole, unite e in più varianti, con lotti minimi, margine ESMA e chiusura forzata.

**Metriche: [METRICHE.md](METRICHE.md)**: win rate, profit factor, Sharpe, Sortino, drawdown, expectancy, costi e rendimenti mese per mese.

**Ottimizzazione: [OTTIMIZZAZIONE.md](OTTIMIZZAZIONE.md)**: walk-forward senza guardare il futuro, 60 configurazioni sul conto da 50 €, la configurazione consigliata e gli strumenti per i prossimi 6 mesi.

**Anti-martingala: [ANTI_MARTINGALA.md](ANTI_MARTINGALA.md)**: 8 regole per aumentare o ridurre la posizione dopo vincite e perdite, provate sul conto da 50 €.

**Martingala: [MARTINGALA.md](MARTINGALA.md)**: 5 regole per aumentare la posizione dopo le perdite, sul conto da 50 € e con 5.000 ordini casuali dei trade.

**Tabella delle metriche: [TABELLA_METRICHE.md](TABELLA_METRICHE.md)**: tutte le 14 regole di gestione del rischio con le stesse metriche, anche in Excel (`risultati/tabella_metriche.xlsx`).

**Massimizzare il CAGR: [MASSIMIZZA_CAGR.md](MASSIMIZZA_CAGR.md)**: 25 varianti fra livello di rischio, pesi, rischio a gradini e volatilità obiettivo, con un bootstrap da 5.000 scenari.

**Aprire ogni operazione due volte: [DOPPIA_POSIZIONE.md](DOPPIA_POSIZIONE.md)**: 15 varianti al livello del CAGR massimo (4x): due posizioni uguali, uscita divisa, piramide e media.

**Unire più strategie: [COMBINAZIONI.md](COMBINAZIONI.md)**: tutte le 15 combinazioni di RSI(2), ORB, Trend e Momentum, ognuna a 6 livelli di rischio.

**Rischio che cambia con il conto: [RISCHIO_CRESCENTE.md](RISCHIO_CRESCENTE.md)**: percentuale di rischio che sale (o scende) quando il conto supera 100, 200 e 400 €, sul conto da 50 € e in 5.000 scenari.

**Rischio fisso del 10% dopo una soglia: [SOGLIA_RISCHIO_FISSO.md](SOGLIA_RISCHIO_FISSO.md)**: regola normale a 4x fino a 100, 150, 250 o 500 €, poi 10% a trade (del conto o fisso in euro), con 5% e 2% per confronto.

**Da 50 € a 100 €, poi capitale di rischio del 10%: [DETTAGLIO_SOGLIA_10.md](DETTAGLIO_SOGLIA_10.md)**: tre letture del 10% (del conto a trade, 10 € fissi, 10% come margine), passo per passo e da 14 date di partenza.

## Cartelle

- `scripts/`: download dei dati, motore di backtest, verifica storica, test e report
- `test_ea/`: emulatore di MT4 che fa girare l'Expert Advisor e lo confronta con il backtest
- `mql4/`: l'Expert Advisor
- `risultati/`: tabelle generate dagli script; in `risultati/corretti/` quelle rifatte dopo la correzione dell'ORB
