"""Porta sul conto da 50 EUR i rimedi provati in perdite.py e descrive le perdite. Scrive risultati/perdite_conto*.csv e perdite_descrizione.json.
Uso (dopo perdite.py): python scripts/perdite_conto.py <cartella_dati> <cartella_repo>   (circa 1 minuto)"""
import json, os, sys
from multiprocessing import Pool
import pandas as pd

sys.path.insert(0, os.path.dirname(__file__))
import perdite as P  # noqa: E402
from b_antimartingala import ANNO, C, DA, FINE, M, R, T5, TRE, V  # noqa: E402

G, CF, DD, PF, FZ = P.G, "Capitale finale (€)", "Max drawdown", "Profit factor", "Chiusure forzate ESMA"


def prepara():
    b, z = G["T"]["B"], G["T"]["RUM"]
    col = ["strat", "sym", "dir", "d_in", "px_in", "d_out", "px_out", "base", "tipo", "k_in", "k_out"]
    B0 = [{**dict(zip(col, t)), "strat": "B", "f": .02} for t in b[col].itertuples(index=False)]
    Z0 = [{**i, "f": .04} for i in P.X.intraday("RUM", z)]
    calo = b["_Calo dal massimo di 20 giorni"]
    tieni_b = calo > calo[b.g < P.T5].quantile(1 / 3)
    tieni_z = ~z["Ora di ingresso"].isin(["13:00", "13:30"])
    fb = [i for i, k in zip(B0, tieni_b) if k]
    fz = [i for i, k in zip(Z0, tieni_z) if k]
    mb = [{**i, "f": .01 if v == "alta" else .02} for i, v in zip(B0, b["Volatilità"])]

    def stop_b(x):
        out = []
        for i, w in zip(B0, P.uscita_b(b, "stop", x, True)[1]):
            # il conto chiude le posizioni a inizio giornata: uno stop nel giorno d'ingresso si sposta al giorno dopo, allo stesso prezzo
            out.append(i if w is None else {**i, "d_out": max(w[0], i["d_in"] + pd.offsets.BDay(1)), "px_out": w[1], "k_out": 1.5})
        return out
    return {"Com'è ora": B0 + Z0, "Zona senza ingressi 13:00 e 13:30": B0 + fz, "B senza cali piccoli dal massimo": fb + Z0, "Tutti e due i filtri": fb + fz,
            "B a metà rischio con volatilità alta": mb + Z0, "Stop di B a 2 ATR": stop_b(2) + Z0, "Stop di B a 5 ATR": stop_b(5) + Z0, "Stop di B a 8 ATR": stop_b(8) + Z0}


def _gira(a):
    n, da, al = a
    V.costi("pct")
    C.INIZIO, C.FINE = da, al
    it = sorted([{**i, "rischio": i["f"]} for i in G["it"][n] if da <= i["d_in"] <= al], key=lambda i: (i["d_in"], i["strat"], i["sym"]))
    c = R.Conto({s: d[da - pd.Timedelta(days=30):al] for s, d in G["D"].items()}, "micro", 1, 50.0)
    eq = pd.concat([pd.Series({da - pd.Timedelta(days=1): 50.0}), c.esegui(it)])
    T = pd.DataFrame(c.trades)
    return {"variante": n, "da": da, "al": al, **M.metriche_conto(eq, 50.0), **M.metriche_trade(T), FZ: c.stat["chiusure_forzate"]}, T.assign(variante=n) if al == FINE and da == T5 else None


def main(data, repo):
    P.carica(data)
    G["it"] = prepara()
    lav = [(n, d, FINE) for d in (T5, TRE, ANNO, DA) for n in G["it"]]
    fin = [(n, d, d + pd.DateOffset(years=5)) for d in pd.date_range(DA, T5, freq=pd.DateOffset(months=3)) for n in G["it"]]
    with Pool(4) as p:
        ris = p.map(_gira, lav + fin, 1)
    X, W = pd.DataFrame([a[0] for a in ris[:len(lav)]]), pd.DataFrame([a[0] for a in ris[len(lav):]])
    v = pd.read_csv(f"{repo}/risultati/orb_contro_b.csv")
    for d in (T5, TRE, ANNO, DA):                                      # la base deve ridare il conto gia' pubblicato
        a = v[(v.conto == "B 2% + Rumore 4%") & (v.da == str(d.date())) & (v.capitale == 50)][CF].iloc[0]
        assert abs(X[(X.variante == "Com'è ora") & (X.da == d)][CF].iloc[0] / a - 1) < 1e-9, d
    X.to_csv(f"{repo}/risultati/perdite_conto.csv", index=False)
    W[["variante", "da", CF, DD, PF, FZ]].to_csv(f"{repo}/risultati/perdite_conto_finestre.csv", index=False)
    b, z = (G["T"][s][G["T"][s].g >= P.T5].copy() for s in ("B", "RUM"))
    # la zona: quanto erano arrivati a guadagnare i trade poi persi, e quanti si perdono solo per i costi
    pm, lo = pd.Series(0.0, z.index), z.dir * (z.usc - z.ent) / z.dist
    for s in P.SY:
        t, (O, H, L, _) = G["T"]["RUM"][G["T"]["RUM"].sym == s], G["ZB"][s]
        for n, q in enumerate(t.itertuples()):
            if q.Index in pm.index:
                f = q.j if q.j < 77 else 78
                pm[q.Index] = ((H[n, q.i:f].max() - q.ent) if q.dir > 0 else (q.ent - L[n, q.i:f].min())) / q.dist
    ze, be = z.r <= 0, b.r <= 0
    fg = z.j == 77
    T = ris[0][1]
    D = {"zona": {"trade": len(z), "persi": int(ze.sum()), "vincita_media": z.r[~ze].mean(), "perdita_media": z.r[ze].mean(), "peggiore": z.r.min(), "solo_costi": int((ze & (lo > 0)).sum()), "arrivati_025": float((pm[ze] >= .25).mean()), "arrivati_01": float((pm[ze] >= .1).mean()),
                  "rientro": [int((~fg).sum()), float((z.r[~fg] > 0).mean()), float(z.r[~fg].sum())], "fine": [int(fg.sum()), float((z.r[fg] > 0).mean()), float(z.r[fg].sum())],
                  "migliori_10pc": float(z.r.nlargest(len(z) // 10).sum()), "somma": float(z.r.sum()), "costi": float((lo - z.r).sum())},
         "b": {"trade": len(b), "persi": int(be.sum()), "vincita_media": b.r[~be].mean(), "perdita_media": b.r[be].mean(), "somma": float(b.r.sum()), "somma_persi": float(b.r[be].sum()), "durata_vinti": float((b.b - b.a)[~be].mean()), "durata_persi": float((b.b - b.a)[be].mean()),
               "peggiori": [[t.sym, str(t.g.date()), str(pd.Timestamp(t.d_out).date()), round(t.r, 2)] for t in b.nsmallest(8, "r").itertuples()]},
         "euro": {s: [int((T[T.strat == s].pnl <= 0).sum()), float(T[(T.strat == s) & (T.pnl <= 0)].pnl.sum()), float(T[(T.strat == s) & (T.pnl > 0)].pnl.sum())] for s in ("B", "RUM")}}
    json.dump(D, open(f"{repo}/risultati/perdite_descrizione.json", "w"), indent=1, ensure_ascii=False)
    pd.set_option("display.width", 220, "display.max_rows", 200)
    print(json.dumps(D, indent=1, ensure_ascii=False))
    print(X[["variante", "da", CF, DD, PF, "Trade", "Win rate", "Trade peggiore (€)", FZ]].round(3).to_string(index=False))
    f, g = W.pivot(index="da", columns="variante", values=CF), W.groupby("variante", sort=False)
    print(pd.DataFrame({"mediana": g[CF].median(), "min": g[CF].min(), "calo_max": g[DD].min(), "batte": f.gt(f["Com'è ora"], axis=0).mean()}).round(2).loc[list(G["it"])].to_string())


if __name__ == "__main__":
    main(*sys.argv[1:3])
