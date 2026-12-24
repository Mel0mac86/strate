"""Scrive RSI2_TREND.md dai risultati di rsi2_trend.py. Uso: python scripts/report_rsi2_trend.py <cartella_repo>"""
import json, os, sys
import numpy as np
import pandas as pd

sys.path.insert(0, os.path.dirname(__file__))
import metriche as M  # noqa: E402
import rsi2_tutti as R  # noqa: E402
import rsi2_ultimo_anno  # noqa: E402,F401

repo = sys.argv[1]
W, E = pd.read_csv(f"{repo}/risultati/rsi2_trend.csv", keep_default_na=True), json.load(open(f"{repo}/risultati/rsi2_trend_ea.json"))
T, Q = pd.read_csv(f"{repo}/risultati/rsi2_trend_trade.csv"), pd.read_csv(f"{repo}/risultati/rsi2_trend_mesi.csv", index_col=0, parse_dates=True)
f = lambda v, d=1: "–" if pd.isna(v) else f"{100 * v + 0.0:+.{d}f}%".replace(".", ",").replace("-", "−")
pc = lambda v, d=0: f(v, d).lstrip("+")
e = lambda v: (f"{v:,.2f} €" if abs(v) < 1000 else f"{v:,.0f} €").replace(",", "X").replace(".", ",").replace("X", ".").replace("-", "−")
n = lambda v: "–" if pd.isna(v) else f"{v:.2f}".replace(".", ",").replace("-", "−")
CF, CA, DD, FZ = "Capitale finale (€)", "Rendimento annuo composto (CAGR)", "Max drawdown", "Chiusure forzate ESMA"
DA, TRE, ANNO = "2003-12-11", "2023-12-11", "2025-12-11"
g = lambda c, d=TRE, k=50: W[(W.prova == "base") & (W.rischio_rsi == c[0]) & (W.rischio_trend == c[1]) & (W.da == d) & (W.capitale == k)].iloc[0]
SOLO, CH, PR, TR = (.02, 0), (.02, .02), (.01, .02), (0, .02)
ea = lambda p, c, k=50: next(x for x in E if x["prova"] == p and (x["rsi"], x["trend"]) == c and x["capitale"] == k)
sh = lambda c: W[(W.prova == "ordine") & (W.rischio_rsi == c[0]) & (W.rischio_trend == c[1])]
oro, rame = ({c: T[(T.rischio_rsi == c[0]) & (T.rischio_trend == c[1]) & (T.strat == "TREND") & (T.sym == s)].pnl.sum() for c in (CH, PR)} for s in ("XAUUSD", "XCUUSD"))
assert min(oro.values()) > 0 > max(rame.values())
# le frasi del testo valgono solo se restano vere queste condizioni
assert g(CH)[FZ] == 1 and g(CH)["Data chiusura forzata"] == "07/04/2025" and g(CH)[CF] < g(PR)[CF] < g(SOLO)[CF] and g(PR)[FZ] == g(PR, DA)[FZ] == 0 and g(CH, DA)[FZ] == 6
assert (sh(CH)[FZ] > 0).all() and 0 < (sh(SOLO)[FZ] > 0).mean() < .5 and g(SOLO, TRE, 10000)[FZ] == 1 and g(TR, ANNO)[CF] < 50 and all(x["doppi"] == 0 for x in E)
o = ["# RSI(2) + trend su oro e rame: Expert Advisor e metriche", "", "**File:** `mql4/RSI2_TREND.mq4`. **Conto:** 50 €, 11/12/2023 – 10/12/2026. **Costi:** spread, slippage e swap, con lotti minimi, margine ESMA e chiusura forzata.", "",
     "> Non è una consulenza finanziaria: sono risultati passati di un backtest.", "", "**Le due strategie, solo acquisti:**", "",
     "- **RSI(2)** su 11 indici, oro e rame: compra se l'RSI a 2 periodi chiude sotto 10 con il prezzo sopra la media a 200 giorni; vende dopo la prima chiusura sopra la media a 5 giorni.",
     "- **Trend Donchian 55/20** su oro e rame: compra se la chiusura supera il massimo dei 55 giorni prima; vende se scende sotto il minimo dei 20 giorni prima.", "",
     "## In breve", "", f"- **Come richiesto (2% a trade su entrambe):** 50 € → {e(g(CH)[CF])}, calo massimo del {pc(-g(CH)[DD])} e una chiusura forzata il 07/04/2025.",
     f"- **Con 50 € aggiungere il trend peggiora il risultato:** RSI(2) da sola al 2% arrivava a {e(g(SOLO)[CF])}. Il trend sull'oro guadagna ({e(oro[CH])}) e sul rame perde ({e(rame[CH])}), ma soprattutto occupa margine e fa scattare la chiusura forzata nel crollo di aprile 2025.",
     f"- **Versione più equilibrata (RSI(2) all'1%, trend al 2%):** 50 € → {e(g(PR)[CF])}, calo del {pc(-g(PR)[DD])} e nessuna chiusura forzata. Le impostazioni sono in `mql4/RSI2_TREND_prudente.set`.", "",
     "## Metriche degli ultimi 3 anni, 50 €", "", "| Metrica | RSI(2) 2%, senza trend | **Come richiesto: RSI(2) 2% + trend 2%** | Equilibrata: RSI(2) 1% + trend 2% | Solo trend 2% |", "|---|---|---|---|---|"]
col = [g(c) for c in (SOLO, CH, PR, TR)]
fuori = {"prova", "rischio_rsi", "rischio_trend", "da", "capitale", "seme", "Costi / guadagno lordo", "Giorni con posizioni aperte"}
for k in W.columns:
    if k not in fuori:
        o.append(f"| {k} | " + " | ".join((str(m[k]) if isinstance(m[k], str) and m[k] else "–") if k.startswith("Data") else str(int(m[k])) if k.startswith(("Saltati", "Trade RSI2", "Trade TREND")) else M.fmt(k, m[k]).replace("-", "−") for m in col) + " |")
o.append("| **Finale dell'EA nell'emulatore** | " + " | ".join(e(ea("normale", c)["finale"]) for c in (SOLO, CH, PR)) + " | – |")
o += ["", "## Ultimo anno e 23 anni", "", "Conti nuovi da 50 €.", "", "| Rischio RSI(2) / trend | Ultimo anno | 3 anni | Calo 3 anni | 23 anni | Rend. annuo 23 anni | Calo 23 anni | Chiusure forzate 23 anni |", "|" + "---|" * 8]
for c in (SOLO, (.02, .01), CH, PR, (.01, .01), (.005, .01), TR):
    b = "**" if c in (CH, PR) else ""
    o.append(f"| {b}{pc(c[0], 1)} / {pc(c[1], 1)}{b} | {e(g(c, ANNO)[CF])} | {e(g(c)[CF])} | {pc(g(c)[DD])} | {e(g(c, DA)[CF])} | {f(g(c, DA)[CA])} | {pc(g(c, DA)[DD])} | {g(c, DA)[FZ]} |")
o += ["", f"Nell'ultimo anno il trend ha perso: da solo 50 € → {e(g(TR, ANNO)[CF])}, con 3 trade tutti in perdita. Il conto aperto l'11/12/2025 non entra nei trend già in corso, come fa l'EA.", "",
      "## Anno per anno", "", "| Periodo | RSI(2) 2% | RSI(2) 2% + trend 2% | RSI(2) 1% + trend 2% |", "|---|---|---|---|"]
fin = pd.concat([pd.DataFrame(50.0, index=[pd.Timestamp("2023-12-10")], columns=Q.columns), Q])
tappe = [("11/12/2023 – fine 2024", "2023-12-10", "2024-12-31"), ("2025", "2024-12-31", "2025-12-31"), ("2026 fino al 10/12", "2025-12-31", "2026-12-31")]
for t, a, b in tappe:
    o.append(f"| {t} | " + " | ".join(f"{f(fin.loc[b, c] / fin.loc[a, c] - 1)} ({e(fin.loc[b, c])})" for c in Q.columns) + " |")
o += ["", "## Quanto porta ogni strumento", "", "| Strumento | Strategia | Trade (2% + 2%) | Guadagno (2% + 2%) | Trade (1% + 2%) | Guadagno (1% + 2%) |", "|---|---|---|---|---|---|"]
z = {c: T[(T.rischio_rsi == c[0]) & (T.rischio_trend == c[1])].groupby(["strat", "sym"]).pnl.agg(["size", "sum"]) for c in (CH, PR)}
for k in z[PR]["sum"].sort_values(ascending=False).index.union(z[CH].index, sort=False):
    v = lambda c: f"{z[c]['size'][k]} | {e(z[c]['sum'][k])}" if k in z[c].index else "0 | 0,00 €"
    o.append(f"| {R.NOMI[k[1]]} | {'RSI(2)' if k[0] == 'RSI2' else 'Trend'} | {v(CH)} | {v(PR)} |")
o += ["", "## Perché il 2% è fragile", "", "Con 13 strumenti legati fra loro il conto usa quasi tutto il margine. Quando più trade partono lo stesso giorno, chi arriva primo prende il margine rimasto. Ho rifatto i 3 anni cambiando solo quell'ordine, 40 volte:", "",
      "| Rischio RSI(2) / trend | Peggiore | Mediano | Migliore | Con chiusura forzata |", "|---|---|---|---|---|"]
for c in (SOLO, CH, PR):
    h = sh(c)
    o.append(f"| {pc(c[0])} / {pc(c[1])} | {e(h[CF].min())} | {e(h[CF].median())} | {e(h[CF].max())} | {pc((h[FZ] > 0).mean())} |")
o += ["", f"Anche il +67,2% l'anno di RSI(2) da sola è quindi in parte fortuna: nel {pc((sh(SOLO)[FZ] > 0).mean())} dei casi lo stesso conto subiva la chiusura forzata, e con 10.000 € succede già nell'ordine normale ({f(g(SOLO, TRE, 10000)[CA])} l'anno).", "",
      "## Prova dell'Expert Advisor", "", "Il vero file `.mq4` in un emulatore di MT4, sui prezzi a 5 minuti dei 13 strumenti, con spread e swap.", "", "| Prova (50 €) | Rischio | Finale EA | Finale backtest | Trade uguali |", "|---|---|---|---|---|"]
for c in (SOLO, CH, PR):
    x = ea("normale", c)
    o.append(f"| Normale | {pc(c[0])} / {pc(c[1])} | {e(x['finale'])} | {e(x['finale_python'])} | {x['comuni']} su {x['python']} |")
for t, k in (("Terminale riavviato spesso", "riavvii"), ("Terminale spesso occupato", "occupato"), ("Entra 60 minuti dopo l'apertura", "ritardo 60 minuti")):
    o.append(f"| {t} | 1% / 2% | {e(ea(k, PR)['finale'])} | – | – |")
o += ["", "L'EA **non è stato compilato in MetaEditor** né provato su un vero MT4.", "", "### Con i lotti minimi di un normale broker MT4", "", "Il backtest usa micro-contratti (0,01 di indice, 0,01 once d'oro). Molti broker MT4 partono da 0,1 contratti di indice e 1 oncia d'oro; per il rame ho ipotizzato 100 libbre.", "",
      "| Capitale | Rischio | Finale in 3 anni | Trade aperti | Strumenti usati | Calo max | Chiusure forzate |", "|" + "---|" * 7]
for c in (CH, PR):
    for k in (50, 1000, 5000):
        x = ea("broker normale", c, k)
        o.append(f"| {e(k) if k >= 1000 else str(k) + ' €'} | {pc(c[0])} / {pc(c[1])} | {e(x['finale'])} | {x['trade']} | {x['strumenti']} su 13 | {pc(x['calo_max'])} | {x['forzate']} |")
o += ["", "Con 50 € su un broker così la strategia non è quella del backtest: la maggior parte dei trade viene saltata.", "", "## Come usarlo", "", "1. Copia `RSI2_TREND.mq4` in `MQL4/Experts` e compilalo in MetaEditor (F7).",
      "2. Apri un grafico per ognuno dei 13 strumenti e attacca l'EA a tutti, con le stesse impostazioni. Il timeframe non conta.", "3. Le impostazioni predefinite sono 2% e 2%, come richiesto. Per la versione equilibrata premi *Carica* e scegli `RSI2_TREND_prudente.set`.",
      "4. Se il tuo broker chiama oro o rame in un altro modo, aggiungi il nome in `SimboliTrend`.", "5. Servono almeno 300 candele giornaliere per ogni strumento: scorri indietro il grafico D1.", "6. Usa un broker con chiusura giornaliera alle 17:00 di New York (server GMT+2/+3). Se ci sono candele di domenica l'EA mostra un avviso.",
      "7. Prova prima su un conto demo.", "", "## Limiti", "", "- **Senno di poi:** strumenti e strategia di trend sono scelti perché hanno guadagnato proprio in questi anni. Con i 13 strumenti scelti a fine 2023, RSI(2) al 2% finiva a 15,02 € (vedi [INDICI_METALLI.md](INDICI_METALLI.md)).",
      f"- **Pochi trade di trend:** {g(CH)['Trade TREND']} in 3 anni. Guadagna solo sull'oro ({e(oro[CH])}); sul rame perde ({e(rame[CH])}).", "- **Nessuno stop:** le uscite si decidono solo alla chiusura giornaliera.", "",
      "Per riprodurre: `python scripts/rsi2_trend.py dati/ . <cartella_lavoro>` e `python scripts/report_rsi2_trend.py .`"]
open(f"{repo}/RSI2_TREND.md", "w").write("\n".join(o) + "\n")
print("\n".join(o))
