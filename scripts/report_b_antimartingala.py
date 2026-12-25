"""Scrive B_ANTIMARTINGALA.md dai risultati di b_antimartingala.py. Uso: python scripts/report_b_antimartingala.py <cartella_repo>"""
import os, sys
import pandas as pd

sys.path.insert(0, os.path.dirname(__file__))
import metriche as M  # noqa: E402
from b_antimartingala import VAR  # noqa: E402

repo = sys.argv[1]
X, Y, S = (pd.read_csv(f"{repo}/risultati/b_antimartingala{s}.csv") for s in ("", "_anni", "_dipendenza"))
CF, DD, PF, FZ = "Capitale finale (€)", "Max drawdown", "Profit factor", "Chiusure forzate ESMA"
n2 = lambda v: f"{v:.2f}".replace(".", ",")
pc = lambda v, d=0: f"{100 * v + 0.0:.{d}f}%".replace(".", ",").replace("-", "−")
p1 = lambda v: f"{100 * v + 0.0:+.1f}%".replace(".", ",").replace("-", "−")
e = lambda v: (f"{v:,.2f} €" if abs(v) < 1000 else f"{v:,.0f} €").replace(",", "X").replace(".", ",").replace("X", ".").replace("-", "−")
T5, T3, A1, L = "2021-12-11", "2023-12-11", "2025-12-11", "2004-12-11"
g = lambda v, d=T5, c=50: X[(X.variante == v) & (X.da == d) & (X.capitale == c)].iloc[0]
AUM = ("morbida", "classica", "paroli", "doppia", "curva")
# le frasi del testo valgono solo se restano vere queste condizioni
assert max(VAR, key=lambda v: g(v)[CF]) == "paroli" and all(g(v, L)[CF] < 200 for v in AUM) and max(VAR, key=lambda v: g(v)[PF]) == max(VAR, key=lambda v: g(v, L)[CF]) == "fisso"
assert g("paroli", T5, 10000)[CF] < g("fisso", T5, 10000)[CF] and all(g(v, L)[FZ] >= 4 for v in AUM)
F, A = g("fisso"), g("paroli")
o = ["# Strategia B al 4% con antimartingala", "", "**Strategia:** RSI(2) sotto 15 sopra la media a 100 giorni, uscita con RSI(2) sopra 70, su Nasdaq 100 e S&P 500. **Costi** inclusi, micro-contratti da 0,01, margine ESMA, conto da 50 €.", "",
     "> Non è una consulenza finanziaria: sono risultati passati di un backtest.", "", "## In breve", "",
     f"- **Negli ultimi 5 anni la più redditizia è la Paroli:** {e(A[CF])} contro {e(F[CF])} del rischio fisso. Ma con un calo del {pc(-A[DD])} e {A[FZ]} chiusure forzate.",
     f"- **Su 22 anni tutte le varianti che aumentano il rischio distruggono il conto:** la Paroli porta 50 € a {e(g('paroli', L)[CF])}, il rischio fisso a {e(g('fisso', L)[CF])}.",
     f"- **Il rischio fisso al 4% resta il migliore:** profit factor più alto ({n2(F[PF])}) e nessuna chiusura forzata.", "", "## Le varianti, 5 anni", "",
     "| Variante | Finale | Rend. annuo | Calo massimo | Profit factor | Sharpe | Trade | Rischio medio | Chiusure forzate |", "|" + "---|" * 9]
for v, (t, _) in VAR.items():
    m = g(v); o.append(f"| {t} | {e(m[CF])} | {p1(m['Rendimento annuo composto (CAGR)'])} | {pc(m[DD])} | {n2(m[PF])} | {n2(m.Sharpe)} | {m.Trade} | {pc(m['Rischio medio chiesto'], 1)} | {m[FZ]} |")
o += ["", "## Altri periodi e capitali", "", "| Variante | Ultimo anno | 3 anni | 5 anni | 5 anni da 100 € | 5 anni da 10.000 € | 22 anni | Calo 22 anni | Chiusure forzate 22 anni |", "|" + "---|" * 9]
for v, (t, _) in VAR.items():
    o.append(f"| {t} | " + " | ".join(e(g(v, d, c)[CF]) for d, c in ((A1, 50), (T3, 50), (T5, 50), (T5, 100), (T5, 10000), (L, 50))) + f" | {pc(g(v, L)[DD])} | {g(v, L)[FZ]} |")
o += ["", "## Anno per anno, 5 anni", "", "Il 2021 parte dall'11/12, il 2026 arriva al 10/12.", "", "| Variante | 2021 | 2022 | 2023 | 2024 | 2025 | 2026 |", "|" + "---|" * 7]
for v, (t, _) in VAR.items():
    y = [50.0] + [Y[(Y.variante == v) & (Y.da == T5)].iloc[0][str(a)] for a in range(2021, 2027)]
    o.append(f"| {t} | " + " | ".join(f"{p1(b / a - 1)} ({e(b)})" for a, b in zip(y, y[1:])) + " |")
S = S.set_index("caso"); w, l = S.loc["dopo una vincita"], S.loc["dopo una perdita"]
o += ["", "## Perché non aiuta", "", f"L'antimartingala funziona se le vincite arrivano in serie. Qui no: dopo una vincita il trade seguente vince nel {pc(w.vincenti)} dei casi, dopo una perdita nel {pc(l.vincenti)} ({int(w.trade + l.trade)} trade in 22 anni). Il guadagno medio, prima dei costi, è perfino più basso dopo una vincita: {n2(w.media_atr)} ATR contro {n2(l.media_atr)}.", "",
      "In più la strategia vince circa 8 volte su 10: la posizione è quasi sempre ingrandita proprio quando arriva la perdita, e Nasdaq e S&P 500 perdono insieme.", "",
      "Confronto con un rischio fisso uguale al rischio medio di ogni variante, 5 anni. Con 10.000 € il lotto minimo non conta più:", "", "| Variante | Finale 50 € | Fisso a pari rischio | Finale 10.000 € | Fisso a pari rischio |", "|" + "---|" * 5]
for v, (t, _) in VAR.items():
    if v != "fisso":
        o.append(f"| {t} | {e(g(v)[CF])} | {e(g('pari ' + v)[CF])} | {e(g(v, T5, 10000)[CF])} | {e(g('pari ' + v, T5, 10000)[CF])} |")
o += ["", "Con 10.000 € nessuna variante batte il rischio fisso a pari rischio medio.", "", "## Metriche complete, 5 anni", "", "| Metrica | Fisso 4% | Paroli |", "|---|---|---|"]
assert all(g(v, T5, 10000)[CF] < g("pari " + v, T5, 10000)[CF] for v in VAR if v != "fisso")
for k in X.columns:
    if k not in ("variante", "rischio", "da", "capitale", "Costi / guadagno lordo", "Giorni con posizioni aperte", "Rischio medio chiesto"):
        o.append(f"| {k} | " + " | ".join((m[k] if isinstance(m[k], str) else "–") if k.startswith("Data") else str(int(m[k])) if k.startswith(("Saltati", "Chiusure")) else M.fmt(k, m[k]).replace("-", "−") for m in (F, A)) + " |")
o += ["", "Per riprodurre: `python scripts/pf_conto.py dati/ .`, `python scripts/b_antimartingala.py dati/ .` e `python scripts/report_b_antimartingala.py .`"]
open(f"{repo}/B_ANTIMARTINGALA.md", "w").write("\n".join(o) + "\n")
print("\n".join(o))
