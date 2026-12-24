# Prova della strategia più solida: RSI(2) su S&P 500, Nasdaq e Dow

**Regola:** compra se l'RSI a 2 periodi chiude sotto 10 con il prezzo sopra la media a 200 giorni; vende dopo la prima chiusura sopra la media a 5 giorni. Rischio 2% del conto a trade su 1 ATR. **Periodo:** 11/12/2003 – 10/12/2026, costi inclusi.

> Non è una consulenza finanziaria: sono risultati passati di un backtest.

## Esito

| Prova | Esito | Risultato |
|---|---|---|
| Costi tripli | superata | +9,5% l'anno invece di +10,5% |
| Altri parametri | superata | 45 combinazioni su 48 in guadagno, mediana +7,9% l'anno |
| Ingressi a caso | superata | fa meglio del 99,9% dei periodi spostati a caso |
| Expert Advisor in un emulatore di MT4 | superata | 102 trade su 102 uguali al backtest |
| Partenze diverse | in parte | 31% degli anni e 11% dei quinquenni in perdita |
| Calo massimo | **non superata** | −55% al 2% di rischio |
| Leva | **non superata** | fino a 9,9 volte il conto |
| Conto da 50 € oggi | **non superata** | 44 trade su 102 saltati in 3 anni, calo del 43% |

## 1. Quanto rischiare

Conto da 10.000 €, 23 anni di fila (così il lotto minimo non conta).

| Rischio a trade | Rend. annuo | Calo max | Sharpe | Chiusure forzate |
|---|---|---|---|---|
| 0,5% | **+3,0%** | −15% | 0,44 | 0 |
| 1% | **+5,8%** | −28% | 0,45 | 0 |
| 1,5% | **+8,3%** | −41% | 0,46 | 0 |
| 2% | **+10,5%** | −55% | 0,47 | 0 |
| 2,5% | **+12,3%** | −68% | 0,48 | 0 |
| 3% | **+7,8%** | −89% | 0,42 | 1 |
| 4% | **−1,2%** | −99% | 0,33 | 4 |

Oltre il 2,5% il rendimento crolla: al 3% arriva una chiusura forzata, al 4% il conto perde. Con il 2% il valore delle posizioni è in media 3,2 volte il conto quando è investito, e il 27/09/2017 è arrivato a **9,9 volte**: con una leva così, un calo del 10% in un giorno azzera il conto. In questi 23 anni non è successo mentre la strategia era così esposta, ma il giorno peggiore di uno dei 3 indici è stato −12%. **Per questo in demo partirei dall'1%.**

## 2. Partenze diverse

Un conto nuovo ogni 3 mesi, rischio 2%.

| Durata | Conti | Rend. annuo mediano | Peggiore | Migliore | In perdita |
|---|---|---|---|---|---|
| 1 anno | 89 | +9,6% | −35,0% | +78,6% | 31% |
| 3 anni | 81 | +7,5% | −14,7% | +38,9% | 22% |
| 5 anni | 73 | +9,3% | −5,0% | +33,7% | 11% |
| 10 anni | 53 | +11,3% | +5,1% | +17,6% | 0% |

## 3. Costi, stop e indici

| Variante | Rend. annuo | Calo max | Profit factor |
|---|---|---|---|
| **Standard** | **+10,5%** | −55% | 1,61 |
| Spread e slippage x2 | +10,0% | −55% | 1,58 |
| Spread e slippage x3 | +9,5% | −55% | 1,55 |
| Costi in punti come oggi anche nel 2004 | +9,0% | −55% | 1,56 |
| Stop di emergenza a 2 ATR | +8,5% | −46% | 1,41 |
| Stop di emergenza a 3 ATR | +8,9% | −51% | 1,45 |
| Stop di emergenza a 5 ATR | +6,3% | −70% | 1,26 |
| Senza S&P 500 | +7,0% | −35% | 1,54 |
| Senza Nasdaq 100 | +6,2% | −39% | 1,53 |
| Senza Dow Jones | +9,0% | −41% | 1,76 |

Lo stop non risolve: a 2–3 ATR riduce un po' il calo e il rendimento, a 5 ATR peggiora entrambi. Per questo resta spento. Il modo efficace di ridurre il calo è rischiare meno.

## 4. Altri parametri

Rendimento annuo con soglia RSI, media lunga e media di uscita diverse (in grassetto quelli usati).

| Soglia RSI | Media lunga | Uscita SMA 3 | Uscita SMA 5 | Uscita SMA 10 |
|---|---|---|---|---|
| 5 | 100 | +4,2% | +5,7% | +5,4% |
| 5 | 150 | +4,2% | +5,5% | −1,7% |
| 5 | 200 | +4,3% | +6,3% | −1,0% |
| 5 | 250 | +3,5% | +5,2% | −1,7% |
| 10 | 100 | +6,5% | +9,1% | +11,7% |
| 10 | 150 | +7,8% | +11,3% | +7,1% |
| 10 | 200 | +6,7% | **+10,5%** | +6,7% |
| 10 | 250 | +6,9% | +10,6% | +6,9% |
| 15 | 100 | +7,8% | +9,9% | +6,0% |
| 15 | 150 | +9,9% | +13,2% | +7,9% |
| 15 | 200 | +8,1% | +11,8% | +8,0% |
| 15 | 250 | +7,5% | +11,3% | +7,9% |
| 20 | 100 | +9,6% | +10,2% | +8,1% |
| 20 | 150 | +11,3% | +13,6% | +10,3% |
| 20 | 200 | +9,9% | +13,4% | +10,2% |
| 20 | 250 | +9,3% | +12,7% | +9,8% |

I parametri usati non sono un picco isolato: quelli vicini danno risultati simili. Nessuna combinazione evita però cali forti: il più piccolo è −46%.

## 5. È abilità o fortuna?

Ho spostato gli stessi 585 trade in altri periodi, in 5.559 modi diversi, sempre con il prezzo sopra la media a 200 giorni.

| | Guadagno medio a trade, in ATR |
|---|---|
| **Strategia vera** | **0,245** |
| Ingressi spostati, media | 0,032 |
| Ingressi spostati, il migliore 1% | da 0,198 |

Il segnale vale molto più di un acquisto qualsiasi. Attenzione però: ho scelto questa strategia dopo averne provate molte sugli stessi anni, quindi il vantaggio vero è probabilmente più piccolo.

## 6. Cosa aspettarsi

10.000 scenari, ricomponendo a caso blocchi di 3 mesi dei 23 anni, rischio 2%.

| | 1 anno | 5 anni |
|---|---|---|
| Rendimento mediano | +12,2% | +65,2% |
| Caso sfortunato (1 su 20) | −25,0% | −29,3% |
| Caso fortunato (1 su 20) | +51,9% | +249,7% |
| Probabilità di chiudere in perdita | 29% | 16% |
| Probabilità di dimezzare il conto | 3% | 9% |
| Calo massimo tipico | −17% | −36% |

## 7. Quanto capitale serve oggi

Gli indici valgono molto più che nel 2004, quindi anche il lotto minimo pesa di più. Ultimi 3 anni, rischio 2%; "lotto" è il numero minimo di contratti da 1 $ a punto.

| Capitale | Lotto minimo 0,01 | Trade saltati | Lotto minimo 0,1 | Trade saltati | Lotto minimo 1 | Trade saltati |
|---|---|---|---|---|---|---|
| 50 € | 65,14 € | 44 su 102 | 50,00 € | 102 su 102 | 50,00 € | 102 su 102 |
| 100 € | 214,02 € | 0 su 102 | 227,91 € | 66 su 102 | 100,00 € | 102 su 102 |
| 200 € | 382,97 € | 0 su 102 | 342,11 € | 64 su 102 | 200,00 € | 102 su 102 |
| 500 € | 979,05 € | 0 su 102 | 651,35 € | 44 su 102 | 500,00 € | 102 su 102 |
| 1.000 € | 1.990 € | 0 su 102 | 2.140 € | 0 su 102 | 2.279 € | 66 su 102 |
| 5.000 € | 10.226 € | 0 su 102 | 9.791 € | 0 su 102 | 6.514 € | 44 su 102 |
| 10.000 € | 20.479 € | 0 su 102 | 19.900 € | 0 su 102 | 21.402 € | 0 su 102 |

Vicino al minimo il risultato è molto casuale: conta quali trade si aprono. Molti broker MT4 partono da 0,1, e con 50 € non si aprirebbe nessun trade.

**Chi parte oggi ha bisogno di più capitale.** La tabella parte da dicembre 2023, quando il Dow si muoveva in media di 237 € al giorno e il Nasdaq di 182 €. Al 10/12/2026 sono 836 € e 826 €. Capitale necessario adesso:

| Rischio a trade | Lotto minimo | Per non saltare i trade (fino a 3 volte il rischio previsto) | Per rispettare il rischio previsto |
|---|---|---|---|
| 1% | 0,01 | circa 280 € | circa 840 € |
| 1% | 0,1 | circa 2.800 € | circa 8.400 € |
| 2% | 0,01 | circa 140 € | circa 420 € |
| 2% | 0,1 | circa 1.400 € | circa 4.200 € |

## 8. L'Expert Advisor

Il vero file `mql4/RSI2_ORB_4x.mq4`, con ORB spento, fatto girare in un emulatore di MT4 sui prezzi a 5 minuti degli ultimi 3 anni, con spread e swap, rischio 2%.

| Conto | Trade EA | Trade backtest | Uguali | Finale EA | Finale backtest |
|---|---|---|---|---|---|
| 50,00 € | 58 | 58 | 58 | 65,78 € | 65,09 € |
| 1.000 € | 102 | 102 | 102 | 2.012 € | 1.990 € |

| Situazione (conto da 1.000 €) | Finale | Trade doppi |
|---|---|---|
| Normale | 2.012 € | 0 |
| Entra 15 minuti dopo l'apertura | 1.956 € | 0 |
| Entra 60 minuti dopo | 1.984 € | 0 |
| Entra 150 minuti dopo | 1.866 € | 0 |
| Terminale riavviato spesso | 2.012 € | 0 |
| Terminale spesso occupato | 2.064 € | 0 |

Con le impostazioni consegnate in `RSI2_3_indici_USA.set` (rischio 1%): 1.000 € → 1.414 € e 10.000 € → 14.592 € in 3 anni, con un calo massimo del 14%.

L'EA **non è ancora stato compilato in MetaEditor** né provato su un conto MT4.

## Come provarla in demo

1. Compila `mql4/RSI2_ORB_4x.mq4` in MetaEditor (F7).
2. Attaccalo ai grafici di S&P 500, Nasdaq 100 e Dow Jones.
3. Nelle proprietà dell'EA premi *Carica* e scegli `mql4/RSI2_3_indici_USA.set`: rischio 1% e ORB spento.
4. Controlla `OffsetServerNY` come spiegato in [MQL4.md](MQL4.md) e il lotto minimo del tuo broker.
5. Usa un conto demo da almeno 840 € con lotto minimo 0,01, oppure 8.400 € con 0,1.
6. Aspettati circa 2 trade al mese e valuta dopo almeno 6–12 mesi: con pochi trade il risultato è quasi solo fortuna.

Per riprodurre: `python scripts/prova_solida.py dati/ . <cartella_lavoro>` e `python scripts/report_prova_solida.py .`
