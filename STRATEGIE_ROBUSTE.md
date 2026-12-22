# Strategie CFD in guadagno negli ultimi 3 anni e nei 20 precedenti

**Periodo:** ultimi 3 anni dall'11/12/2023 al 10/12/2026, controllo sul 2004–2023. **Costi:** spread, slippage e swap di ogni notte.

> Non è una consulenza finanziaria: sono risultati passati di un backtest. Nessuna di queste strategie garantisce un guadagno.

## Come sono state scelte

Ho provato 148 combinazioni di strategia e mercato. Negli ultimi 3 anni 86 hanno guadagnato, ma 39 di queste erano in perdita sul 2004–2023. Ho quindi scelto guardando **solo i dati fino al 2023**: Sharpe netto sopra 0,3 e positivo in almeno tutti i sotto-periodi tranne uno. Gli ultimi 3 anni sono serviti da prova.

Passano in 5, e 4 hanno guadagnato anche negli ultimi 3 anni (rischio uguale per tutte, 15% di volatilità annua sul 2004–2023):

| Strategia | Mercato | Rend. annuo 2004–2023 | Sharpe 2004–2023 | Guadagno ultimi 3 anni | Rend. annuo ultimi 3 anni | Calo max 2004–2023 |
|---|---|---|---|---|---|---|
| RSI(2) mean reversion | NAS100 | +6,6% | 0,49 | **+24,2%** | +7,5% | −26,8% |
| RSI(2) mean reversion | 3 indici USA | +4,6% | 0,37 | **+48,4%** | +14,1% | −31,4% |
| Momentum 12 mesi solo long | NAS100 | +4,4% | 0,35 | **+19,8%** | +6,2% | −28,5% |
| RSI(2) mean reversion | AUDUSD | +4,0% | 0,33 | **−29,4%** | −11,0% | −35,3% |
| RSI(2) mean reversion | tutti i 14 CFD | +4,0% | 0,33 | **+46,4%** | +13,6% | −27,7% |

## Sul conto vero

Lotti minimi, margine ESMA e chiusura forzata inclusi. "Storico" sono 34 finestre di 3 anni fra il 2004 e il 2023.

| Strategia | Conto | Livello | Dopo 3 anni | Calo max | Trade | Vincenti | Trade saltati | Ultimo anno | Storico: rend. annuo mediano | Storico: finestre in perdita |
|---|---|---|---|---|---|---|---|---|---|---|
| RSI(2) su S&P 500, Nasdaq, Dow | 50,00 € | 1x | **64,21 €** | −8,4% | 38 | 92,1% | 64 | 57,88 € | +4,6% | 21% |
| RSI(2) su S&P 500, Nasdaq, Dow | 50,00 € | 2x | **71,44 €** | −44,3% | 65 | 81,5% | 37 | 63,99 € | +4,0% | 29% |
| RSI(2) su S&P 500, Nasdaq, Dow | 10.000 € | 1x | **14.864 €** | −14,6% | 102 | 76,5% | 0 | 12.719 € | +4,0% | 21% |
| RSI(2) solo Nasdaq | 50,00 € | 1x | **78,27 €** | −34,6% | 29 | 72,4% | 0 | 67,07 € | +5,0% | 24% |
| RSI(2) solo Nasdaq | 50,00 € | 2x | **78,27 €** | −34,6% | 29 | 72,4% | 0 | 71,26 € | +9,1% | 21% |
| RSI(2) solo Nasdaq | 10.000 € | 1x | **12.510 €** | −18,6% | 29 | 72,4% | 0 | 11.671 € | +5,3% | 18% |
| Momentum 12 mesi Nasdaq | 50,00 € | 1x | **50,00 €** | +0,0% | 0 | – | 1 | 50,00 € | +5,2% | 21% |
| Momentum 12 mesi Nasdaq | 50,00 € | 2x | **89,21 €** | −55,9% | 1 | 100,0% | 0 | 50,00 € | +11,4% | 24% |
| Momentum 12 mesi Nasdaq | 10.000 € | 1x | **12.117 €** | −22,5% | 1 | 100,0% | 0 | 9.563 € | +6,4% | 21% |
| RSI(2) USA + Momentum Nasdaq | 50,00 € | 1x | **63,08 €** | −8,5% | 36 | 91,7% | 67 | 56,91 € | +2,8% | 26% |
| RSI(2) USA + Momentum Nasdaq | 50,00 € | 2x | **64,21 €** | −8,4% | 38 | 92,1% | 65 | 57,88 € | +7,9% | 18% |
| RSI(2) USA + Momentum Nasdaq | 10.000 € | 1x | **13.547 €** | −17,2% | 103 | 76,7% | 0 | 11.071 € | +5,7% | 18% |

"Ultimo anno" è un conto nuovo aperto l'11/12/2025 con lo stesso capitale. Con 50 € molti trade vengono saltati perché il lotto minimo è troppo grande: è il motivo per cui il conto piccolo rende diversamente da quello da 10.000 €.

## Regole

**RSI(2) su S&P 500, Nasdaq 100 e Dow Jones** (la più solida):
- compra all'apertura se ieri l'RSI a 2 periodi ha chiuso sotto 10 e il prezzo è sopra la media a 200 giorni;
- vendi all'apertura dopo la prima chiusura sopra la media a 5 giorni;
- rischio: 1,06% del conto a trade su 1 ATR a 20 giorni, a livello 1x; nessuno stop.

**Momentum 12 mesi sul Nasdaq 100:** a fine mese, tieni la posizione long se il prezzo è più alto di 252 giorni di borsa prima, altrimenti resta fuori. Negli ultimi 3 anni è stato un solo trade, quindi il risultato dice poco.

## Come usarla con l'EA già pronto

In `mql4/RSI2_ORB_4x.mq4`, solo sui grafici di S&P 500, Nasdaq e Dow Jones e su conto demo: `Livello = 1`, `RischioRSI2Base = 1.06`, `AttivaORB = false`.

## Limiti

- **Il vantaggio è piccolo.** L'S&P 500 comprato e tenuto senza leva ha reso il 7,4% l'anno nel 2004–2023 e il 15,2% negli ultimi 3 anni, più di RSI(2), anche se con un calo massimo del 57%.
- **Con 148 prove qualcuna passa per caso.** AUD/USD aveva superato la selezione e poi ha perso.
- **La prova non è del tutto cieca:** da [REVISIONE.md](REVISIONE.md) sapevo già che RSI(2) sul Nasdaq era positivo nel 2004–2023.
- **Senza stop** un crollo improvviso può costare molto più del rischio indicato.

Per riprodurre: `python scripts/strategie_robuste.py dati/ .` (circa un minuto). Tutte le 148 combinazioni sono in `risultati/strategie_robuste.csv`.
