"""Martingala sulla strategia B: quanto dipende dal periodo? Conti da 50 EUR (e 10.000 EUR) aperti ogni mese dal dicembre 2004 e tenuti 5 anni.
Scrive risultati/b_martingala_finestre.csv e b_martingala_molt.csv. Uso: python scripts/b_martingala_finestre.py <cartella_dati> <cartella_repo>"""
import os, sys
from multiprocessing import Pool
import pandas as pd

sys.path.insert(0, os.path.dirname(__file__))
import b_antimartingala as A  # noqa: E402
from b_antimartingala import B, BASE, C, DA, FINE, G, K, M, MART, Q, R, SY, T5, V  # noqa: E402

ANNI = pd.DateOffset(years=5)
PROVE = [(v, BASE) for v in MART if v != "infinita"] + [("fisso", .05), ("fisso", .06)]


def _gira(a):
    v, rischio, da, al, cap, dettaglio = a
    V.costi("pct")
    C.INIZIO, C.FINE = da, al
    it = sorted([{**i, "rischio": rischio} for i in G["it"] if da <= i["d_in"] <= al], key=lambda i: (i["d_in"], i["sym"]))
    c = R.Conto({s: d[da - pd.Timedelta(days=30):al] for s, d in G["D"].items()}, "micro", 1, cap)
    regola = MART[v][1]
    if regola and regola["tipo"] == "freno":
        c.freno = regola["freno"]
    else:
        c.anti = regola
    eq = pd.concat([pd.Series({da - pd.Timedelta(days=1): cap}), c.esegui(it)])
    if dettaglio:
        T = pd.DataFrame(c.trades).sort_values(["entrata", "sym"], kind="stable")
        assert len(T) == len(c.molt_usati)
        base = {(i["d_in"], i["sym"]): (i["px_out"] - i["px_in"]) / i["base"] for i in it}
        return T.assign(variante=v, da=da, molt=c.molt_usati, atr=[base[x.entrata, x.sym] for x in T.itertuples()])
    return {"variante": v, "rischio": rischio, "da": da, "capitale": cap, "finale": eq.iloc[-1], "calo": (eq / eq.cummax() - 1).min(), "forzate": c.stat["chiusure_forzate"]}


def main(data, repo):
    G["D"] = {s: B.carica_daily(data, s)["2003":FINE] for s in SY + R.CAMBI}
    G["pct"] = {s: K.COSTO_LATO[s] / G["D"][s].close[V.T_SCELTA:V.T1].mean() for s in SY}
    V.costi("pct")
    G["it"] = [i for s in SY for i in Q._intenti(("B", s))[1]]
    date = pd.date_range(DA, T5, freq=pd.DateOffset(months=1))
    with Pool(4) as p:
        W = pd.DataFrame(p.map(_gira, [(v, r, d, d + ANNI, c, False) for d in date for v, r in PROVE for c in (50.0, 10000.0)], 8))
        T = pd.concat(p.map(_gira, [("classica", BASE, d, FINE, 50.0, True) for d in (T5, DA)]))
    W.to_csv(f"{repo}/risultati/b_martingala_finestre.csv", index=False)
    T[["variante", "da", "sym", "entrata", "uscita", "molt", "atr", "pnl", "capitale_entrata", "motivo"]].to_csv(f"{repo}/risultati/b_martingala_molt.csv", index=False)
    pd.set_option("display.width", 200)
    for c in (50, 10000):
        P = W[W.capitale == c].pivot_table(index="da", columns=["variante", "rischio"], values="finale")
        f = P["fisso", BASE]
        g = W[W.capitale == c].groupby(["variante", "rischio"])
        print(c, len(P)); print(pd.DataFrame({"mediana": g.finale.median() / c, "min": g.finale.min() / c, "max": g.finale.max() / c, "sotto_inizio": g.finale.apply(lambda x: (x < c).mean()), "calo_mediano": g.calo.median(), "calo_peggiore": g.calo.min(),
              "forzate": g.forzate.apply(lambda x: (x > 0).mean()), "batte_4%": P.gt(f, axis=0).mean(), "batte_5%": P.gt(P["fisso", .05], axis=0).mean(), "batte_6%": P.gt(P["fisso", .06], axis=0).mean()}).round(2).to_string())
    for d, x in T.groupby("da"):
        print(d.date()); print(x.groupby("molt").agg(trade=("pnl", "size"), vincenti=("pnl", lambda s: (s > 0).mean()), atr=("atr", "mean"), peggiore=("atr", "min"), pnl=("pnl", "sum")).round(2))
        print(x.nsmallest(6, "atr")[["sym", "entrata", "uscita", "molt", "atr", "pnl", "capitale_entrata", "motivo"]].round(2).to_string(index=False))


if __name__ == "__main__":
    main(*sys.argv[1:3])
