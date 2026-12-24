"""Scrive PF_E_GUADAGNO.md dai risultati di pf_guadagno.py. Uso: python scripts/report_pf_guadagno.py <cartella_dati> <cartella_repo>"""
import os, sys
import pandas as pd

sys.path.insert(0, os.path.dirname(__file__))
import cerca_pf as P  # noqa: E402
import metriche as M  # noqa: E402
import pf_guadagno as Q  # noqa: E402
from pf_guadagno import CA, CF, DD, FZ, PF  # noqa: E402

data, repo = sys.argv[1:3]
X, Y = pd.read_csv(f"{repo}/risultati/pf_guadagno.csv"), pd.read_csv(f"{repo}/risultati/pf_guadagno_periodi.csv")
n2 = lambda v: f"{v:.2f}".replace(".", ",")
pc = lambda v: f"{100 * v + 0.0:.0f}%".replace("-", "−")
p1 = lambda v: f"{100 * v + 0.0:+.1f}%".replace(".", ",").replace("-", "−")
e = lambda v: (f"{v:,.2f} €" if abs(v) < 1000 else f"{v:,.0f} €").replace(",", "X").replace(".", ",").replace("X", ".").replace("-", "−")
RUS = ("RSI(2) long sotto 10 e short sopra 90", "Russell 2000", .10)
D = ("RSI(2) < 20, sopra SMA100, esce RSI > 70", "S&P 500 + Nasdaq", .04)
ok = X[(X.Trade >= P.MIN) & (X[FZ] == 0) & (X[DD] >= -.5)]
top = ok[ok[PF] >= 2].sort_values(CF, ascending=False).drop_duplicates(["strategia", "mercato"])
per = lambda t, da, cap=50: Y[(Y.strategia == t[0]) & (Y.mercato == t[1]) & (Y.rischio == t[2]) & (Y.da == da) & (Y.capitale == cap)].iloc[0]
L, T3, A1, T5 = "2004-12-11", "2023-12-11", "2025-12-11", "2021-12-11"
Q.prepara(data, {(t[0], s) for t in (RUS, D) for s in Q.SIM[t[1]]})
ris = {t: Q._gira((*t, Q.T5, 50.0), True) for t in (RUS, D)}
lun = {t: Q._gira((*t, Q.DA, 50.0), True) for t in (RUS, D)}
t0 = top.iloc[0]
rs, ds = (X[(X.strategia == t[0]) & (X.mercato == t[1]) & (X.rischio == t[2])].iloc[0] for t in (RUS, D))
# le frasi del testo valgono solo se restano vere queste condizioni
assert (t0.strategia, t0.mercato, t0.rischio) == RUS and per(RUS, L)[FZ] == 3 and per(D, L)[FZ] == 0
assert all(abs(ris[t][0][CF] - x[CF]) < 1e-6 for t, x in ((RUS, rs), (D, ds)))
regge = [t for t in top.head(12).itertuples() if per((t.strategia, t.mercato, t.rischio), L)[FZ] == 0 and t.pf_prima >= 1.8]
assert (regge[0].strategia, regge[0].mercato, regge[0].rischio) == D
o = ["# La strategia che ha guadagnato di più con il profit factor più alto", "", "**Conto:** 50 €, 11/12/2021 – 10/12/2026, costi inclusi, lotti minimi da micro-contratto, margine ESMA.", "",
     "> Non è una consulenza finanziaria: sono risultati passati di un backtest.", "", "## In breve", "",
     f"- **Vincitrice degli ultimi 5 anni:** RSI(2) in acquisto e in vendita sul Russell 2000, rischio 10%. 50 € → {e(rs[CF])}, PF {n2(rs[PF])}, calo {pc(-rs[DD])}.",
     f"- **Però non regge:** su 22 anni la stessa regola porta 50 € a {e(per(RUS, L)[CF])}, con un calo del {pc(-per(RUS, L)[DD])} e {per(RUS, L)[FZ]} chiusure forzate. Prima del 2021 il suo PF era {n2(rs.pf_prima)}.",
     f"- **La migliore che regge anche prima:** RSI(2) in acquisto su Nasdaq 100 e S&P 500, rischio 4%. 50 € → {e(ds[CF])}, PF {n2(ds[PF])}; su 22 anni {e(per(D, L)[CF])}, senza chiusure forzate ma con un calo del {pc(-per(D, L)[DD])}.", "",
     "## Le regole", "", "| | Russell 2000 | Nasdaq 100 + S&P 500 |", "|---|---|---|", "| Compra | RSI(2) sotto 10 e prezzo sopra la media a 200 giorni | RSI(2) sotto 20 e prezzo sopra la media a 100 giorni |",
     "| Chiude l'acquisto | chiusura sopra la media a 5 giorni | RSI(2) sopra 70 |", "| Vende allo scoperto | RSI(2) sopra 90 e prezzo sotto la media a 200 giorni | mai |", "| Chiude la vendita | chiusura sotto la media a 5 giorni | – |", "| Rischio a trade | 10% su 1 ATR | 4% su 1 ATR |", "",
     "Segnali alla chiusura giornaliera (17:00 di New York), operazione all'apertura dopo, nessuno stop.", "", "## Come ho scelto", "",
     f"Ho preso le {len(X) // len(Q.RISCHI)} combinazioni con almeno 50 trade e PF di almeno 1,5 nella ricerca di [PROFIT_FACTOR.md](PROFIT_FACTOR.md) e ho simulato il conto a 8 livelli di rischio, dall'1% al 10%: {e(float(len(X)))[:-2]} prove.",
     "", f"Criteri fissati prima di guardare i risultati: almeno 50 trade sul conto, PF di almeno 2, nessuna chiusura forzata, calo massimo entro il 50%. Passano {len(top)} combinazioni; vince chi ha il capitale finale più alto. Il controllo su 22 anni è venuto dopo.", "",
     f"La mia scelta (in grassetto) aggiunge quindi due condizioni decise dopo aver visto i risultati: nessuna chiusura forzata in 22 anni e PF di almeno 1,8 prima del 2021. Senza la seconda vincerebbe il Nasdaq da solo all'8% ({e(top.iloc[1][CF])}), che però aveva un PF di {n2(top.iloc[1].pf_prima)} e in 22 anni si ferma a {e(per(tuple(top.iloc[1][['strategia', 'mercato', 'rischio']]), L)[CF])}.", "",
     "## Classifica", "", "Per ogni combinazione, il livello di rischio che ha guadagnato di più rispettando i criteri.", "", "| Strategia | Mercato | Rischio | Finale 5 anni | PF | Calo | Trade | PF prima del 2021 | Finale 22 anni | Calo 22 anni | Chiusure forzate 22 anni |", "|" + "---|" * 11]
for t in top.head(12).itertuples():
    k = (t.strategia, t.mercato, t.rischio); x, z = X[(X.strategia == k[0]) & (X.mercato == k[1]) & (X.rischio == k[2])].iloc[0], per(k, L)
    b = "**" if k == D else ""
    o.append(f"| {b}{k[0]}{b} | {k[1]} | {pc(k[2])} | {e(x[CF])} | {n2(x[PF])} | {pc(x[DD])} | {x.Trade} | {n2(x.pf_prima)} | {e(z[CF])} | {pc(z[DD])} | {z[FZ]} |")
o += ["", "## Più guadagno o più PF", "", "Le combinazioni che nessun'altra batte insieme per guadagno e PF, entro gli stessi limiti di trade, calo e chiusure forzate.", "", "| Strategia | Mercato | Rischio | Finale 5 anni | PF | Calo | Trade |", "|" + "---|" * 7]
for _, x in Q.frontiera(ok).iterrows():
    o.append(f"| {x.strategia} | {x.mercato} | {pc(x.rischio)} | {e(x[CF])} | {n2(x[PF])} | {pc(x[DD])} | {x.Trade} |")
o += ["", "## Metriche complete, 5 anni", "", "| Metrica | Russell 2000, 10% | Nasdaq + S&P 500, 4% |", "|---|---|---|"]
for k in ris[D][0]:
    if k not in ("strategia", "mercato", "rischio", "da", "capitale", "Costi / guadagno lordo", "Giorni con posizioni aperte"):
        o.append(f"| {k} | " + " | ".join(str(int(ris[t][0][k])) if k.startswith(("Saltati", "Chiusure")) else M.fmt(k, ris[t][0][k]).replace("-", "−") for t in (RUS, D)) + " |")
def anni(R, da):
    f = {t: pd.concat([pd.Series({da - pd.Timedelta(days=1): 50.0}), R[t][2].resample("YE").last()]) for t in (RUS, D)}
    return ["| Anno | Russell 2000, 10% | Capitale | Nasdaq + S&P 500, 4% | Capitale |", "|" + "---|" * 5] + [f"| {f[D].index[i].year} | " + " | ".join(f"{p1(f[t].iloc[i] / f[t].iloc[i - 1] - 1)} | {e(f[t].iloc[i])}" for t in (RUS, D)) + " |" for i in range(1, len(f[D]))]
o += ["", "## Anno per anno, 5 anni", "", "Il 2021 parte dall'11/12, il 2026 arriva al 10/12.", ""] + anni(ris, Q.T5)
o += ["", "## Altri periodi e capitali", "", "| Periodo | Capitale | Russell 2000, 10% | Calo | PF | Nasdaq + S&P 500, 4% | Calo | PF |", "|" + "---|" * 8]
for n, d, c in (("Ultimo anno", A1, 50), ("3 anni", T3, 50), ("5 anni", T5, 100), ("5 anni", T5, 10000), ("22 anni", L, 50)):
    o.append(f"| {n} | {e(c)[:-5] if c < 1000 else '10.000'} € | " + " | ".join(f"{e(z[CF])} | {pc(z[DD])} | {n2(z[PF])}" for z in (per(RUS, d, c), per(D, d, c))) + " |")
o += ["", "## Anno per anno, 22 anni", "", "Conto da 50 € aperto l'11/12/2004.", ""] + anni(lun, Q.DA)
o += ["", "## Limiti", "", f"- **Scelta con il senno di poi:** la migliore di {len(X) // len(Q.RISCHI)} combinazioni e 8 livelli di rischio sembra per forza migliore di quanto sarà.", "- **Rischio alto:** 4% e 10% a trade senza stop. Una caduta improvvisa può costare molto di più.",
      "- **Nasdaq e S&P 500 cadono insieme**, quindi le due posizioni spesso perdono lo stesso giorno.", "- **Servono micro-contratti da 0,01.**", "", "Per riprodurre: `python scripts/cerca_pf.py dati/ .`, `python scripts/pf_guadagno.py dati/ .` e `python scripts/report_pf_guadagno.py dati/ .`"]
open(f"{repo}/PF_E_GUADAGNO.md", "w").write("\n".join(o) + "\n")
print("\n".join(o))
x = ris[RUS][1]; print("\nRussell acquisti/vendite:", x.groupby("dir").pnl.agg(["count", "sum"]) if "dir" in x else x.columns.tolist())
