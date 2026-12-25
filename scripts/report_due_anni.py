"""Scrive DUE_ANNI.md dai risultati di due_anni.py. Uso: python scripts/report_due_anni.py <cartella_dati> <cartella_repo>"""
import os, sys
from itertools import permutations
from multiprocessing import Pool
import pandas as pd

sys.path.insert(0, os.path.dirname(__file__))
import due_anni as Q  # noqa: E402
import metriche as M  # noqa: E402
from due_anni import CF, DD, FZ, PF  # noqa: E402

data, repo = sys.argv[1:3]
X, Y = (pd.read_csv(f"{repo}/risultati/due_anni{s}.csv") for s in ("", "_periodi"))
n2 = lambda v: f"{v:.2f}".replace(".", ",").replace("-", "−")
pc = lambda v, d=0: f"{100 * v + 0.0:.{d}f}%".replace(".", ",").replace("-", "−")
p1 = lambda v: f"{100 * v + 0.0:+.1f}%".replace(".", ",").replace("-", "−")
e = lambda v: (f"{v:,.2f} €" if abs(v) < 1000 else f"{v:,.0f} €").replace(",", "X").replace(".", ",").replace("X", ".").replace("-", "−")
IBS, BB = ("IBS < 0.2, sopra SMA200, esce IBS > 0.8", "4 indici USA"), (Q.STRAT_B, "S&P 500 + Nasdaq")
S = {"IBS 6%": (*IBS, .06, "fisso"), "IBS 4%": (*IBS, .04, "fisso"), "B 4%": (*BB, .04, "fisso"), "B 2%": (*BB, .02, "fisso")}
Q.prepara(data, {(k[0], s) for k in S.values() for s in Q.SIM[k[1]]})


def ordine(a):
    k, seme = a
    m = Q._gira((*S[k], Q.DUE, Q.FINE, 50.0), seme=seme)
    return k, m[CF], m[FZ]


ris = {k: Q._gira((*v, Q.DUE, Q.FINE, 50.0), True) for k, v in S.items()}
with Pool(4) as p:
    Z = pd.DataFrame(p.map(ordine, [(k, s) for k in S for s in range(40)], 4), columns=["k", "f", "fz"]).groupby("k").agg(min=("f", "min"), med=("f", "median"), max=("f", "max"), fz=("fz", lambda x: (x > 0).mean()))
sel = lambda D, v: D[(D.strategia == v[0]) & (D.mercato == v[1]) & (D.rischio == v[2]) & (D.regola == v[3])]
per = lambda v, da, c=50: (lambda x: x[(x.da == da) & (x.capitale == c)].iloc[0])(sel(Y, v))
PR, A1, T5, L, DU = "2022-12-11", "2025-12-11", "2021-12-11", "2004-12-11", "2024-12-11"
X = X.sort_values(CF, ascending=False)
ok = X[(X[DD] >= -.5) & (X[FZ] == 0) & (X.Trade >= 20)].drop_duplicates(["strategia", "mercato", "regola"])
g = {k: ris[k][0] for k in S}
# le frasi del testo valgono solo se restano vere queste condizioni
assert tuple(X.iloc[0][["strategia", "mercato", "rischio", "regola"]]) == S["IBS 6%"] and tuple(ok.iloc[0][["strategia", "mercato", "rischio", "regola"]]) == S["IBS 4%"]
assert all(abs(sel(X, S[k])[CF].iloc[0] - g[k][CF]) < 1e-6 for k in S) and per(S["IBS 4%"], L)[FZ] == 8 and per(S["B 4%"], L)[FZ] == 0
o = ["# La strategia che ha guadagnato di più negli ultimi 2 anni", "", "**Conto:** 50 €, 11/12/2024 – 10/12/2026, costi inclusi, micro-contratti da 0,01, margine ESMA.", "", "> Non è una consulenza finanziaria: sono risultati passati di un backtest.", "", "## In breve", "",
     f"- **La più redditizia è IBS sui 4 indici USA** (S&P 500, Nasdaq 100, Dow Jones, Russell 2000). Con rischio 6%: 50 € → {e(g['IBS 6%'][CF])}, ma con un calo del {pc(-g['IBS 6%'][DD])}. Con rischio 4%: {e(g['IBS 4%'][CF])}, calo del {pc(-g['IBS 4%'][DD])}.",
     f"- **Quel risultato è in buona parte fortuna:** cambiando solo l'ordine dei trade dello stesso giorno, la versione al 4% finisce di solito a {e(Z.loc['IBS 4%', 'med'])} e subisce una chiusura forzata nel {pc(Z.loc['IBS 4%', 'fz'])} delle prove.",
     f"- **Su periodi lunghi non regge:** in 22 anni, al 4%, porta 50 € a {e(per(S['IBS 4%'], L)[CF])} con {per(S['IBS 4%'], L)[FZ]} chiusure forzate.",
     f"- **La strategia B al 4% negli stessi 2 anni:** {e(g['B 4%'][CF])}, profit factor {n2(g['B 4%'][PF])}, calo del {pc(-g['B 4%'][DD])}. In 22 anni {e(per(S['B 4%'], L)[CF])} senza chiusure forzate.", "",
     "## Le regole di IBS", "", "IBS dice dove chiude la candela del giorno: (chiusura − minimo) / (massimo − minimo). Vicino a 0 ha chiuso sui minimi, vicino a 1 sui massimi.", "", "- **Compra** se IBS è sotto 0,2 e il prezzo è sopra la media a 200 giorni.", "- **Vende** quando IBS supera 0,8.", "- Segnali alla chiusura giornaliera (17:00 di New York), operazione all'apertura dopo, solo acquisti, nessuno stop.", "",
     "## Come ho cercato", "", f"Tutte le varianti già provate sui 31 CFD e sui gruppi, l'ORB, i portafogli RSI(2) da 11 e 13 strumenti e la strategia B con quattro regole di martingala: {X.drop_duplicates(['strategia', 'mercato', 'regola']).shape[0]} combinazioni con almeno 20 trade e in guadagno prima dei costi, a 4 livelli di rischio (2, 4, 6 e 10%).", "",
     "## Le 10 più redditizie, senza limiti", "", "Una riga per combinazione, con il rischio che ha guadagnato di più.", "", "| Strategia | Mercato | Rischio | Finale 2 anni | Calo | PF | Trade | Chiusure forzate |", "|" + "---|" * 8]
riga = lambda x: f"| {x.strategia} | {x.mercato} | {pc(x.rischio)} | {e(x[CF])} | {pc(x[DD])} | {n2(x[PF])} | {x.Trade} | {x[FZ]} |"
o += [riga(x) for _, x in X.drop_duplicates(["strategia", "mercato", "regola"]).head(10).iterrows()]
o += ["", "## Le 10 più redditizie con calo entro il 50% e nessuna chiusura forzata", "", "| Strategia | Mercato | Rischio | Finale 2 anni | Calo | PF | Trade | Chiusure forzate |", "|" + "---|" * 8] + [riga(x) for _, x in ok.head(10).iterrows()]
nk, nl = (Y[(Y.mercato == "Nikkei 225") & (Y.da == d) & (Y.capitale == 50)] for d in (PR, L))
o += ["", f"Molte sono sul Nikkei, che in questi 2 anni è andato molto bene. Delle {len(nk)} controllate, {(nk[CF] < 50).sum()} perdevano nei 2 anni prima e {(nl[CF] < 50).sum()} perdevano su 22 anni (file `risultati/due_anni_periodi.csv`).", "",
      "## Le stesse strategie in altri periodi", "", "Sempre conti nuovi da 50 €.", "", "| Strategia | 2 anni prima (12/2022–12/2024) | Ultimi 2 anni | Ultimo anno | 5 anni | 22 anni | Calo 22 anni | Chiusure forzate 22 anni |", "|" + "---|" * 8]
for k, v in S.items():
    o.append(f"| {k} | {e(per(v, PR)[CF])} | {e(g[k][CF])} | {e(per(v, A1)[CF])} | {e(per(v, T5)[CF])} | {e(per(v, L)[CF])} | {pc(per(v, L)[DD])} | {per(v, L)[FZ]} |")
o += ["", "## Quanto conta il caso", "", "Ho cambiato 40 volte l'ordine in cui si aprono i trade dello stesso giorno, che decide chi trova margine libero:", "", "| Strategia | Peggiore | Mediano | Migliore | Con chiusura forzata |", "|" + "---|" * 5]
o += [f"| {k} | {e(Z.loc[k, 'min'])} | {e(Z.loc[k, 'med'])} | {e(Z.loc[k, 'max'])} | {pc(Z.loc[k, 'fz'])} |" for k in S]
o += ["", "## Metriche complete, 2 anni", "", "| Metrica | " + " | ".join(S) + " |", "|" + "---|" * 5]
for k in g["B 4%"]:
    if k not in ("strategia", "mercato", "rischio", "regola", "da", "al", "capitale", "Costi / guadagno lordo", "Giorni con posizioni aperte"):
        o.append(f"| {k} | " + " | ".join(str(int(g[c][k])) if k.startswith(("Saltati", "Chiusure")) else M.fmt(k, g[c][k]).replace("-", "−") for c in S) + " |")
o += ["", "## Anno per anno", "", "| Periodo | " + " | ".join(S) + " |", "|" + "---|" * 5]
f = {k: pd.concat([pd.Series({Q.DUE - pd.Timedelta(days=1): 50.0}), ris[k][2].resample("YE").last()]) for k in S}
for i, t in enumerate(("Dall'11/12 a fine 2024", "2025", "2026 fino al 10/12"), 1):
    o.append(f"| {t} | " + " | ".join(f"{p1(f[k].iloc[i] / f[k].iloc[i - 1] - 1)} ({e(f[k].iloc[i])})" for k in S) + " |")
T = ris["IBS 4%"][1]
o += ["", "## IBS 4%: quanto porta ogni indice", "", "| Indice | Trade | Vincenti | Guadagno |", "|---|---|---|---|"] + [f"| {n} | {len(x)} | {pc((x.pnl > 0).mean())} | {e(x.pnl.sum())} |" for s, n in (("SPX500", "S&P 500"), ("NAS100", "Nasdaq 100"), ("US30", "Dow Jones"), ("US2000", "Russell 2000")) for x in [T[T.sym == s]]]
o += ["", "Per riprodurre: `python scripts/cerca_pf.py dati/ .`, `python scripts/due_anni.py dati/ .` (circa 2 minuti) e `python scripts/report_due_anni.py dati/ .`"]
open(f"{repo}/DUE_ANNI.md", "w").write("\n".join(o) + "\n")
print("\n".join(o))
