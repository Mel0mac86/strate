# Revisione di tutto il lavoro

Ho ricontrollato motore di backtest, conclusioni ed Expert Advisor. **La conclusione principale cambia.**

> Non è una consulenza finanziaria: sono risultati passati di un backtest.

## In breve

1. **La configurazione "migliore" (RSI(2) + ORB a 4x) non regge fuori dal periodo in cui è stata scelta.** Sulle finestre di 3 anni fra il 2004 e il 2023 ha perso soldi nel 59% dei casi. La chiusura forzata è scattata nel 59% dei casi e il CAGR mediano è −3,1%. **Non va usata con soldi veri.**
2. **Vale per tutte e 4 le strategie di partenza.** Prima del dicembre 2023 rendevano poco o niente. Erano state scelte perché erano andate bene proprio nei 3 anni del test.
3. **Il backtest dell'ORB era troppo ottimista.** Saltava i giorni in cui la stessa candela toccava massimo e minimo del range, che dal vivo sono perdite. Corretto l'errore, a 4x 50 € diventano 266,10 € invece di 372,13 €, e il CAGR mediano è +74,7% invece di +92,9%.
4. **L'Expert Advisor consegnato prima aveva difetti seri.** Ora è corretto e provato in un emulatore: riproduce i trade del backtest quasi uno per uno. Va ancora compilato in MetaEditor.

## 1. La verifica che mancava: 2004–2023

I report precedenti usano dicembre 2023 – dicembre 2026, più i 3 anni prima come controllo. OANDA però ha le candele dal 2003, a 5 minuti per Nasdaq e S&P 500. Le stesse regole, con gli stessi parametri, sono state provate su tutto questo periodo. Gli anni 2004–2020 non erano mai stati guardati; il 2021–2023 era già servito come controllo e per il primo walk-forward.

**Sharpe per periodo, al netto dei costi** (sotto 0,3 un vantaggio è difficile da distinguere dal caso):

| Strategia | 2004–07 | 2008–09 | 2010–14 | 2015–19 | 2020–23 | **2004–2023** | 2023–26 (periodo di scelta) |
|---|---|---|---|---|---|---|---|
| RSI(2), 6 indici | 0,14 | 0,64 | 0,37 | 0,33 | 0,21 | **0,29** | 1,04 |
| ORB Nasdaq 30 minuti | −0,80 | 0,72 | −0,28 | −0,24 | 0,77 | **−0,08** | 0,87 |
| Trend oro/argento | 0,05 | 0,11 | 0,10 | −0,05 | 0,00 | **0,03** | 0,76 |
| Momentum 12 mesi, 14 CFD | 0,40 | −0,42 | 0,37 | −0,17 | 0,19 | **0,11** | 0,50 |
| S&P 500 comprato e tenuto (senza leva, senza dividendi) | 0,63 | −0,21 | 0,83 | 0,71 | 0,50 | **0,46** | 0,96 |

Il trend su oro e argento parte dal 2007, il momentum aggiunge i mercati man mano che ci sono i dati. L'S&P 500 comprato e tenuto fermo, senza leva, ha reso +7,4% l'anno, più di ognuna delle 4 strategie (+3,6%, −2,4%, +0,0%, +0,5%). Il suo calo massimo è stato però −56,9%.

Il pezzo più debole è l'ORB: Sharpe −0,08 sul Nasdaq e −0,39 sull'S&P 500. Il più solido è RSI(2) sul Nasdaq, con 0,49: positivo, ma lontano da quanto servirebbe per rischiare a 4x.

**Il conto da 50 € su tutte le finestre di 3 anni** (una partenza ogni 3 mesi, fine entro il 10/12/2023, con micro-lotti, margine e chiusura forzata):

| Selezione | Livello | Finestre | CAGR mediano | Dal 25° al 75° percentile | Peggiore / migliore | In perdita | Finite sotto 25 € | Con chiusura forzata | Calo max mediano |
|---|---|---|---|---|---|---|---|---|---|
| Strumenti e rischi di oggi | 1x | 68 | +1,3% | −2,6% / +10,2% | −16,2% / +26,3% | 40% | 0% | 0% | −25,4% |
| Strumenti e rischi di oggi | 2x | 68 | +4,8% | −4,0% / +16,1% | −40,8% / +45,5% | 35% | 15% | 15% | −50,7% |
| Strumenti e rischi di oggi | 4x | 68 | −3,1% | −29,7% / +26,8% | −52,6% / +99,6% | 59% | 35% | 59% | −76,8% |
| Scelti ogni 6 mesi sui 3 anni precedenti | 1x | 58 | −2,2% | −7,4% / +4,4% | −21,1% / +17,1% | 59% | 2% | 0% | −26,7% |
| Scelti ogni 6 mesi sui 3 anni precedenti | 2x | 58 | +4,8% | −7,2% / +10,0% | −48,4% / +31,3% | 43% | 5% | 5% | −46,0% |
| Scelti ogni 6 mesi sui 3 anni precedenti | 4x | 58 | −9,1% | −23,0% / +7,9% | −63,6% / +64,5% | 67% | 26% | 48% | −68,0% |

Le finestre si sovrappongono, quindi non sono prove indipendenti. Il messaggio però è lo stesso con i due metodi di selezione e a tutti i livelli: non c'è un vantaggio stabile da moltiplicare con la leva.

**Costi usati:** spread e slippage in percentuale del prezzo uguali a quelli di oggi (per lato 0,0048% sul Nasdaq, 0,0064% sull'S&P 500). È un'ipotesi favorevole, perché vent'anni fa costava di più. Con i costi di oggi in punti l'ORB va molto peggio (`risultati/verifica_storica_periodi.csv`). I tassi per lo swap prima del 2020 sono approssimati.

**Controlli sui dati:** in ogni anno dal 2003 la volatilità balza alle 9:30 di New York, quindi gli orari sono allineati. Anche a costi zero le 4 strategie restano sotto l'S&P 500 fermo.

## 2. L'errore nel backtest dell'ORB

Se la prima candela che rompe il range ne tocca sia il massimo sia il minimo, l'ordine è scattato e lo stop è stato colpito: è una perdita certa. Il motore invece saltava il giorno. Nel periodo di test sono solo 8 casi fra Nasdaq e S&P 500 (12 contando tutto il 2023), ma a 4x contano molto.

| Variante (dal 2023 al 2026) | Capitale finale prima | Corretto | CAGR mediano prima | Corretto | Partenza peggiore prima | Corretto | Partenze con chiusura forzata prima | Corretto |
|---|---|---|---|---|---|---|---|---|
| Standard 1x | 105,16 € | **75,75 €** | +15,6% | **+13,8%** | +5,0% | **+4,4%** | 0/13 | **0/13** |
| Standard 2x | 182,13 € | **173,38 €** | +53,9% | **+50,9%** | −5,3% | **−5,6%** | 0/13 | **0/13** |
| Standard 3x | 322,30 € | **281,71 €** | +60,5% | **+49,5%** | −23,4% | **−23,5%** | 0/13 | **0/13** |
| Standard 4x | 372,13 € | **266,10 €** | +92,9% | **+74,7%** | +25,3% | **+24,0%** | 0/13 | **0/13** |
| Standard 5x | 331,30 € | **311,76 €** | +89,9% | **+82,4%** | −76,2% | **−79,2%** | 2/13 | **1/13** |
| Standard 6x | 286,44 € | **314,46 €** | +101,8% | **+99,0%** | −41,7% | **−41,6%** | 3/13 | **2/13** |
| RSI(2) 1x, ORB 0.5x | 358,24 € | **335,82 €** | +84,7% | **+82,9%** | +42,2% | **+42,9%** | 0/13 | **0/13** |
| Martingala morbida 4x | 679,51 € | **663,63 €** | +130,4% | **+121,5%** | +47,5% | **−38,1%** | 0/13 | **1/13** |
| D'Alembert 4x | 575,12 € | **562,08 €** | +115,3% | **+104,3%** | +42,2% | **−41,8%** | 0/13 | **1/13** |
| Doppia posizione 2 × 4x | 273,27 € | **228,65 €** | +76,2% | **−13,9%** | −62,3% | **−43,6%** | 10/13 | **11/13** |
| Doppia posizione 2 × 2x | 470,73 € | **516,40 €** | +96,4% | **+94,3%** | −17,0% | **−18,7%** | 2/13 | **2/13** |

Tutti i test precedenti sono stati rifatti con il motore corretto: i numeri sono in `risultati/corretti/`. Le differenze più importanti:
- **RSI(2) 1x + ORB 0,5x** ora batte lo standard 4x per capitale finale, CAGR mediano e partenza peggiore. È un altro segno che l'ORB aggiunge rischio più che rendimento;
- **martingala morbida e D'Alembert** ora fanno scattare una chiusura forzata e hanno una partenza in forte perdita;
- **l'S&P 500 esce dalla selezione ORB** per i prossimi 6 mesi: il suo Sharpe passato scende sotto la soglia di 0,3.

Bastano 8 trade per spostare così tanto il risultato: vuol dire che i numeri di un conto da 50 € a leva alta dipendono molto dal caso.

## 3. Prova di resistenza sul 2023–2026

RSI(2) + ORB a 4x, motore corretto, 13 date di partenza:

| Prova | Capitale finale | CAGR mediano | Partenza peggiore | Partenze in perdita | Calo max peggiore |
|---|---|---|---|---|---|
| Base | 266,10 € | +74,7% | +24,0% | 0/13 | −72,5% |
| costi x1,5 | 223,46 € | +49,2% | +13,1% | 0/13 | −67,1% |
| costi x2 | 115,52 € | +27,0% | −20,6% | 2/13 | −70,6% |
| costi x3 | 27,12 € | −19,5% | −44,7% | 8/13 | −72,7% |
| RSI(2) 30 minuti dopo l'apertura | 324,02 € | +70,2% | +24,6% | 0/13 | −73,6% |
| RSI(2) 60 minuti dopo l'apertura | 266,27 € | +74,5% | +19,5% | 0/13 | −74,0% |
| RSI(2) 180 minuti dopo l'apertura | 252,09 € | +58,4% | +12,9% | 0/13 | −74,6% |
| RSI(2) all'apertura USA (9:30 NY) | 227,52 € | +65,8% | −37,2% | 2/13 | −73,1% |

Entrare con RSI(2) mezz'ora o un'ora dopo l'apertura, quando lo spread è più stretto, cambia poco. I costi invece contano molto: se sul tuo broker spread e slippage sono il triplo di quelli simulati, la strategia perde anche nel suo periodo migliore.

## 4. L'Expert Advisor

Difetti della prima versione, trovati rileggendola e facendola girare in un emulatore sui prezzi 2023–2026:

| Difetto | Effetto | Ora |
|---|---|---|
| Nessun controllo su festivi USA e sedute corte | 40 posizioni ORB rimaste aperte oltre la giornata, in 21 giorni diversi | L'ORB non opera in quei giorni |
| Il ritardo d'ingresso si contava dalla mezzanotte del server | Sul DAX, nei dati OANDA, due giorni su tre il primo prezzo arriva oltre il limite di 180 minuti: ingresso saltato | Si conta dal primo prezzo del giorno |
| Se un solo ordine era attivo e veniva stoppato, l'EA poteva piazzarne altri | Secondo trade nello stesso giorno | Lo stato dipende dai ticket, anche dopo un riavvio |
| Avviato a seduta iniziata, entrava in ritardo | Trade che nel backtest non esistono | Se il range è già rotto, salta il giorno |
| ORB da spegnere a mano su tre grafici | Facile dimenticarsene | Parte solo sui simboli in `SimboliORB` |
| Ricalcolo completo a ogni tick | Lento, soprattutto nello Strategy Tester | Una volta al giorno |

Altre aggiunte: avviso sul grafico se `OffsetServerNY` sembra sbagliato, gestione dell'ora legale europea, niente messaggi ripetuti a raffica.

**Confronto con il backtest**, stessi strumenti, senza spread (`bash test_ea/esegui.sh`): 741 trade ORB su 741 e 161 trade RSI(2) su 163 coincidono per giorno e prezzo di ingresso e di uscita. Fanno eccezione un giorno ambiguo, dove cambia la direzione ma non la perdita, e un giorno con dati mancanti in cui opera solo l'EA. I due RSI(2) mancanti sono un segnale già in corso il primo giorno e un trade saltato per il lotto minimo. Con riavvii continui, terminale occupato, StopLevel alto o EA spento all'apertura non compaiono mai trade doppi né posizioni ORB tenute oltre la giornata.

L'emulatore compila il vero file `.mq4` con un compilatore C++. **Non sostituisce MetaEditor**: la compilazione vera e la prova in demo restano da fare.

## 5. Cosa fare adesso

- **Non usare la configurazione a 4x con soldi veri.** Se vuoi vedere l'EA all'opera, usa un conto demo.
- **Abbassare il livello non basta.** A 1x i cali sono più piccoli, ma il CAGR mediano 2004–2023 è vicino a zero: +1,3% e −2,2% con i due metodi di selezione.
- **Prima di fidarsi di una nuova strategia**, provarla subito con `scripts/verifica_storica.py` su tutti gli anni disponibili, non solo sugli ultimi 3.

## Come riprodurre

```
pip install -r requirements.txt
python scripts/download_data.py dati/
python scripts/test_motore.py                      # test del motore, pochi secondi
python scripts/verifica_storica.py dati/ .         # sezioni 1 e 3, meno di un minuto
python scripts/report_revisione.py .               # questo report
bash test_ea/esegui.sh dati/ /tmp/ea               # EA contro backtest, circa un minuto
python scripts/prossime_scelte.py dati/ 2027-06-11 # revisione semestrale
```

I report precedenti e i loro file in `risultati/` restano come erano, con un avviso in testa. Per riottenere quei numeri: `AMBIGUE_SALTATE = True` in `scripts/backtest.py`.
