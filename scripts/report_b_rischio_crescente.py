"""Scrive B_RISCHIO_CRESCENTE.md dai risultati di b_rischio_crescente.py. Uso: python scripts/report_b_rischio_crescente.py <cartella_repo>"""
import os, sys
import pandas as pd

sys.path.insert(0, os.path.dirname(__file__))
import metriche as M  # noqa: E402
from b_rischio_crescente import VAR  # noqa: E402

repo = sys.argv[1]
X, Y, W = (pd.read_csv(f"{repo}/risultati/b_rischio_crescente{s}.csv") for s in ("", "_anni", "_finestre"))
CF, DD, PF, FZ = "Capitale finale (€)", "Max drawdown", "Profit factor", "Chiusure forzate ESMA"
n2 = lambda v: f"{v:.2f}".replace(".", ",").replace("-", "−")
pc = lambda v, d=0: f"{100 * v + 0.0:.{d}f}%".replace(".", ",").replace("-", "−")
p1 = lambda v: f"{100 * v + 0.0:+.1f}%".replace(".", ",").replace("-", "−")
e = lambda v: (f"{v:,.2f} €" if abs(v) < 1000 else f"{v:,.0f} €").replace(",", "X").replace(".", ",").replace("X", ".").replace("-", "−")
T5, T3, A1, L = "2021-12-11", "2023-12-11", "2025-12-11", "2004-12-11"
g = lambda v, d=T5, c=50: X[(X.variante == v) & (X.da == d) & (X.capitale == c)].iloc[0]
f4 = W[W.variante == "f4"].set_index("da")[CF]
def fin(v):
    x = W[W.variante == v].set_index("da")
    return {"med": x[CF].median(), "min": x[CF].min(), "max": x[CF].max(), "sotto": (x[CF] < 50).mean(), "calo": x[DD].min(), "fz": (x[FZ] > 0).mean(), "batte": (x[CF] > f4).mean(), "n": len(x)}
CR = ("4-5-6", "4-6-8", "4-10")
F, Z, D = fin("f4"), fin("4-5-6"), fin("4-10")
# le frasi del testo valgono solo se restano vere queste condizioni
assert g("4-5-6")[CF] > g("f4")[CF] > max(g("4-6-8")[CF], g("4-10")[CF]) and all(fin(v)["med"] < F["med"] and g(v, L)[CF] < g("f4", L)[CF] and g(v, L)[FZ] >= 4 for v in CR)
assert F["fz"] == F["sotto"] == fin("4-3-2")["fz"] == fin("2-3-4")["fz"] == 0 and g("4-10")[FZ] == 1
o = ["# Strategia B: rischiare di più quando il conto cresce", "", "**Strategia:** RSI(2) sotto 15 sopra la media a 100 giorni, uscita con RSI(2) sopra 70, su Nasdaq 100 e S&P 500. **Conto:** 50 €, costi inclusi, micro-contratti da 0,01, margine ESMA.", "",
     "Il rischio sale quando il conto supera la soglia e torna giù se il conto riscende. Le soglie sono 2 e 4 volte il capitale iniziale (100 € e 200 € partendo da 50 €).", "",
     "> Non è una consulenza finanziaria: sono risultati passati di un backtest.", "", "## In breve", "",
     f"- **Rischiare di più quando il conto cresce non conviene.** Passando al 10% da 100 €, in 5 anni si arriva a {e(g('4-10')[CF])} invece di {e(g('f4')[CF])} del 4% fisso, con un calo del {pc(-g('4-10')[DD])} e una chiusura forzata ({g('4-10')['Data chiusura forzata']}).",
     f"- **Solo l'aumento leggero (4%, 5%, 6%) guadagna di più negli ultimi 5 anni:** {e(g('4-5-6')[CF])}. Ma su {Z['n']} periodi di 5 anni batte il 4% fisso solo nel {pc(Z['batte'])} dei casi e subisce una chiusura forzata nel {pc(Z['fz'])}.",
     f"- **Fare il contrario protegge il conto:** scendendo dal 4% al 3% e al 2% si arriva a {e(g('4-3-2')[CF])}, con un calo del {pc(-g('4-3-2')[DD])} invece del {pc(-g('f4')[DD])}.", "", "## Ultimi 5 anni", "",
     "| Rischio | Finale | Rend. annuo | Calo massimo | Profit factor | Sharpe | Trade | Rischio medio | Chiusure forzate |", "|" + "---|" * 9]
for v, (t, _) in VAR.items():
    m = g(v); o.append(f"| {t} | {e(m[CF])} | {p1(m['Rendimento annuo composto (CAGR)'])} | {pc(m[DD])} | {n2(m[PF])} | {n2(m.Sharpe)} | {m.Trade} | {pc(m['Rischio medio chiesto'], 1)} | {m[FZ]} |")
o += ["", f"## La prova su {F['n']} periodi di 5 anni", "", "Un conto nuovo da 50 € aperto ogni mese, dal dicembre 2004 al dicembre 2021, e tenuto 5 anni. I periodi si sovrappongono, quindi non sono prove indipendenti.", "",
      "| Rischio | Finale mediano | Peggiore | Migliore | Sotto i 50 € | Calo peggiore | Con chiusura forzata | Batte il fisso 4% |", "|" + "---|" * 8]
for v, (t, _) in VAR.items():
    z = fin(v); o.append(f"| {t} | {e(z['med'])} | {e(z['min'])} | {e(z['max'])} | {pc(z['sotto'])} | {pc(z['calo'])} | {pc(z['fz'])} | {'–' if v == 'f4' else pc(z['batte'])} |")
y = lambda v: [50.0] + [Y[Y.variante == v].iloc[0][str(a)] for a in range(2021, 2027)]
a10, a4 = y("4-10"), y("f4")
o += ["", "## Perché non aiuta", "", f"- **La perdita arriva quando il conto è al massimo**, cioè con il rischio più alto. Nel 2025 il conto al 10% è sceso da {e(a10[4])} a {e(a10[5])}, mentre il 4% fisso è salito da {e(a4[4])} a {e(a4[5])}.",
      "- **Con il 4% fisso l'effetto composto c'è già:** se il conto raddoppia, raddoppiano anche gli euro rischiati e guadagnati.", "- **Oltre il 5–6% questa strategia è vicina al limite:** due indici che cadono insieme bastano per la chiusura forzata.", "",
      "## Altri periodi e capitali", "", "Con 100 € e 10.000 € le soglie restano a 2 e 4 volte il capitale iniziale.", "", "| Rischio | Ultimo anno | 3 anni | 5 anni | 5 anni da 100 € | 5 anni da 10.000 € | 22 anni | Calo 22 anni | Chiusure forzate 22 anni |", "|" + "---|" * 9]
assert a10[5] < a10[4] and a4[5] > a4[4]
for v, (t, _) in VAR.items():
    o.append(f"| {t} | " + " | ".join(e(g(v, d, c)[CF]) for d, c in ((A1, 50), (T3, 50), (T5, 50), (T5, 100), (T5, 10000), (L, 50))) + f" | {pc(g(v, L)[DD])} | {g(v, L)[FZ]} |")
o += ["", "Nell'ultimo anno il conto partito da 50 € non arriva a 100 €, quindi il rischio non cambia mai.", "", "## Anno per anno, 5 anni", "", "Il 2021 parte dall'11/12, il 2026 arriva al 10/12.", "", "| Rischio | 2021 | 2022 | 2023 | 2024 | 2025 | 2026 |", "|" + "---|" * 7]
for v, (t, _) in VAR.items():
    o.append(f"| {t} | " + " | ".join(f"{p1(b / a - 1)} ({e(b)})" for a, b in zip(y(v), y(v)[1:])) + " |")
S = ("f4", "4-5-6", "4-10", "4-3-2")
o += ["", "## Metriche complete, 5 anni", "", "| Metrica | " + " | ".join(VAR[v][0] for v in S) + " |", "|" + "---|" * 5]
for k in X.columns:
    if k not in ("variante", "da", "al", "capitale", "Costi / guadagno lordo", "Giorni con posizioni aperte", "Rischio medio chiesto", "Data chiusura forzata"):
        o.append(f"| {k} | " + " | ".join(str(int(g(v)[k])) if k.startswith(("Saltati", "Chiusure")) else M.fmt(k, g(v)[k]).replace("-", "−") for v in S) + " |")
o += ["", "Per riprodurre: `python scripts/pf_conto.py dati/ .`, `python scripts/b_rischio_crescente.py dati/ .` e `python scripts/report_b_rischio_crescente.py .`"]
open(f"{repo}/B_RISCHIO_CRESCENTE.md", "w").write("\n".join(o) + "\n")
print("\n".join(o))
