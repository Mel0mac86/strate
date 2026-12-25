"""I trailing che hanno passato la selezione di trailing.py: parametri vicini, peso della fortuna, conto da 50 EUR.
Uso (dopo trailing.py): python scripts/trailing_conto.py <cartella_dati> <cartella_repo>   (circa 1 minuto)"""
import json, os, sys
from multiprocessing import Pool
import numpy as np
import pandas as pd

sys.path.insert(0, os.path.dirname(__file__))
import perdite as P  # noqa: E402
import trailing as TS  # noqa: E402
from trailing import ANNO, CF, DA, DD, FINE, FZ, G, PF, T5, TRE, V  # noqa: E402

MEDIA, CORRE = ("media", 0, 6), ("corre", 0, 1)
CONTI = {"Com'è ora": (None, None), "Zona: uscita anche sul prezzo medio": (MEDIA, None), "B: lascia correre con trailing a 1 ATR": (None, CORRE), "Tutti e due": (MEDIA, CORRE),
         "Zona: trailing fisso a 0,25 ATR": (("fisso", 0, .25), None), "Zona: trailing a 0,5 ATR dopo 0,5 ATR di guadagno": (("dopo", .5, .5), None), "B: trailing fisso a 2 ATR": (None, ("fisso", 0, 2)), "B: trailing a 0,5 ATR dopo 1 ATR di guadagno": (None, ("dopo", 1, .5))}
VICINI = {"RUM": [("media", 0, x) for x in (1, 2, 3, 6, 12)], "B": [("corre", 0, x) for x in (.1, .25, .5, .75, .9, 1, 1.1, 1.25, 1.5, 2)]}


def main(data, repo):
    P.carica(data)
    TS.limiti()
    G["it"] = {n: TS.conto_it(*v) for n, v in CONTI.items()}
    lav = [(n, d, FINE) for d in (T5, TRE, ANNO, DA) for n in CONTI]
    fin = [(n, d, d + pd.DateOffset(years=5)) for d in pd.date_range(DA, T5, freq=pd.DateOffset(months=3)) for n in CONTI]
    with Pool(4) as p:
        a = p.map_async(TS._gira, lav + fin, 1)
        N = pd.DataFrame(p.map(TS._prova, [(s, t) for s in VICINI for t in VICINI[s]], 1))
        ris = a.get()
    X, W = pd.DataFrame(ris[:len(lav)]), pd.DataFrame(ris[len(lav):])
    v = pd.read_csv(f"{repo}/risultati/orb_contro_b.csv")
    for d in (T5, TRE, ANNO, DA):
        q = v[(v.conto == "B 2% + Rumore 4%") & (v.da == str(d.date())) & (v.capitale == 50)][CF].iloc[0]
        assert abs(X[(X.variante == "Com'è ora") & (X.da == d)][CF].iloc[0] / q - 1) < 1e-9
    X.to_csv(f"{repo}/risultati/trailing_conto.csv", index=False)
    W[["variante", "da", CF, DD, PF, FZ]].to_csv(f"{repo}/risultati/trailing_conto_finestre.csv", index=False)
    N.to_csv(f"{repo}/risultati/trailing_vicini.csv", index=False)
    # quanto e' solido il miglioramento: differenza trade per trade, ricampionata per giornata (i due indici si muovono insieme)
    out, rng = {}, np.random.default_rng(1)
    for s, t, f in (("RUM", MEDIA, TS.zona_ts), ("B", CORRE, TS.b_ts)):
        T = G["T"][s]
        diff = (f(*t).r.fillna(0) - T.r)
        o = {}
        for n, m in (("prima", T.g < P.T5), ("dopo", T.g >= P.T5)):
            d = diff[m].groupby(T.g[m]).sum().values
            b = d[rng.integers(0, len(d), (5000, len(d)))].sum(1)
            o[n] = {"differenza": float(d.sum()), "prob_peggiora": float((b <= 0).mean()), "cambiati": int((diff[m].abs() > 1e-9).sum()), "trade": int(m.sum()), "migliori_5": float(np.sort(d)[-5:].sum())}
        an = diff.groupby(T.g.dt.year).sum()
        o["anni_meglio"], o["anni"] = int((an > 0).sum()), int(len(an))
        o["per_anno"] = {int(k): round(float(x), 2) for k, x in an.items()}
        out[s] = o
    # costi doppi: il vantaggio resta?
    k0 = {s: G["S"][s]["k"] for s in P.SY}
    for s in P.SY:
        G["S"][s]["k"] = 2 * k0[s]
    for s, t, f in (("RUM", MEDIA, TS.zona_ts), ("B", CORRE, TS.b_ts)):
        T = G["T"][s]
        a, b = f(*t).r.fillna(0), f("fisso", 0, 1e6).r
        out[s]["costi_doppi"] = [float((a - b)[T.g < P.T5].sum()), float((a - b)[T.g >= P.T5].sum())]
    json.dump(out, open(f"{repo}/risultati/trailing_solidita.json", "w"), indent=1)
    pd.set_option("display.width", 220, "display.max_rows", 200, "display.max_colwidth", 60)
    print(N[["strategia", "tipo", "x", "saltati", "somma_p1", "base_p1", "somma_p2", "base_p2", "somma_dopo", "base_dopo", "pf_dopo"]].round(2).to_string(index=False))
    print(json.dumps(out))
    print(X[["variante", "da", CF, DD, PF, "Sharpe", "Trade", "Win rate", FZ]].to_string(index=False, float_format=lambda z: f"{z:.3f}"))
    f, g = W.pivot(index="da", columns="variante", values=CF), W.groupby("variante", sort=False)
    print(pd.DataFrame({"mediana": g[CF].median(), "min": g[CF].min(), "calo_max": g[DD].min(), "batte": f.gt(f["Com'è ora"] * (1 + 1e-9), axis=0).mean()}).round(2).loc[list(CONTI)].to_string())


if __name__ == "__main__":
    main(*sys.argv[1:3])
