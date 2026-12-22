# Ultimo anno: dall'11/12/2025 al 10/12/2026

<!-- avviso-revisione -->
> **Avviso (dicembre 2026):** questo report è superato da [REVISIONE.md](REVISIONE.md). I risultati valgono solo per il 2023–2026, il periodo su cui le strategie sono state scelte: sul 2004–2023 non reggono. I numeri che includono l'ORB sono inoltre troppo ottimisti (quelli corretti sono in `risultati/corretti/`). **Da non usare per operare con soldi veri.**
<!-- /avviso-revisione -->

Conto **nuovo** aperto l'11/12/2025 con il broker a micro-lotti. Costi, lotti minimi e margine ESMA sono reali, come in [CONTO_50_EURO.md](CONTO_50_EURO.md).
Lo stesso anno è simulato con 50 € e con 5.000 €. Con 5.000 € i lotti minimi non contano: la differenza fra le due colonne è l'effetto del conto piccolo.

> Non è una consulenza finanziaria: sono risultati passati di un backtest.

| Strategia | Rischio | 50 €: capitale finale | 50 €: rend. | 50 €: max DD | 50 €: trade saltati | 5.000 €: rend. | 5.000 €: max DD |
|---|---|---|---|---|---|---|---|
| RSI(2) indici | Prudente | 58,31 € | +16,6% | -2,4% | 57 | +24,9% | -7,5% |
| RSI(2) indici | Medio | 60,95 € | +21,9% | -11,5% | 46 | +54,2% | -15,4% |
| RSI(2) indici | Aggressivo | 79,98 € | +60,0% | -43,7% | 17 | +127,7% | -29,8% |
| ORB Nasdaq | Prudente | 47,22 € | -5,6% | -17,0% | 182 | -5,3% | -17,0% |
| ORB Nasdaq | Medio | 26,26 € | -47,5% | -60,7% | 62 | -12,3% | -31,9% |
| ORB Nasdaq | Aggressivo | 34,88 € | -30,2% | -53,5% | 6 | -27,3% | -54,8% |
| ORB + TP 1R | Prudente | 50,82 € | +1,6% | -10,9% | 181 | +3,4% | -13,1% |
| ORB + TP 1R | Medio | 59,06 € | +18,1% | -37,9% | 33 | +6,0% | -24,9% |
| ORB + TP 1R | Aggressivo | 54,88 € | +9,8% | -43,0% | 1 | +7,6% | -44,5% |
| Trend oro/argento | Prudente | 54,95 € | +9,9% | -14,9% | 1 | +2,6% | -12,4% |
| Trend oro/argento | Medio | 51,89 € | +3,8% | -24,8% | 0 | +5,0% | -21,8% |
| Trend oro/argento | Aggressivo | 53,34 € | +6,7% | -31,8% | 0 | +9,3% | -35,3% |
| Momentum 12m | Prudente | 49,30 € | -1,4% | -3,6% | 9 | -3,9% | -12,6% |
| Momentum 12m | Medio | 46,77 € | -6,5% | -17,7% | 7 | -8,2% | -22,9% |
| Momentum 12m | Aggressivo | 40,26 € | -19,5% | -41,8% | 6 | -16,7% | -40,8% |
| RSI2+ORB+Trend sommati | Prudente | 50,62 € | +1,2% | -24,9% | 215 | +20,4% | -12,0% |
| RSI2+ORB+Trend sommati | Medio | 32,47 € | -35,1% | -59,3% | 98 | +44,7% | -23,1% |
| RSI2+ORB+Trend sommati | Aggressivo | 85,91 € | +71,8% | -42,2% | 16 | +90,6% | -41,5% |
| Tutte 4 sommati | Prudente | 47,65 € | -4,7% | -29,3% | 223 | +18,4% | -16,8% |
| Tutte 4 sommati | Medio | 27,77 € | -44,5% | -64,5% | 105 | +38,2% | -28,1% |
| Tutte 4 sommati | Aggressivo | 84,04 € | +68,1% | -49,9% | 25 | +76,1% | -47,7% |
| Tutte 4 rischio uguale | Prudente | 51,12 € | +2,2% | -9,1% | 321 | +8,5% | -8,9% |
| Tutte 4 rischio uguale | Medio | 43,14 € | -13,7% | -35,8% | 217 | +18,8% | -17,8% |
| Tutte 4 rischio uguale | Aggressivo | 28,39 € | -43,2% | -63,9% | 97 | +40,8% | -30,3% |

## Cosa è successo nell'ultimo anno

- **RSI(2) sugli indici** è stata la strategia migliore: +54% al rischio medio con 5.000 €. Con 50 € però buona parte dei trade viene saltata perché sotto il lotto minimo, e il guadagno scende a +22%.
- **L'ORB sul Nasdaq ha perso** (−12% al rischio medio con 5.000 €). Con 50 € i trade partono al lotto minimo e rischiano più del voluto: −47%. La variante con take profit a 1R ha tenuto, con un risultato da +6% a +18%.
- **Il trend su oro e argento** ha fatto solo 2–3 trade, con un risultato da +4% a +10%.
- **Il Momentum ha perso** con ogni livello di rischio.
- **La combinazione RSI(2) + ORB + Trend al rischio medio** ha fatto **+45% con 5.000 €** ma **−35% con 50 €**. Con il conto piccolo la parte migliore (RSI(2)) è stata quasi tutta saltata, mentre quella peggiore (ORB) ha operato sempre e con rischio maggiorato.

Dettaglio completo (Sharpe, win rate, profit factor e mese per mese) del conto da 50 €: [METRICHE_DAL_2025-12-11.md](METRICHE_DAL_2025-12-11.md).
