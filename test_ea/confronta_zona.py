"""Confronta, trade per trade, l'EA B_ZONA_RUMORE (emulatore, senza spread) con il backtest Python.
Gli scenari che iniziano con "senza" si confrontano con la zona di rumore senza l'uscita sul prezzo medio.
Uso: python test_ea/confronta_zona.py <cartella_dati> <cartella_repo> <cartella_lavoro> <scenario> [-v]"""
import sys
import pandas as pd
data, repo, out, *scen = sys.argv[1:]
sys.path.insert(0, f"{repo}/scripts")
import perdite as PE  # noqa: E402
import trailing as TS  # noqa: E402
from b_antimartingala import B, FINE, G, Q, SY, V  # noqa: E402
DAL = pd.Timestamp("2021-12-11")
PE.carica(data)
TS.limiti()
T = PE.G["T"]["RUM"]
T = T.assign(medio=TS.zona_ts("media", 0, 6).px)
T = T[(T.g >= DAL) & (T.g <= FINE)].assign(strat="ZONA").rename(columns={"g": "d_in", "ent": "px_in"})
G["D"] = {s: B.carica_daily(data, s)["2003":FINE] for s in SY}
V.costi("pct")
b = pd.DataFrame([i for s in SY for i in Q._intenti(("B", s))[1]])
b = b[b.d_in >= DAL].assign(strat="B")


def attesi(uscita):
    R = T.rename(columns={uscita: "px_out"})
    P = pd.concat([R[["strat", "sym", "d_in", "dir", "px_in", "px_out"]].assign(d_out=R.d_in), b[["strat", "sym", "d_in", "dir", "px_in", "px_out", "d_out"]]])
    P["d_out"] = pd.to_datetime(P.d_out).dt.normalize()
    P["n"] = P.groupby(["strat", "sym", "d_in"]).cumcount()
    return P


print("uscite cambiate dal prezzo medio:", int(((T.medio / T.usc - 1).abs() > 1e-12).sum()), "su", len(T))
for sc in [x for x in scen if x != "-v"]:
    P = attesi("usc" if sc.startswith("senza") else "medio")
    E = pd.read_csv(f"{out}/trade_{sc}.csv").rename(columns={"tipo": "verso"})
    E["g"], E["u"] = (pd.to_datetime(E[c], unit="s").dt.normalize() for c in ("apertura", "chiusura"))
    E["n"] = E.groupby(["strat", "sym", "g"]).cumcount()
    for st in ("B", "ZONA"):
        p, e = P[P.strat == st], E[E.strat == st]
        m = p.merge(e, left_on=["sym", "d_in", "n"], right_on=["sym", "g", "n"], how="outer", indicator=True)
        c = m[m._merge == "both"]
        ch = c.aperto == 0
        dx, dy = (c.px_in / c.prezzo - 1).abs() * 1e4, (c.px_out / c.prezzo_chiusura - 1).abs()[ch] * 1e4
        uguali = (c.dir == c.verso) & (dx < .5) & ((dy.reindex(c.index).fillna(0)) < .5) & ((c.d_out == c.u) | ~ch)
        print(f"{sc:10s} {st:4s}: Python {len(p)}, EA {len(e)}, identici {uguali.sum()}, comuni ma diversi {(~uguali).sum()}, solo Python {(m._merge == 'left_only').sum()}, solo EA {(m._merge == 'right_only').sum()}"
              + (f", tenuti oltre la giornata {(e.g != e.u).sum()}" if st == "ZONA" else ""))
        if "-v" in scen:
            k = ["sym", "d_in", "g", "n", "dir", "verso", "px_in", "prezzo", "px_out", "prezzo_chiusura"]
            print(m[m._merge != "both"][k].head(30).to_string()); print(c[~uguali][k].head(20).to_string())
