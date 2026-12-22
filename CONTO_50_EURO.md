# Le 4 strategie su un conto reale da 50 €: singole, unite e in più varianti

<!-- avviso-revisione -->
> **Avviso (dicembre 2026):** questo report è superato da [REVISIONE.md](REVISIONE.md). I risultati valgono solo per il 2023–2026, il periodo su cui le strategie sono state scelte: sul 2004–2023 non reggono. I numeri che includono l'ORB sono inoltre troppo ottimisti (quelli corretti sono in `risultati/corretti/`). **Da non usare per operare con soldi veri.**
<!-- /avviso-revisione -->

**Periodo:** 11/12/2023 – 10/12/2026
**Dati e costi:** gli stessi di [STRATEGIE.md](STRATEGIE.md): prezzi OANDA, spread, slippage e swap reali
**Totale:** 270 simulazioni, più 350 ripetizioni con date di partenza diverse

> Non è una consulenza finanziaria. Con 50 € il risultato dipende molto dalla fortuna: leggi la sezione 4 prima di qualsiasi altra cosa.

## Cosa cambia con soli 50 €

Il primo backtest lavorava in percentuale, come se si potesse comprare qualsiasi frazione di contratto. Qui invece il conto è **uno solo, in euro**, e la simulazione segue le regole vere:

| Regola | Come è simulata |
|---|---|
| **Lotto minimo del broker** | Due profili. **Micro-lotti**: 0,01 € a punto sugli indici, 0,01 once d'oro, 1 unità di valuta. **MT4/MT5 standard**: 0,1 € a punto sugli indici, 1 oncia d'oro, 50 once d'argento, 1.000 unità di valuta. |
| **Trade troppo piccolo** | Se la posizione calcolata è sotto il minimo, si usa il lotto minimo, ma solo se rischia al massimo 3 volte il rischio voluto. Altrimenti il trade si salta. |
| **Margine ESMA** | Indici e oro 5% (leva 20), argento e petrolio 10%, forex major 3,33%, crypto 50%. Senza margine libero sufficiente il trade non parte. |
| **Chiusura forzata ESMA** | Se il conto, al prezzo peggiore della giornata, scende sotto il 50% del margine usato, tutte le posizioni vengono chiuse. |
| **Saldo negativo** | Vietato: il conto non va mai sotto zero. |
| **Valuta** | Profitti e perdite in dollari, sterline e yen sono convertiti in euro al cambio del giorno. |

**Tre livelli di rischio**, usati per ogni strategia:
- **prudente**: lo stesso rischio del primo report, volatilità circa 15% l'anno;
- **medio**: rischio doppio, circa 30%;
- **aggressivo**: rischio quadruplo, circa 60%.

## 1. Risultato più importante: il broker decide tutto

**Con un broker MT4/MT5 standard e 50 € non si apre quasi nessun trade.** Al livello prudente, nessuna delle 4 strategie riesce a fare un solo trade, perché il lotto minimo rischierebbe troppo:
- 0,1 lotti di Nasdaq valgono circa 2.600 $ e richiedono circa 130 $ di margine;
- 1 oncia d'oro vale circa 3.700 $ e richiede circa 185 $ di margine.

Con il broker standard l'unica configurazione che fa trade è RSI(2) sull'S&P 500 al rischio aggressivo. Fa 34 trade in 3 anni e porta i 50 € a 168 €, ma passa da una perdita massima del 44%.

**Capitale minimo con un broker standard** (strategie base, rischio prudente):

| Capitale iniziale | RSI(2) indici | ORB Nasdaq | Trend oro/argento | Momentum 12m |
|---|---|---|---|---|
| 50 € | nessun trade | nessun trade | nessun trade | nessun trade |
| 200 € | 6 trade, +10% | 204 trade, +119% | nessun trade | nessun trade |
| 500 € | +31% | +54% | nessun trade | nessun trade |
| 1.000 € | +47% | +33% | nessun trade | nessun trade |
| 2.000 € | +49% | +42% | +80% (4 trade su 11) | −3% |
| 5.000 € | +59% | +43% | +47% | +16% |

➡️ **Con 50 € serve un broker che permetta frazioni di contratto, cioè micro-lotti.** Prima di aprire il conto, controlla nella scheda di ogni strumento la "dimensione minima" o "min trade size". Ad esempio OANDA indica i minimi nella sua [tabella delle dimensioni minime](https://help.oanda.com/bvi/en/faqs/minimum-trade-size.htm). Da qui in poi tutti i risultati usano il **broker con micro-lotti**.

## 2. Ogni strategia da sola (50 € iniziali, broker micro-lotti)

| Strategia (versione base) | Prudente | Medio | Aggressivo | Peggiore calo, medio |
|---|---|---|---|---|
| RSI(2) indici | 66 € | 97 € | 273 € | −19% |
| ORB Nasdaq 30 min | 77 € | 100 € | 129 € | −30% |
| Trend oro/argento 55/20 | 69 € | 78 € | 121 € | −30% |
| Momentum 12 mesi | 51 € | 61 € | 80 € | −29% |

### Varianti testate (capitale finale; prudente / medio / aggressivo)

**RSI(2) indici**
| Variante | Prudente | Medio | Aggressivo | Note |
|---|---|---|---|---|
| Base: 6 indici, soglia 10, uscita sopra media 5 | 66 € | 97 € | 273 € | Aggressivo: calo fino a −69% |
| Soglia 5, uscita media 3 | 55 € | 76 € | 192 € | Pochi trade |
| Soglia 20, uscita media 10 | 70 € | 86 € | **30 €** | Aggressivo: **2 chiusure forzate**, −93% |
| Solo indici USA (SPX, NAS, Dow) | 64 € | 80 € | 154 € | |
| Solo S&P 500 | 64 € | 64 € | 91 € | Il calo più contenuto |

**ORB Nasdaq**
| Variante | Prudente | Medio | Aggressivo | Note |
|---|---|---|---|---|
| Base: range 30 min, uscita alle 16:00 | 77 € | 100 € | 129 € | |
| Range 15 min | 40 € | 45 € | 41 € | **Perde sempre** |
| Range 45 min | 54 € | 67 € | 74 € | |
| Range 60 min | 44 € | 80 € | 75 € | |
| 30 min + take profit a 1R | **82 €** | 86 € | **143 €** | Il calo più basso della famiglia (−37%) |
| 30 min + take profit a 2R | 48 € | 65 € | 103 € | |

**Trend oro/argento**
| Variante | Prudente | Medio | Aggressivo |
|---|---|---|---|
| Base: 55/20 oro + argento | 69 € | 78 € | 121 € |
| 20/10 | 59 € | 64 € | 73 € |
| 100/50 | 70 € | 75 € | 118 € |
| 55/20 solo oro | 65 € | 62 € | 92 € |

**Momentum**
| Variante | Prudente | Medio | Aggressivo | Note |
|---|---|---|---|---|
| Base: 12 mesi, 14 CFD | 51 € | 61 € | 80 € | |
| 6 mesi | 52 € | 59 € | 60 € | |
| 3 mesi | 53 € | 61 € | 70 € | |
| 12 mesi, solo indici + oro | 50 € | 60 € | 69 € | Al prudente non fa trade |

**Cosa insegnano le varianti con 50 €:**
- Molte operazioni partono già al lotto minimo. Il rischio vero di ogni trade lo decide il lotto minimo, non la percentuale che hai scelto. Per esempio, sull'ORB 0,01 € a punto con uno stop di 120 punti rischia circa 1,1 €, cioè il 2,2% del conto, anche al livello "prudente".
- Il Momentum con 50 € è quasi inutile: troppi mercati e posizioni troppo piccole.

## 3. Le strategie unite sullo stesso conto

Ho provato **tutte le 11 combinazioni** delle 4 strategie (6 coppie, 4 terne e il gruppo completo), in due modi:
- **rischi sommati**: ogni strategia tiene il suo rischio, quindi il rischio totale cresce;
- **rischio totale uguale**: i rischi sono ridotti finché il conto unito ha la stessa volatilità di una strategia singola.

### Le combinazioni migliori (capitale finale da 50 €)

| Combinazione | Modo | Prudente | Medio | Aggressivo | Peggiore calo, medio | Peggiore calo, aggressivo |
|---|---|---|---|---|---|---|
| **RSI(2) + ORB + Trend** | rischi sommati | 124 € | **408 €** | 1.708 € | −29% | −49% |
| Tutte e 4 | rischi sommati | 118 € | 457 € | **1.923 €** | −31% | −51% |
| RSI(2) + ORB + Momentum | rischi sommati | 91 € | 283 € | 832 € | −29% | −46% |
| RSI(2) + ORB | rischi sommati | 93 € | 177 € | 652 € | −36% | −45% |
| ORB + Trend | rischi sommati | 114 € | 148 € | 346 € | −39% | −60% |
| Tutte e 4 | rischio totale uguale | 99 € | 112 € | 621 € | −32% | −32% |
| RSI(2) + ORB | rischio totale uguale | 89 € | 90 € | 413 € | −29% | −26% |
| RSI(2) + Momentum | rischi sommati | 68 € | 135 € | **35 €** | −42% | **−87%, chiusura forzata** |

**Saldo a fine anno di RSI(2) + ORB + Trend, rischi sommati:**

| Livello | Fine 2024 | Fine 2025 | 10/12/2026 |
|---|---|---|---|
| Prudente | 89 € | 120 € | 124 € |
| Medio | 124 € | 295 € | 408 € |
| Aggressivo | 325 € | 1.123 € | 1.708 € |

**Perché unire funziona:**
- RSI(2) compra i ribassi degli indici, l'ORB lavora solo durante la giornata, il trend segue i metalli. Guadagnano in momenti diversi, quindi le perdite non arrivano tutte insieme.
- Sommando i rischi si guadagna di più, ma si rischia anche di più: la volatilità sale al 49% al medio e all'89% all'aggressivo.
- Il Momentum aggiunge poco e, accoppiato da solo con RSI(2), ha creato la peggiore combinazione del test.

## 4. Quanto conta la fortuna: 25 date di partenza diverse

Lo stesso test, ripetuto partendo ogni mese da dicembre 2023 a dicembre 2025 (sempre fino al 10/12/2026):

| Configurazione | Rend. annuo mediano | Partenza peggiore | Partenza migliore | Partenze in perdita | Calo peggiore | Chiusure forzate |
|---|---|---|---|---|---|---|
| RSI(2) indici, prudente | +11% | **+10%** | +17% | **0 su 25** | −11% | 0 |
| RSI(2) indici, medio | +20% | +4% | +39% | 0 su 25 | −29% | 0 |
| RSI(2) indici, aggressivo | +49% | **−47%** | +127% | 6 su 25 | −86% | 1 |
| ORB Nasdaq base, prudente | **−1%** | −12% | +19% | **20 su 25** | −38% | 0 |
| ORB 30 min + TP 1R, aggressivo | +30% | +1% | +48% | 0 su 25 | −45% | 0 |
| Trend oro/argento, medio | +17% | +5% | +32% | 0 su 25 | −31% | 0 |
| **RSI(2) + ORB + Trend, rischi sommati, medio** | **+67%** | **+12%** | +122% | **0 su 25** | −44% | 0 |
| RSI(2) + ORB + Trend, rischi sommati, aggressivo | +190% | −53% | +373% | 1 su 25 | −85% | 1 |
| Tutte e 4, rischi sommati, prudente | +26% | −11% | +38% | 2 su 25 | −42% | 0 |
| Tutte e 4, rischi sommati, medio | +84% | −44% | +139% | 2 su 25 | −64% | 0 |
| Tutte e 4, rischi sommati, aggressivo | +189% | −27% | +367% | 2 su 25 | **−91%** | **6 su 25** |
| Tutte e 4, rischio totale uguale, medio | +28% | −17% | +39% | 3 su 25 | −42% | 0 |
| Broker standard: RSI(2) solo S&P 500, aggressivo | 0% | 0% | +57% | 0 su 25 | −44% | 0 |

**Come leggerla:**
- **Gli aggressivi non sono affidabili.** Il risultato da 1.923 € è reale, ma partendo in un altro mese lo stesso sistema ha perso fino al 91% dal picco. In 6 partenze su 25 il broker ha chiuso tutto d'ufficio.
- **L'ORB base sul Nasdaq ha guadagnato quasi solo nel 2024.** Chi è partito dopo ha quasi sempre perso. La versione con take profit a 1R ha tenuto meglio.
- **Le configurazioni che non hanno mai perso**, qualunque fosse il mese di partenza: RSI(2) prudente e medio, Trend oro/argento medio, ORB con TP 1R aggressivo e **RSI(2) + ORB + Trend con rischi sommati al livello medio**.

## 5. Conclusione per un conto da 50 €

| Obiettivo | Scelta | Da 50 € in 3 anni | Cosa aspettarsi |
|---|---|---|---|
| **Il miglior equilibrio** | **RSI(2) + ORB + Trend, rischi sommati, livello medio** | **408 €** | Mediana +67% l'anno sulle 25 partenze, peggiore +12%. Cali fino al −44%, con nervi saldi. |
| Il più tranquillo | RSI(2) indici da solo, prudente | 66 € | Mai in perdita in nessuna partenza, calo massimo −11%, ma guadagno piccolo in euro. |
| Il massimo guadagno | Tutte e 4, rischi sommati, aggressivo | 1.923 € | **Azzardo**: in 1 partenza su 4 la chiusura forzata, cali fino al −91%. |

**Rischio per operazione del "miglior equilibrio"** (livello medio):
- RSI(2): 1,5% del conto per ogni ATR(20), su ognuno dei 6 indici;
- ORB Nasdaq: 1,6% del conto fra entrata e stop;
- Trend oro/argento: 0,8% del conto per ogni ATR(20).

Con 50 € molti trade partiranno comunque al lotto minimo.

**Attenzione ai costi fissi.** Su 50 € anche pochi euro pesano molto: commissioni di prelievo, costo di inattività (alcuni broker chiedono circa 10 € al mese dopo un periodo senza trade) e conversione valuta (circa 0,5% sui profitti in dollari presso alcuni broker). Questi costi **non** sono nel backtest. Controllali prima di scegliere il broker.

**Il consiglio più utile:** con 50 € il backtest dice che si può crescere, ma la dimensione minima dei lotti rende ogni trade più rischioso del previsto. Aggiungere anche piccoli versamenti mensili rende le posizioni proporzionate prima di quanto possa fare il solo rendimento.

## Riprodurre

```bash
python scripts/conto_50euro.py dati/ risultati/          # 270 simulazioni: varianti, combinazioni, capitale minimo
python scripts/sensibilita_partenza.py dati/ risultati/  # 14 configurazioni x 25 date di partenza
```

File risultati:
- `risultati/conto_50euro.csv`: tutte le simulazioni, con trade eseguiti, saltati e forzati al minimo;
- `risultati/conto_50euro_curve.csv.gz`: andamento giornaliero del conto;
- `risultati/sensibilita_partenza*.csv`: test delle date di partenza.
