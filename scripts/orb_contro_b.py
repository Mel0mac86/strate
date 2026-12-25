"""ORB base, ORB migliorata e zona di rumore contro la strategia B sullo stesso conto da 50 EUR, da sole e insieme.
Scrive risultati/orb_contro_b*.csv. Uso (dopo orb_migliorata.py): python scripts/orb_contro_b.py <cartella_dati> <cartella_repo>   (circa 1 minuto)"""
import json, os, sys
from multiprocessing import Pool
import pandas as pd

sys.path.insert(0, os.path.dirname(__file__))
import orb_migliorata as Z  # noqa: E402
from b_antimartingala import ANNO, B, C, DA, FINE, G, K, M, Q, R, SY, T5, TRE, V  # noqa: E402

CF, DD, PF, FZ = "Capitale finale (€)", "Max drawdown", "Profit factor", "Chiusure forzate ESMA"
RUM = (1.5, "lunghi e corti", "sempre")
# nome: {strategia: rischio}. Rischio = perdita allo stop per l'ORB, 1 ATR giornaliero per B e zona di rumore
CONTI = {"ORB base 2%": {"ORB": .02}, "ORB base 4%": {"ORB": .04}, "ORB migliorata 2%": {"ORB+": .02}, "ORB migliorata 4%": {"ORB+": .04},
         "Rumore 2%": {"RUM": .02}, "Rumore 4%": {"RUM": .04}, "Rumore 6%": {"RUM": .06}, "Rumore 10%": {"RUM": .10}, "B 2%": {"B": .02}, "B 4%": {"B": .04},
         "B 2% + Rumore 4%": {"B": .02, "RUM": .04}, "B 2% + Rumore 6%": {"B": .02, "RUM": .06}, "B 4% + Rumore 4%": {"B": .04, "RUM": .04}, "B 4% + Rumore 6%": {"B": .04, "RUM": .06}}


def intraday(nome, T):
    return [dict(strat=nome, sym=t.sym, dir=int(t.dir), d_in=t.g, px_in=t.ent, d_out=t.g, px_out=t.usc, base=t.dist, tipo="I", k_in=1.0 if nome == "RUM" else 1.5, k_out=1.5 if t.fermato else 1.0, stop=t.peggio, rischio=1.0) for t in T.itertuples()]


def _gira(a):
    n, da, al, cap = a
    V.costi("pct")
    C.INIZIO, C.FINE = da, al
    it = [{**i, "rischio": r} for s, r in CONTI[n].items() for i in G["it"][s] if da <= i["d_in"] <= al]
    it.sort(key=lambda i: (i["d_in"], i["strat"], i["sym"]))
    c = R.Conto({s: d[da - pd.Timedelta(days=30):al] for s, d in G["D"].items()}, "micro", 1, cap)
    eq = pd.concat([pd.Series({da - pd.Timedelta(days=1): cap}), c.esegui(it)])
    T = pd.DataFrame(c.trades, columns=None if c.trades else ["pnl"])
    m = {"conto": n, "da": da, "al": al, "capitale": cap, **M.metriche_conto(eq, cap), **M.metriche_trade(T), "Saltati per lotto minimo": c.stat["saltati_minimo"], "Saltati per margine": c.stat["saltati_margine"], FZ: c.stat["chiusure_forzate"]}
    assert abs(T.pnl.sum() - m["Guadagno netto (€)"]) < 1e-6 * cap
    for s in CONTI[n]:
        m[f"Guadagno {s}"] = T[T.strat == s].pnl.sum() if len(T) else 0
    an = {"conto": n, "da": da, **{str(x.year): y for x, y in eq.resample("YE").last().items()}} if al == FINE and cap == 50 and da in (T5, DA) else None
    return m, an, eq.pct_change() if al == FINE and cap == 10000 and da == DA else None


def main(data, repo):
    Z.carica(data)
    S = Z.scegli(pd.read_csv(f"{repo}/risultati/orb_migliorata.csv"))
    assert S.iloc[0].par == repr(RUM) and S.iloc[0].mercato == "Nasdaq + S&P 500"
    m = S[S.nome.str.startswith("ORB")].iloc[0]                       # la migliore fra le ORB classiche, scelta sul 2004-2021
    piu = {"nome": m.nome, "mercato": m.mercato, "par": m.par}
    pu = next(p for p in Z.ORB if repr(p) == m.par)
    TT = {"ORB": Z.trade("NAS100", Z.BASE), "ORB+": pd.concat([Z.trade(s, pu) for s in Z.MERCATI[m.mercato]]), "RUM": pd.concat([Z.trade(s, RUM) for s in SY])}
    # stress della zona di rumore: costi doppi e tripli, ingressi e uscite 5 e 15 minuti dopo
    st = []
    for t, k, rit in (("Normale", 1, 0), ("Costi doppi", 2, 0), ("Costi tripli", 3, 0), ("5 minuti di ritardo", 1, 1), ("15 minuti di ritardo", 1, 3)):
        x = pd.concat([Z.rumore({**G["S"][s], "k": G["S"][s]["k"] * k}, *RUM, rit) for s in SY])
        x = x[x.g >= Z.INIZIO]
        st.append({"prova": t, **{f"{a}_prima": b for a, b in Z.stat(x[x.g < T5].r.values).items()}, **{f"{a}_dopo": b for a, b in Z.stat(x[x.g >= T5].r.values).items()}})
    x = TT["RUM"]
    pt = (x.dir * (x.usc - x.ent) - 2 * x.sym.map(K.COSTO_LATO)) / x.dist         # costo fisso in punti (quello di oggi) invece che in percentuale del prezzo
    st.append({"prova": "Costi fissi in punti", **{f"{a}_prima": b for a, b in Z.stat(pt[x.g < T5].values).items()}, **{f"{a}_dopo": b for a, b in Z.stat(pt[x.g >= T5].values).items()}})
    vic = []
    for mu, gi, pa in [(m, 14, 6) for m in (.5, 1, 1.25, 1.75, 2, 2.5)] + [(1.5, g, 6) for g in (5, 10, 30, 60)] + [(1.5, 14, q) for q in (1, 3, 12)]:
        y = pd.concat([Z.rumore(G["S"][s], mu, "lunghi e corti", "sempre", 0, gi, pa) for s in SY])
        y = y[y.g >= Z.INIZIO]
        vic.append({"mult": mu, "giorni": gi, "minuti": 5 * pa, "prima": Z.stat(y[y.g < T5].r.values)["pf"], "dopo": Z.stat(y[y.g >= T5].r.values)["pf"]})
    G["D"] = {s: B.carica_daily(data, s)["2003":FINE] for s in SY + R.CAMBI}
    V.costi("pct")
    for n, x in TT.items():
        fuori = [t.g for t in x.itertuples() if t.g not in G["D"][t.sym].index]
        print(n, len(x), "trade in giorni senza candela giornaliera:", len(fuori))
        assert len(fuori) < 5
    G["it"] = {**{n: intraday(n, x) for n, x in TT.items()}, "B": [i for s in SY for i in Q._intenti(("B", s))[1]]}
    lav = [(n, d, FINE, c) for d, c in ((T5, 50.0), (TRE, 50.0), (ANNO, 50.0), (DA, 50.0), (T5, 100.0), (T5, 10000.0), (DA, 10000.0)) for n in CONTI]
    fin = [(n, d, d + pd.DateOffset(years=5), 50.0) for d in pd.date_range(DA, T5, freq=pd.DateOffset(months=3)) for n in CONTI]
    with Pool(4) as p:
        ris = p.map(_gira, lav + fin, 1)
    X, W = pd.DataFrame([a[0] for a in ris[:len(lav)]]), pd.DataFrame([a[0] for a in ris[len(lav):]])
    P = pd.read_csv(f"{repo}/risultati/cerca_pf_conto.csv")
    for r in (.02, .04):
        a = P[(P.strategia == "B") & (P.rischio == r) & (P.capitale == 50) & (P.da == "2021-12-11")][CF].iloc[0]
        assert abs(X[(X.conto == f"B {r:.0%}") & (X.da == T5) & (X.capitale == 50)][CF].iloc[0] - a) < 1e-6
    E = {a[0]["conto"]: a[2] for a in ris if a[2] is not None}
    corr = float(E["B 2%"].corr(E["Rumore 4%"]))
    X.to_csv(f"{repo}/risultati/orb_contro_b.csv", index=False)
    pd.DataFrame([a[1] for a in ris if a[1]]).to_csv(f"{repo}/risultati/orb_contro_b_anni.csv", index=False)
    W[["conto", "da", CF, DD, PF, FZ]].to_csv(f"{repo}/risultati/orb_contro_b_finestre.csv", index=False)
    json.dump({"migliorata": piu, "stress": st, "correlazione": corr, "vicini": vic}, open(f"{repo}/risultati/orb_contro_b.json", "w"), indent=1, ensure_ascii=False)
    pd.set_option("display.width", 220, "display.max_rows", 200, "display.max_columns", 40)
    print(piu, "correlazione B-rumore", round(corr, 2)); print(pd.DataFrame(st).round(3).to_string(index=False))
    print(X[["conto", "da", "capitale", CF, DD, PF, "Sharpe", "Trade", "Win rate", "Saltati per lotto minimo", "Saltati per margine", FZ]].round({CF: 2, DD: 3, PF: 2, "Sharpe": 2, "Win rate": 3}).to_string(index=False))
    f, g = W.pivot(index="da", columns="conto", values=CF), W.groupby("conto", sort=False)
    print(len(f)); print(pd.DataFrame({"mediana": g[CF].median(), "min": g[CF].min(), "max": g[CF].max(), "sotto50": g[CF].apply(lambda x: (x < 50).mean()), "calo_max": g[DD].min(), "calo_med": g[DD].median(), "forzate": g[FZ].apply(lambda x: (x > 0).mean()), "batte_B2": f.gt(f["B 2%"], axis=0).mean(), "batte_B4": f.gt(f["B 4%"], axis=0).mean()}).round(2).loc[list(CONTI)].to_string())


if __name__ == "__main__":
    main(*sys.argv[1:3])
