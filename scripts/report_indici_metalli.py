"""Scrive INDICI_METALLI.md dai risultati di indici_metalli.py. Uso: python scripts/report_indici_metalli.py <cartella_repo>"""
import os, sys
import numpy as np
import pandas as pd

sys.path.insert(0, os.path.dirname(__file__))
import metriche as M  # noqa: E402
import rsi2_tutti as R  # noqa: E402

repo = sys.argv[1]
W = pd.read_csv(f"{repo}/risultati/indici_metalli.csv")
Z, A = pd.read_csv(f"{repo}/risultati/indici_metalli_strategie.csv"), pd.read_csv(f"{repo}/risultati/indici_metalli_anni.csv", index_col=0)
T, P = pd.read_csv(f"{repo}/risultati/indici_metalli_trade.csv"), pd.read_csv(f"{repo}/risultati/rsi2_tutti.csv").set_index("simbolo")
orb = pd.read_csv(f"{repo}/risultati/strategie_robuste.csv").set_index(["strategia", "mercato"]).loc[("ORB 30 minuti", "NAS100")]
f = lambda v, d=1: "–" if pd.isna(v) else f"{100 * v + 0.0:+.{d}f}%".replace(".", ",").replace("-", "−")
pc = lambda v, d=0: f(v, d).lstrip("+")
e = lambda v: (f"{v:,.2f} €" if abs(v) < 1000 else f"{v:,.0f} €").replace(",", "X").replace(".", ",").replace("X", ".").replace("-", "−")
n = lambda v: "–" if pd.isna(v) else "∞" if np.isinf(v) else f"{v:.2f}".replace(".", ",").replace("-", "−")
CF, CA, DD, FZ, SK, RT = "Capitale finale (€)", "Rendimento annuo composto (CAGR)", "Max drawdown", "Chiusure forzate ESMA", "Saltati per lotto minimo", "Rendimento totale"
TRE, ANNO, DA, PR, SC, US = "2023-12-11", "2025-12-11", "2003-12-11", "Profittevoli", "Scelti a fine 2023", "3 indici USA"
g = lambda gr, r, da=TRE, c=50, prova="gruppo": W[(W.prova == prova) & (W.gruppo == gr) & (W.rischio == r) & (W.da == da) & (W.capitale == c)].iloc[0]
prof = [s for s in P.index if P.tipo[s] in ("indici", "metalli") and P.tot_3y[s] > 0]
scelti = [s for s in P.index if P.tipo[s] in ("indici", "metalli") and P.cagr_pre[s] > 0]
nomi = lambda ss: ", ".join(R.NOMI[s] for s in ss)
# le frasi del testo valgono solo se restano vere queste condizioni
assert len(prof) == 13 and len(scelti) == 13 and g(PR, .03)[CF] < 50 and g(PR, .03)[FZ] == 3 and g(PR, .02, DA)[FZ] == 5 and g(PR, .005)[FZ] == g(PR, .01)[FZ] == 0
assert Z[(Z.gruppo == PR)].set_index("strategia").sharpe_3y.idxmax() == "RSI(2) mean reversion" and g(US, .02, DA, 10000)[DD] > g(PR, .01, DA, 10000)[DD] and g(US, .02, DA, 10000)[CA] > g(PR, .01, DA, 10000)[CA]
assert g(SC, .02)[CF] < 50 and max(g("Solo metalli", x)[CA] for x in (.005, .01, .02, .03)) < .07 and all(g(PR, x, c=50, prova="costi")[CF] > 70 for x in (.005, .01, .02))
o = ["# RSI(2) solo su indici e metalli in guadagno", "", "**Conto:** 50 €, un conto solo per tutti gli strumenti. **Periodo:** 11/12/2023 – 10/12/2026, più ultimo anno e 23 anni. **Costi:** spread, slippage e swap, con lotti minimi, margine ESMA e chiusura forzata.", "",
     "> Non è una consulenza finanziaria: sono risultati passati di un backtest.", "", f"**I 13 strumenti in guadagno netto negli ultimi 3 anni:** {nomi(prof)}. Dei metalli passano solo oro e rame; argento, platino e palladio hanno perso.", "",
     "## In breve", "", f"- **Il rischio più equilibrato con 50 € è lo 0,5% a trade:** {e(g(PR, .005)[CF])} dopo 3 anni, con un calo massimo del {pc(-g(PR, .005)[DD])}.",
     f"- **Il 2% rende di più ma è pericoloso:** {e(g(PR, .02)[CF])}, con un calo del {pc(-g(PR, .02)[DD])}. Al 3% il conto finisce in perdita, con 3 chiusure forzate.",
     f"- **Gli strumenti sono scelti con il senno di poi.** Scegliendoli a fine 2023, con i dati di allora, lo 0,5% dà {e(g(SC, .005)[CF])}, l'1% {e(g(SC, .01)[CF])} e il 2% {e(g(SC, .02)[CF])}.",
     f"- **I metalli aggiungono poco:** da soli rendono fra {f(g('Solo metalli', .01)[CA])} e {f(g('Solo metalli', .03)[CA])} l'anno.", "",
     "## Tutti insieme su un conto da 50 €", "", "| Rischio a trade | Dopo 3 anni | Rend. annuo | Calo max | Sharpe | Trade | Vincenti | Profit factor | Saltati | Chiusure forzate | Solo ultimo anno |", "|" + "---|" * 11]
for r in (.005, .01, .02, .03):
    m, u = g(PR, r), g(PR, r, ANNO)
    o.append(f"| {pc(r, 1)} | **{e(m[CF])}** | {f(m[CA])} | {pc(m[DD])} | {n(m.Sharpe)} | {m.Trade} | {pc(m['Win rate'])} | {n(m['Profit factor'])} | {m[SK] + m['Saltati per margine']} | {m[FZ]} | {e(u[CF])} ({f(u[RT])}) |")
o += ["", "\"Solo ultimo anno\" è un conto nuovo da 50 € aperto l'11/12/2025. \"Saltati\" sono i trade troppo grandi per il conto.", "", "## Gruppi a confronto (50 €, 3 anni)", "", "| Gruppo | Rischio 0,5% | Calo | Rischio 1% | Calo | Rischio 2% | Calo |", "|" + "---|" * 7]
for t, k in (("**I 13 in guadagno**", PR), ("Solo gli 11 indici", "Solo indici"), ("Solo oro e rame", "Solo metalli"), ("Gli 11 in guadagno anche nel 2004–2023", "Profittevoli anche prima"), ("I 13 scelti a fine 2023, senza senno di poi", SC), ("S&P 500, Nasdaq e Dow", US)):
    o.append(f"| {t} | " + " | ".join(f"{e(g(k, r)[CF])} | {pc(g(k, r)[DD])}" for r in (.005, .01, .02)) + " |")
o += ["", f"Scelti a fine 2023: {nomi(scelti)}.", "", "## Strumento per strumento", "", "Ogni strumento con un conto suo e rischio 2%. Il conto da 1.000 € mostra la strategia senza il disturbo del lotto minimo.", "",
      "| Strumento | 50 € dopo 3 anni | 1.000 € dopo 3 anni | Rend. annuo | Calo max | Sharpe | Trade | Vincenti | Profit factor | Ultimo anno | Rend. annuo 2004–2023* |", "|" + "---|" * 11]
s1 = lambda s, da, c: g(s, .02, da, c, "singolo")
for s in sorted(prof, key=lambda s: -s1(s, TRE, 1000)[CF]):
    m = s1(s, TRE, 1000)
    o.append(f"| {'**' + R.NOMI[s] + '**' if s in R.METALLI else R.NOMI[s]} | {e(s1(s, TRE, 50)[CF])} | {e(m[CF])} | {f(m[CA])} | {pc(m[DD])} | {n(m.Sharpe)} | {m.Trade} | {pc(m['Win rate'])} | {n(m['Profit factor'])} | {f(s1(s, ANNO, 1000)[RT])} | {f(P.cagr_pre[s] / 100)} |")
o += ["", f"In grassetto i metalli. Con 50 € il Dow apre solo {s1('US30', TRE, 50).Trade} trade su {s1('US30', TRE, 1000).Trade} e il Nasdaq {s1('NAS100', TRE, 50).Trade} su {s1('NAS100', TRE, 1000).Trade}. (*) Al 3% di rischio e senza lotto minimo, da [RSI2_TUTTI_CFD.md](RSI2_TUTTI_CFD.md); alcuni strumenti partono dopo il 2004.", "",
      "## Metriche complete (13 strumenti, 50 €)", "", "| Metrica | 3 anni, 0,5% | 3 anni, 1% | 3 anni, 2% | Ultimo anno, 0,5% | Ultimo anno, 1% | Ultimo anno, 2% |", "|" + "---|" * 7]
col = [g(PR, r, d) for d in (TRE, ANNO) for r in (.005, .01, .02)]
fuori = {"gruppo", "rischio", "da", "al", "prova", "capitale", "costi", "Costi / guadagno lordo", "Giorni con posizioni aperte"}
for k in W.columns:
    if k not in fuori:
        o.append(f"| {k} | " + " | ".join(str(int(m[k])) if k.startswith(("Saltati", "Massimo di")) else M.fmt(k, m[k]).replace("-", "−") for m in col) + " |")
o += ["", "## Da dove viene il guadagno", "", "Conto da 50 €, 3 anni, tutti e 13 insieme.", "", "| Strumento | Trade (0,5%) | Guadagno (0,5%) | Trade (1%) | Guadagno (1%) |", "|---|---|---|---|---|"]
q = {r: T[(T.capitale == 50) & (T.da == TRE) & (T.rischio == r)].replace({"sym": {"JP225Y": "JP225"}}).groupby("sym").pnl.agg(["size", "sum"]).reindex(prof).fillna(0) for r in (.005, .01)}
for s in q[.005].sort_values("sum", ascending=False).index:
    o.append(f"| {R.NOMI[s]} | {q[.005]['size'][s]:.0f} | {e(q[.005]['sum'][s])} | {q[.01]['size'][s]:.0f} | {e(q[.01]['sum'][s])} |")
fermi = [s for s in prof if q[.005]["size"][s] == 0]
o += ["", f"Con 50 € allo 0,5% **{nomi(fermi)} non aprono nessun trade**: il lotto minimo è troppo grande. In pratica il conto lavora su {13 - len(fermi)} strumenti, e l'S&P 500 porta il {pc(q[.005]['sum']['SPX500'] / q[.005]['sum'].sum())} del guadagno."]
o += ["", "## Prova su 23 anni", "", "Un conto solo dall'11/12/2003. Gli strumenti entrano quando ci sono i dati.", "", "| Gruppo | Rischio | 50 € diventano | Rend. annuo | Calo max | Chiusure forzate |", "|" + "---|" * 6]
for k, t in ((PR, "I 13 in guadagno"), (US, "S&P 500, Nasdaq e Dow")):
    for r in (.005, .01, .02):
        m = g(k, r, DA)
        o.append(f"| {t} | {pc(r, 1)} | {e(m[CF])} | {f(m[CA])} | {pc(m[DD])} | {m[FZ]} |")
o += ["", f"Senza il disturbo del lotto minimo (10.000 €) i 13 all'1% rendono {f(g(PR, .01, DA, 10000)[CA])} l'anno con un calo del {pc(-g(PR, .01, DA, 10000)[DD])}; i 3 indici USA al 2% rendono {f(g(US, .02, DA, 10000)[CA])} con un calo del {pc(-g(US, .02, DA, 10000)[DD])}. **Più strumenti non hanno ridotto il rischio:** gli indici scendono insieme.", "",
      "### Anno per anno (13 strumenti, 50 €)", "", "| Anno | Rischio 0,5% | Rischio 1% | Rischio 2% |", "|---|---|---|---|"]
for y, x in A.iterrows():
    o.append(f"| {y} | " + " | ".join(f(x[c]) for c in ("0.5%|50", "1%|50", "2%|50")) + " |")
o += ["", "2003 e 2026 sono parziali.", "", "### Partenze diverse", "", "Un conto nuovo ogni 3 mesi, tutti chiusi prima dell'11/12/2023. Conto da 10.000 €.", "", "| Durata | Rischio | Conti | Rend. annuo mediano | Peggiore | Migliore | In perdita | Con chiusura forzata |", "|" + "---|" * 8]
for a in (1, 3):
    for r in (.005, .01, .02):
        h = W[(W.prova == f"partenze {a}") & (W.rischio == r)]
        o.append(f"| {a} {'anno' if a == 1 else 'anni'} | {pc(r, 1)} | {len(h)} | {f(h[CA].median())} | {f(h[CA].min())} | {f(h[CA].max())} | {pc((h[CA] < 0).mean())} | {pc((h[FZ] > 0).mean())} |")
o += ["", "## Con spread e slippage tripli (50 €, 3 anni)", "", "| Rischio | Costi normali | Costi tripli |", "|---|---|---|"]
for r in (.005, .01, .02):
    o.append(f"| {pc(r, 1)} | {e(g(PR, r)[CF])} | {e(g(PR, r, prova='costi')[CF])} |")
o += ["", "## Le altre strategie sugli stessi 13 strumenti", "", "Parti uguali e stesso livello di rischio (15% di volatilità annua sul 2004–2023), senza lotto minimo.", "", "| Strategia | 3 anni | Sharpe 3 anni | Calo max | Ultimo anno | Rend. annuo 2004–2023 | Solo indici, 3 anni | Solo oro e rame, 3 anni |", "|" + "---|" * 8]
z = Z.set_index(["strategia", "gruppo"])
for s in Z[Z.gruppo == PR].sort_values("sharpe_3y", ascending=False).strategia:
    x = z.loc[(s, PR)]
    b = "**" if s.startswith("RSI") else ""
    o.append(f"| {b}{s}{b} | {b}{f(x.tot_3y)}{b} | {n(x.sharpe_3y)} | {pc(x.dd_3y)} | {f(x.ultimo_anno)} | {f(x.cagr_pre)} | {f(z.loc[(s, 'Solo indici')].tot_3y)} | {f(z.loc[(s, 'Solo metalli')].tot_3y)} |")
don, rm = z.loc[("Trend Donchian 55/20 solo long", "Solo metalli")], z.loc[("RSI(2) mean reversion", "Solo metalli")]
assert z.xs("Solo metalli", level="gruppo").cagr_pre.idxmax() == don.name[0]
o += ["", f"RSI(2) è la migliore. Sui soli metalli hanno reso di più le strategie che seguono il trend. La più regolare è il Donchian 55/20 solo long: {f(don.tot_3y)} in 3 anni e {f(don.cagr_pre)} l'anno nel 2004–2023, contro {f(rm.tot_3y)} e {f(rm.cagr_pre)} di RSI(2) sugli stessi due metalli. L'ORB a 30 minuti l'ho provato solo su Nasdaq e S&P 500: sul Nasdaq fa {f(orb.tot_3y_pct / 100)} in 3 anni, ma {f(orb.cagr_2004_2023 / 100)} l'anno nel 2004–2023.", "",
      "## Limiti", "", "- **Senno di poi:** la lista dei 13 si conosce solo adesso.", "- **50 € sono pochi:** il lotto minimo decide quali trade si aprono, quindi piccole differenze di rischio spostano molto il risultato.", "- **Nessuno stop** e spread in parte stimati. Il Nikkei usa il contratto in yen.",
      "- **Expert Advisor:** è stato provato nell'emulatore solo su S&P 500, Nasdaq, Dow, DAX e Nikkei, non su questi 13 insieme.", "", "Per riprodurre: `python scripts/indici_metalli.py dati/ .` e `python scripts/report_indici_metalli.py .`"]
open(f"{repo}/INDICI_METALLI.md", "w").write("\n".join(o) + "\n")
print("\n".join(o))
