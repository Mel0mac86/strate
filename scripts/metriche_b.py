"""Metriche complete della strategia B di PROFIT_FACTOR.md (RSI(2) < 15 sopra SMA100, uscita RSI > 70, Nasdaq + S&P 500), conto da 50 EUR.
Scrive METRICHE_B.md. Uso: python scripts/metriche_b.py <cartella_dati> <cartella_repo>"""
import os, sys
import pandas as pd

sys.path.insert(0, os.path.dirname(__file__))
import backtest as B  # noqa: E402
import conto_50euro as C  # noqa: E402
import costs as K  # noqa: E402
import metriche as M  # noqa: E402
import pf_conto as Q  # noqa: E402
import rsi2_tutti as R  # noqa: E402
import verifica_storica as V  # noqa: E402

G, FINE, T5, DA = V.G, Q.FINE, Q.T5, Q.DA
data, repo = sys.argv[1:3]
SY = {"NAS100": "Nasdaq 100", "SPX500": "S&P 500"}
G["D"] = {s: B.carica_daily(data, s)["2003":FINE] for s in list(SY) + R.CAMBI}
G["pct"] = {s: K.COSTO_LATO[s] / G["D"][s].close[V.T_SCELTA:V.T1].mean() for s in SY}
V.costi("pct")
IT = [i for s in SY for i in Q._intenti(("B", s))[1]]


def conto(rischio, da, cap=50.0):
    C.INIZIO, C.FINE = da, FINE
    it = sorted([{**i, "rischio": rischio} for i in IT if i["d_in"] >= da], key=lambda i: (i["d_in"], i["sym"]))
    c = R.Conto({s: d[da - pd.Timedelta(days=30):] for s, d in G["D"].items()}, "micro", 1, cap)
    eq = pd.concat([pd.Series({da - pd.Timedelta(days=1): cap}), c.esegui(it)])
    T = pd.DataFrame(c.trades)
    return {**M.metriche_conto(eq, cap), **M.metriche_trade(T), "Saltati per lotto minimo": c.stat["saltati_minimo"], "Saltati per margine": c.stat["saltati_margine"], "Chiusure forzate ESMA": c.stat["chiusure_forzate"]}, T, eq


e = lambda v: (f"{v:,.2f} €" if abs(v) < 1000 else f"{v:,.0f} €").replace(",", "X").replace(".", ",").replace("X", ".").replace("-", "−")
pc = lambda v: f"{100 * v + 0.0:+.1f}%".replace(".", ",").replace("-", "−")
n2 = lambda v: f"{v:.2f}".replace(".", ",") if v != float("inf") else "nessuna perdita"
pf = lambda p: p[p > 0].sum() / -p[p <= 0].sum() if (p <= 0).any() else float("inf")
RI = (.02, .04)
ris = {r: conto(r, T5) for r in RI}
X = pd.read_csv(f"{repo}/risultati/cerca_pf_conto.csv")
for r in RI:      # deve ridare i numeri gia' pubblicati
    x = X[(X.strategia == "B") & (X.rischio == r) & (X.da == "2021-12-11") & (X.capitale == 50)].iloc[0]
    assert abs(x["Capitale finale (€)"] - ris[r][0]["Capitale finale (€)"]) < 1e-6 and x.Trade == ris[r][0]["Trade"]
o = ["# Strategia B: metriche complete", "", "**RSI(2) su Nasdaq 100 e S&P 500, solo acquisti.** Compra se l'RSI a 2 periodi chiude sotto 15 con il prezzo sopra la media a 100 giorni; vende quando l'RSI chiude sopra 70. Nessuno stop.", "",
     "**Conto:** 50 €, 11/12/2021 – 10/12/2026, costi inclusi, lotti minimi da micro-contratto (0,01), margine ESMA.", "", "> Non è una consulenza finanziaria: sono risultati passati di un backtest.", "",
     "## Conto e trade, 5 anni", "", "| Metrica | Rischio 2% | Rischio 4% |", "|---|---|---|"]
for k in ris[.02][0]:
    if k not in ("Costi / guadagno lordo", "Giorni con posizioni aperte"):
        o.append(f"| {k} | " + " | ".join(str(int(ris[r][0][k])) if k.startswith(("Saltati", "Chiusure")) else M.fmt(k, ris[r][0][k]).replace("-", "−") for r in RI) + " |")
def anni(ris, da):
    out = ["| Anno | Trade | Rendimento 2% | Capitale 2% | Rendimento 4% | Capitale 4% |", "|" + "---|" * 6]
    f = {r: pd.concat([pd.Series({da - pd.Timedelta(days=1): 50.0}), ris[r][2].resample("YE").last()]) for r in RI}
    for i in range(1, len(f[.02])):
        y = f[.02].index[i].year
        out.append(f"| {y} | {int((ris[.04][1].entrata.dt.year == y).sum())} | " + " | ".join(f"{pc(f[r].iloc[i] / f[r].iloc[i - 1] - 1)} | {e(f[r].iloc[i])}" for r in RI) + " |")
    return out
o += ["", "## Anno per anno, 5 anni", "", "Il 2021 parte dall'11/12, il 2026 arriva al 10/12. I trade sono contati nell'anno di ingresso, con rischio 4%.", ""] + anni(ris, T5)
o += ["", "## Per strumento, 5 anni", "", "| Strumento | Rischio | Trade | Vincenti | Profit factor | Guadagno |", "|" + "---|" * 6]
for s, n in SY.items():
    for r in RI:
        p = ris[r][1][ris[r][1].sym == s].pnl
        o.append(f"| {n} | {r:.0%} | {len(p)} | {(p > 0).mean():.0%} | {n2(pf(p))} | {e(p.sum())} |")
o += ["", "## I 5 trade peggiori, rischio 2%", "", "| Strumento | Ingresso | Uscita | Risultato |", "|---|---|---|---|"]
for _, t in ris[.02][1].nsmallest(5, "pnl").iterrows():
    o.append(f"| {SY[t.sym]} | {t.entrata:%d/%m/%Y} | {t.uscita:%d/%m/%Y} | {e(t.pnl)} |")
o += ["", "## Altri periodi e capitali", "", "| Periodo | Capitale | Rischio | Finale | Rend. annuo | Calo massimo | Trade | Vincenti | Profit factor | Chiusure forzate |", "|" + "---|" * 10]
lun = {}
for t, da in (("Ultimo anno", Q.ANNO), ("3 anni", Q.TRE), ("5 anni", T5), ("22 anni", DA)):
    for cap in (50.0, 100.0):
        for r in RI:
            z = conto(r, da, cap); m = z[0]
            if da == DA and cap == 50: lun[r] = z
            o.append(f"| {t} | {cap:.0f} € | {r:.0%} | {e(m['Capitale finale (€)'])} | {pc(m['Rendimento annuo composto (CAGR)'])} | {pc(m['Max drawdown'])} | {m['Trade']} | {m['Win rate']:.0%} | {n2(m['Profit factor'])} | {m['Chiusure forzate ESMA']} |")
o += ["", "## Anno per anno, 22 anni", "", "Conto da 50 € aperto l'11/12/2004.", ""] + anni(lun, DA)
o += ["", "## Limiti", "", "- La strategia è stata scelta perché ha avuto un profit factor alto proprio in questi 5 anni: prima era 1,90 (vedi [PROFIT_FACTOR.md](PROFIT_FACTOR.md)).", "- Nasdaq e S&P 500 si muovono insieme: spesso le due posizioni perdono lo stesso giorno.",
      "- Senza stop, una caduta improvvisa può costare molto più del rischio impostato.", "- Con 50 € si apre spesso il lotto minimo, quindi il rischio vero può superare il 2%.", "", "Per riprodurre: `python scripts/metriche_b.py dati/ .`"]
open(f"{repo}/METRICHE_B.md", "w").write("\n".join(o) + "\n")
print("\n".join(o))
