# Le 4 strategie CFD che hanno reso di più negli ultimi 3 anni, al netto dei costi reali

<!-- avviso-revisione -->
> **Avviso (dicembre 2026):** questo report è superato da [REVISIONE.md](REVISIONE.md). I risultati valgono solo per il 2023–2026, il periodo su cui le strategie sono state scelte: sul 2004–2023 non reggono. I numeri che includono l'ORB sono inoltre troppo ottimisti (quelli corretti sono in `risultati/corretti/`). **Da non usare per operare con soldi veri.**
<!-- /avviso-revisione -->

**Periodo testato:** 11/12/2023 – 10/12/2026 (3 anni)
**Dati:** prezzi storici OANDA, cioè le quotazioni reali di un broker CFD: barre giornaliere dal 2020 e barre a 5 minuti dal 2023
**Costi inclusi:** spread, slippage e swap overnight a tassi reali (Fed, BCE, BoE, BoJ, RBA, notte per notte)

> Non è una consulenza finanziaria. È un backtest: i risultati passati non garantiscono quelli futuri.
> Fra il 74% e l'89% dei conti retail perde denaro con i CFD.

---

## Come sono state scelte

1. Ho testato **15 strategie classiche** con i parametri "da manuale", fissati prima del test e senza ottimizzarli, su **14 CFD**: S&P 500, Nasdaq 100, Dow Jones, DAX, FTSE 100, Nikkei 225, oro, argento, petrolio WTI, EUR/USD, GBP/USD, USD/JPY, AUD/USD e Bitcoin.
2. Tutte sono confrontate **a parità di rischio**, con volatilità annua del 15%, più o meno come un ETF azionario. A parità di rischio, la strategia che guadagna di più è anche quella con il rapporto rendimento/rischio migliore.
3. Una strategia entra fra le 4 solo se supera due controlli:
   - **resta in guadagno variando i parametri**: se funziona con un solo valore esatto, è fortuna;
   - si comporta in modo coerente nei **3 anni precedenti (2021–2023)**, che non sono stati usati per sceglierla.

Ogni segnale è calcolato sulla chiusura ed eseguito all'apertura successiva, quindi non sfrutta informazioni future. Gli ordini stop e i breakout pagano 1,5 volte il costo normale. Se una barra apre oltre il livello (gap), il fill avviene all'apertura della barra e non al livello.

## Risultato: 10.000 € iniziali, rischio uguale per tutte (volatilità 15% annua)

| # | Strategia | Mercati | Capitale finale | Guadagno netto | Prima dei costi | Rend. annuo | Max drawdown | Sharpe | Trade |
|---|---|---|---|---|---|---|---|---|---|
| 1 | **RSI(2) mean reversion** | 6 indici | **15.431 €** | **+5.431 €** | +7.446 € | 15,6% | −17,3% | 1,01 | 189 |
| 2 | **Opening Range Breakout 30 min** | Nasdaq 100 | **14.734 €** | **+4.734 €** | +7.207 € | 13,8% | −17,1% | 0,91 | 738 |
| 3 | **Trend following Donchian 55/20** | Oro + argento | **13.761 €** | **+3.761 €** | +4.715 € | 11,2% | −22,4% | 0,77 | 11 |
| 4 | **Momentum 12 mesi (solo long)** | 14 CFD | **12.029 €** | **+2.029 €** | +4.908 € | 6,4% | −17,8% | 0,47 | 25 |
| – | *Riferimento: comprare e tenere i 14 CFD* | 14 CFD | 11.700 € | +1.700 € | | 5,4% | −20,2% | 0,41 | |

### Quanto hanno pesato i costi (su 10.000 €)

| Strategia | Spread + slippage | Swap overnight | Totale costi |
|---|---|---|---|
| RSI(2) indici | −247 € | −1.768 € | −2.015 € (27% del lordo) |
| ORB Nasdaq | −2.474 € | 0 € | −2.474 € (34% del lordo) |
| Trend oro/argento | −23 € | −931 € | −954 € (20% del lordo) |
| Momentum 12 mesi | −12 € | −2.866 € | −2.878 € (59% del lordo) |

**Lezione chiave:** nei CFD lo swap overnight costa molto di più dello spread. Chi tiene posizioni per settimane paga circa il tasso benchmark più il 3% annuo, cioè **6–8% l'anno sul nozionale**. Per questo le strategie "compra e tieni" rendono molto meno sui CFD che sugli ETF. Le strategie intraday non pagano swap, ma pagano molto spread.

### Rendimento anno per anno (a volatilità 15%)

| Strategia | 2024 | 2025 | 2026 (al 10/12) |
|---|---|---|---|
| RSI(2) indici | +15,8% | +8,8% | +22,5% |
| ORB Nasdaq | +34,7% | +13,3% | −5,6% |
| Trend oro/argento | +3,0% | +29,7% | +1,4% |
| Momentum 12 mesi | +7,2% | +18,7% | −7,0% |

---

## Strategia 1: RSI(2) mean reversion sugli indici (metodo Connors)

**Idea:** in un indice in tendenza rialzista, i ribassi bruschi di 1–3 giorni tendono a rientrare. Si compra la paura di breve periodo e si esce al primo rimbalzo.

**Mercati:** S&P 500, Nasdaq 100, Dow Jones, DAX, FTSE 100, Nikkei 225. Il grosso del guadagno è venuto da S&P 500 (+1.915 €) e Nikkei (+1.406 €). Il FTSE è finito in leggera perdita (−71 €).

**Regole (grafico giornaliero):**
- **Entrata LONG** quando, in chiusura, valgono entrambe:
  - RSI a 2 periodi sotto 10;
  - prezzo sopra la media mobile semplice a 200 giorni, cioè il trend di fondo è rialzista.
  Si entra all'apertura del giorno dopo.
- **Uscita:** quando la chiusura supera la media mobile a 5 giorni; si esce all'apertura successiva.
- **Short:** mai. **Stop loss:** nessuno nella versione testata (vedi rischi).
- **Dimensione:** 0,75% del capitale per ogni ATR(20) di movimento. Esempio con 10.000 € sull'S&P 500 con ATR di 80 punti: 75 € / 80 = circa 0,9 € a punto.

**Statistiche:** 73% di trade vincenti, profit factor 2,15, durata media di pochi giorni. Leva media 1,3x, massima 4x (limite ESMA per gli indici: 20x).

**Robustezza:** ho provato 15 combinazioni (soglia RSI 5/10/15/20/25, uscita sulla media a 3/5/10). Lo Sharpe resta fra 0,86 e 1,33 in tutte, ed è positivo anche nel 2021–2023. È la strategia più solida del test.

**Rischi:** senza stop, un crollo improvviso tipo marzo 2020 fa male. Funziona finché gli indici restano sopra la media a 200, perché il filtro spegne la strategia nei mercati ribassisti. Lo swap pesa: −1.768 € su 3 anni.

```json
{"strategy_id": "RSI2-IDX", "timeframe": "D1", "symbols": ["US500","NAS100","US30","GER40","UK100","JP225"],
 "entry": {"rsi_period": 2, "rsi_below": 10, "trend_filter_sma": 200, "side": "long_only", "fill": "next_open"},
 "exit": {"close_above_sma": 5, "fill": "next_open"},
 "risk": {"equity_pct_per_atr20": 0.75, "max_positions": 6}}
```

## Strategia 2: Opening Range Breakout 30 minuti sul Nasdaq 100

**Idea:** i primi 30 minuti dopo l'apertura di Wall Street concentrano gli ordini istituzionali. La rottura di quel range tende a proseguire fino a sera.

**Regole (grafico a 5 minuti, ora di New York):**
- Segna il **massimo e il minimo fra 09:30 e 10:00**: questo è l'opening range (OR).
- Dalle 10:00 metti un **buy stop sul massimo dell'OR** e un **sell stop sul minimo**. Il primo che scatta è il trade del giorno; l'altro va cancellato. Se una barra da 5 minuti tocca entrambi i lati, salta la giornata.
- **Stop loss:** il lato opposto del range.
- **Uscita:** alle **16:00 di New York** (in Italia 22:00, ma 21:00 nelle settimane in cui l'ora legale USA e quella europea non coincidono). La posizione non resta mai aperta di notte, quindi non paga swap.
- **Dimensione:** rischio di **0,8% del capitale** fra entrata e stop. Esempio: con 10.000 € e un range di 120 punti, 80 € / 120 = circa 0,67 € a punto.

**Statistiche:** 738 trade, il 47% vincenti. Si guadagna perché i vincenti valgono più dei perdenti (profit factor 1,17). Leva media 1,5x, massima 4,5x.

**Robustezza:** sul Nasdaq il risultato resta positivo con range di 15, 20, 30, 45 e 60 minuti, ed era positivo anche nel 2023. Sull'S&P 500 e sul Dow funziona molto peggio: il vantaggio è specifico del Nasdaq.

**Rischi:** il margine sui costi è sottile. Lo spread si è mangiato un terzo del lordo, quindi con uno spread di 2,5 punti invece di 1,5 la strategia rende poco. Serve un broker con spread stretto sul Nasdaq. Il 2026 è in perdita (−5,6%).

```json
{"strategy_id": "ORB30-NAS", "timeframe": "M5", "symbol": "NAS100", "timezone": "America/New_York",
 "opening_range": {"start": "09:30", "minutes": 30},
 "entry": {"type": "stop_orders_both_sides", "one_trade_per_day": true, "skip_if_both_sides_same_bar": true},
 "exit": {"stop_loss": "opposite_side_of_range", "time_exit": "16:00"},
 "risk": {"equity_pct_per_trade": 0.8}}
```

## Strategia 3: Trend following Donchian 55/20 su oro e argento

**Idea:** il classico sistema "Turtle". Si compra la rottura del massimo a 55 giorni e si resta dentro finché il trend non si rompe. Nel triennio i metalli preziosi hanno avuto un trend enorme.

**Regole (grafico giornaliero, solo long):**
- **Entrata:** chiusura sopra il **massimo degli ultimi 55 giorni**; si entra all'apertura successiva.
- **Uscita:** chiusura sotto il **minimo degli ultimi 20 giorni**; si esce all'apertura successiva.
- **Dimensione:** 0,4% del capitale per ogni ATR(20) per strumento. Esempio: con 10.000 € e un ATR dell'oro di 60 $, 41 € / 60 = circa 0,7 once. Leva bassa, massimo 0,6x.

**Statistiche:** solo 11 trade in 3 anni, il 64% vincenti, profit factor 6,9. Oro +2.136 €, argento +1.496 €.

**Robustezza (attenzione):** negli ultimi 3 anni funziona con ogni parametro provato (20/10, 40/20, 55/20, 100/50: Sharpe fra 0,53 e 0,76). Però **nel 2021–2023 perdeva con tutti i parametri**. Il risultato dipende dal mercato rialzista dei metalli, non da un vantaggio permanente. Inoltre 11 trade sono statisticamente pochi.

```json
{"strategy_id": "DONCH-METALS", "timeframe": "D1", "symbols": ["XAUUSD","XAGUSD"],
 "entry": {"close_above_highest_high": 55, "side": "long_only", "fill": "next_open"},
 "exit": {"close_below_lowest_low": 20, "fill": "next_open"},
 "risk": {"equity_pct_per_atr20": 0.41}}
```

## Strategia 4: Momentum 12 mesi multi-asset (solo long)

**Idea:** il "time-series momentum" studiato da AQR (Moskowitz, Ooi, Pedersen, 2012). Si tiene comprato ogni mercato che è salito negli ultimi 12 mesi e si esce da quelli che sono scesi.

**Regole (una volta al mese):**
- L'ultimo giorno di borsa del mese, per ognuno dei 14 CFD: se il prezzo è **sopra quello di 12 mesi fa** si tiene una posizione long, altrimenti si sta fuori.
- **Dimensione:** volatilità uguale per ogni mercato. In totale la leva media è circa 1x il capitale, la massima 1,5x.

**Statistiche:** 25 cambi di posizione in 3 anni. Hanno guadagnato oro, indici e Bitcoin; hanno perso EUR/USD e GBP/USD.

**Robustezza:** positivo con 3, 6, 9 e 12 mesi negli ultimi 3 anni, e positivo anche nel 2021–2023 con 12 mesi.

**Limite onesto:** batte il semplice "compra e tieni" di poco (+2.029 € contro +1.700 €), con un drawdown un po' più basso. Lo swap si è mangiato il 59% del lordo. **Con questa strategia conviene usare ETF e non CFD.**

```json
{"strategy_id": "TSMOM12-LONG", "timeframe": "D1", "rebalance": "month_end",
 "symbols": ["US500","NAS100","US30","GER40","UK100","JP225","XAUUSD","XAGUSD","WTI","EURUSD","GBPUSD","USDJPY","AUDUSD","BTCUSD"],
 "entry": {"lookback_days": 252, "rule": "long_if_return_positive_else_flat"},
 "risk": {"equal_volatility_per_market": true, "portfolio_vol_target": 0.15}}
```

---

## Le strategie che hanno PERSO soldi (dopo i costi)

Questi risultati sono utili quanto i vincitori:

| Strategia | Risultato a volatilità 15% (3 anni) |
|---|---|
| London Breakout (GBP/USD, EUR/USD, oro) | **−36%**: lo spread distrugge il piccolo vantaggio |
| Donchian 20/10 long/short (turtle veloce) | −20% |
| Bollinger 20/2 mean reversion | −14% |
| ORB 15 minuti su S&P 500, Nasdaq e Dow insieme | −12% |
| Overnight drift (compra in chiusura, vendi in apertura) | −9%: swap e spread ogni notte superano il vantaggio |
| Donchian 55/20 long/short su tutti i mercati | −7% |

Le strategie "da manuale" sul forex intraday hanno perso tutte dopo i costi.

## Ipotesi sui costi (`scripts/costs.py`)

| Strumento | Spread usato | Strumento | Spread usato |
|---|---|---|---|
| S&P 500 | 0,5 pt | Oro | 0,40 $ |
| Nasdaq 100 | 1,5 pt | Argento | 0,025 $ |
| Dow Jones | 2,5 pt | Petrolio WTI | 0,04 $ |
| DAX | 1,2 pt | EUR/USD | 1,0 pip |
| FTSE 100 | 1,0 pt | GBP/USD | 1,4 pip |
| Nikkei 225 | 8 pt | USD/JPY | 1,4 pip |
| Bitcoin | 0,10% | AUD/USD | 1,0 pip |

A questi si aggiunge uno slippage di circa il 30–60% dello spread per lato.

**Swap:**
- **Indici e materie prime:** il long paga il tasso benchmark più il 3% annuo; lo short riceve il benchmark meno il 3%. Lo usa IG, ed è più prudente del 2,5% di altri broker.
- **Forex:** differenziale dei tassi meno l'1%.
- **Crypto:** il long paga il 18% annuo, lo short il 13%.

I tassi seguono le decisioni reali delle banche centrali, compreso il rialzo della Fed al 4–4,25% del 9/12/2026. Il venerdì vale 3 notti.

## Limiti di questo studio

- **Rischio di selezione:** ho scelto le migliori 4 su 15. Anche con i controlli di robustezza, il futuro sarà probabilmente peggiore del backtest.
- I rendimenti sono calcolati in percentuale e ignorano il cambio EUR/USD sui conti in euro.
- La volatilità del 15% è stata calibrata sull'intero periodo. Nel trading reale va stimata giorno per giorno; per questo ogni strategia indica la regola di dimensionamento equivalente.
- Gli spread reali si allargano molto durante le notizie, la notte e le aperture: le strategie intraday ne soffrono di più.

## Riprodurre i risultati

```bash
pip install pandas numpy pyarrow
python scripts/download_data.py dati/            # dataset pubblici bunqi/OANDA_* su Hugging Face
python scripts/backtest.py dati/ risultati/       # 15 strategie x 14 CFD
python scripts/robustezza.py dati/ risultati/     # variazione dei parametri
python scripts/report_finale.py dati/ risultati/  # numeri delle 4 strategie scelte
```
