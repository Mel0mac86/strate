"""Scrive B_MARTINGALA.md dai risultati di b_antimartingala.py martingala e b_martingala_finestre.py. Uso: python scripts/report_b_martingala.py <cartella_repo>"""
import os, sys
import pandas as pd

sys.path.insert(0, os.path.dirname(__file__))
import metriche as M  # noqa: E402
from b_antimartingala import MART  # noqa: E402

repo = sys.argv[1]
X, Y, S, W, T = (pd.read_csv(f"{repo}/risultati/b_martingala{s}.csv") for s in ("", "_anni", "_dipendenza", "_finestre", "_molt"))
CF, DD, PF, FZ = "Capitale finale (€)", "Max drawdown", "Profit factor", "Chiusure forzate ESMA"
n2 = lambda v: f"{v:.2f}".replace(".", ",").replace("-", "−")
pc = lambda v, d=0: f"{100 * v + 0.0:.{d}f}%".replace(".", ",").replace("-", "−")
p1 = lambda v: f"{100 * v + 0.0:+.1f}%".replace(".", ",").replace("-", "−")
e = lambda v: (f"{v:,.2f} €" if abs(v) < 1000 else f"{v:,.0f} €").replace(",", "X").replace(".", ",").replace("X", ".").replace("-", "−")
T5, T3, A1, L = "2021-12-11", "2023-12-11", "2025-12-11", "2004-12-11"
g = lambda v, d=T5, c=50: X[(X.variante == v) & (X.da == d) & (X.capitale == c)].iloc[0]
w5 = W[W.capitale == 50]
def fin(v, r=.04):
    x = w5[(w5.variante == v) & (w5.rischio == r)].set_index("da"); f = w5[(w5.variante == "fisso") & (w5.rischio == .04)].set_index("da")
    return {"med": x.finale.median(), "min": x.finale.min(), "max": x.finale.max(), "sotto": (x.finale < 50).mean(), "calo": x.calo.min(), "fz": (x.forzate > 0).mean(), "batte": (x.finale > f.finale).mean(), "n": len(x)}
F, C, U = fin("fisso"), fin("classica"), fin("limitata")
t5 = T[T.da == T5]
feb = t5[t5.entrata == "2025-02-24"]
perdita = -feb.pnl.sum() / feb.capitale_entrata.max()
# le frasi del testo valgono solo se restano vere queste condizioni
assert max(MART, key=lambda v: g(v)[CF]) == "classica" and g("classica")[CF] == g("infinita")[CF] and C["med"] < F["med"] and F["fz"] == U["fz"] == F["sotto"] == U["sotto"] == 0
assert (t5.nsmallest(5, "atr").molt == 1).all() and len(feb) == 2 and all(g(v)[FZ] == 0 for v in MART) and U["batte"] > .8
o = ["# Strategia B al 4% con martingala", "", "**Strategia:** RSI(2) sotto 15 sopra la media a 100 giorni, uscita con RSI(2) sopra 70, su Nasdaq 100 e S&P 500. **Costi** inclusi, micro-contratti da 0,01, margine ESMA, conto da 50 €.", "",
     "> Non è una consulenza finanziaria: sono risultati passati di un backtest.", "", "## In breve", "",
     f"- **Negli ultimi 5 anni vince la martingala classica:** {e(g('classica')[CF])} contro {e(g('fisso')[CF])} del rischio fisso, con un calo simile e nessuna chiusura forzata.",
     f"- **Ma è stata fortuna di periodo.** Su {C['n']} periodi di 5 anni dal 2004 a oggi, la classica subisce almeno una chiusura forzata nel {pc(C['fz'])} dei casi e nel {pc(C['sotto'])} finisce sotto i 50 € iniziali. Il risultato mediano è più basso del rischio fisso: {e(C['med'])} contro {e(F['med'])}.",
     f"- **L'unica che regge è la limitata (un solo raddoppio, massimo 8%):** batte il rischio fisso nell'{pc(U['batte'])} dei periodi e non ha chiusure forzate, ma arriva a un calo dell'{pc(-U['calo'])}.", "", "## Le varianti, ultimi 5 anni", "",
     "| Variante | Finale | Rend. annuo | Calo massimo | Profit factor | Sharpe | Trade | Rischio medio | Chiusure forzate |", "|" + "---|" * 9]
for v, (t, _) in MART.items():
    m = g(v); o.append(f"| {t} | {e(m[CF])} | {p1(m['Rendimento annuo composto (CAGR)'])} | {pc(m[DD])} | {n2(m[PF])} | {n2(m.Sharpe)} | {m.Trade} | {pc(m['Rischio medio chiesto'], 1)} | {m[FZ]} |")
o += ["", "La versione senza tetto dà lo stesso risultato della classica: le perdite di fila non sono mai state abbastanza da fare la differenza, e oltre un certo punto è il margine a limitare la posizione.", "",
      f"## La prova su {C['n']} periodi di 5 anni", "", "Un conto nuovo da 50 € aperto ogni mese, dal dicembre 2004 al dicembre 2021, e tenuto 5 anni. I periodi si sovrappongono, quindi non sono prove indipendenti.", "",
      "| Variante | Finale mediano | Peggiore | Migliore | Sotto i 50 € | Calo peggiore | Con chiusura forzata | Batte il fisso 4% |", "|" + "---|" * 8]
for n, z in [(MART[v][0], fin(v)) for v in MART if v != "infinita"] + [("Rischio fisso 5%", fin("fisso", .05)), ("Rischio fisso 6%", fin("fisso", .06))]:
    o.append(f"| {n} | {e(z['med'])} | {e(z['min'])} | {e(z['max'])} | {pc(z['sotto'])} | {pc(z['calo'])} | {pc(z['fz'])} | {'–' if n == MART['fisso'][0] else pc(z['batte'])} |")
o += ["", "## A quale rischio sono capitate le perdite", "", "Martingala classica, ultimi 5 anni:", "", "| Moltiplicatore | Rischio | Trade | Vincenti | Guadagno |", "|" + "---|" * 5]
for m, x in t5.groupby("molt"):
    o.append(f"| ×{m:.0f} | {4 * m:.0f}% | {len(x)} | {pc((x.pnl > 0).mean())} | {e(x.pnl.sum())} |")
x22 = T[(T.da == L)].nsmallest(1, "atr").iloc[0]
alti = t5[t5.molt >= 4]
o += ["", f"Tutte e cinque le perdite peggiori sono arrivate a rischio base, e i {len(alti)} trade a ×4 e ×8 hanno vinto tutti. Il 24 febbraio 2025 le due posizioni a rischio base sono costate insieme circa il {pc(perdita)} del conto. Con un solo raddoppio lo stesso colpo sarebbe costato circa il doppio, o la chiusura forzata.", "",
      f"Nel gennaio 2008 è andata così: la perdita peggiore in 22 anni ({n2(x22.atr)} ATR sul Nasdaq) è arrivata a ×{x22.molt:.0f}, e il conto è stato chiuso dal broker.", ""]
assert (alti.pnl > 0).all() and x22.entrata == "2008-01-02" and "forzata" in x22.motivo
S = S.set_index("caso"); w, l = S.loc["dopo una vincita"], S.loc["dopo una perdita"]
o += ["## C'è un vantaggio vero?", "", f"Dopo una perdita il trade seguente ha reso in media {n2(l.media_atr)} ATR, dopo una vincita {n2(w.media_atr)} ({int(l.trade)} e {int(w.trade)} trade in 22 anni, prima dei costi). La differenza aiuta la martingala, ma con così pochi casi può essere caso: la percentuale di vincite è quasi uguale ({pc(l.vincenti)} e {pc(w.vincenti)}).", "",
      "## Altri periodi e capitali", "", "| Variante | Ultimo anno | 3 anni | 5 anni | 5 anni da 100 € | 5 anni da 10.000 € | 22 anni | Calo 22 anni | Chiusure forzate 22 anni |", "|" + "---|" * 9]
for v, (t, _) in MART.items():
    o.append(f"| {t} | " + " | ".join(e(g(v, d, c)[CF]) for d, c in ((A1, 50), (T3, 50), (T5, 50), (T5, 100), (T5, 10000), (L, 50))) + f" | {pc(g(v, L)[DD])} | {g(v, L)[FZ]} |")
o += ["", "## Anno per anno, 5 anni", "", "Il 2021 parte dall'11/12, il 2026 arriva al 10/12.", "", "| Variante | 2021 | 2022 | 2023 | 2024 | 2025 | 2026 |", "|" + "---|" * 7]
for v, (t, _) in MART.items():
    y = [50.0] + [Y[(Y.variante == v) & (Y.da == T5)].iloc[0][str(a)] for a in range(2021, 2027)]
    o.append(f"| {t} | " + " | ".join(f"{p1(b / a - 1)} ({e(b)})" for a, b in zip(y, y[1:])) + " |")
o += ["", "## Metriche complete, 5 anni", "", "| Metrica | Fisso 4% | Limitata (massimo 8%) | Classica (massimo 32%) |", "|---|---|---|---|"]
for k in X.columns:
    if k not in ("variante", "rischio", "da", "capitale", "Costi / guadagno lordo", "Giorni con posizioni aperte", "Rischio medio chiesto", "Data chiusura forzata"):
        o.append(f"| {k} | " + " | ".join(str(int(g(v)[k])) if k.startswith(("Saltati", "Chiusure")) else M.fmt(k, g(v)[k]).replace("-", "−") for v in ("fisso", "limitata", "classica")) + " |")
o += ["", "Per riprodurre: `python scripts/b_antimartingala.py dati/ . martingala`, `python scripts/b_martingala_finestre.py dati/ .` (circa 2 minuti) e `python scripts/report_b_martingala.py .`"]
open(f"{repo}/B_MARTINGALA.md", "w").write("\n".join(o) + "\n")
print("\n".join(o)); print(perdita, 1 - g("limitata", L)[DD])
