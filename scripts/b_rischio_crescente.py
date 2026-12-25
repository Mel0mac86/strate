"""Strategia B (Nasdaq + S&P 500) con un rischio che cambia quando il conto cresce. Se il conto riscende sotto la soglia, il rischio torna giu'.
1) ultimo anno, 3, 5 e 22 anni  2) conti da 50 EUR aperti ogni mese dal dicembre 2004 e tenuti 5 anni.
Scrive risultati/b_rischio_crescente*.csv. Uso: python scripts/b_rischio_crescente.py <cartella_dati> <cartella_repo>   (circa 1 minuto)"""
import os, sys
from multiprocessing import Pool
import pandas as pd

sys.path.insert(0, os.path.dirname(__file__))
from b_antimartingala import ANNO, B, C, DA, FINE, G, K, M, Q, R, SY, T5, TRE, V  # noqa: E402

# (multiplo del capitale iniziale, rischio): con 50 EUR ×2 = 100 EUR, ×4 = 200 EUR, ×8 = 400 EUR
VAR = {"f2": ("Fisso 2%", [(0, .02)]), "f4": ("Fisso 4%", [(0, .04)]), "f6": ("Fisso 6%", [(0, .06)]),
       "2-3-4": ("2%, poi 3% da 100 € e 4% da 200 €", [(0, .02), (2, .03), (4, .04)]),
       "2-4-6": ("2%, poi 4% da 100 € e 6% da 200 €", [(0, .02), (2, .04), (4, .06)]),
       "4-5-6": ("4%, poi 5% da 100 € e 6% da 200 €", [(0, .04), (2, .05), (4, .06)]),
       "4-6-8": ("4%, poi 6% da 100 € e 8% da 200 €", [(0, .04), (2, .06), (4, .08)]),
       "4-10": ("4%, poi 10% da 100 €", [(0, .04), (2, .10)]),
       "4-3-2": ("Il contrario: 4%, poi 3% da 100 € e 2% da 200 €", [(0, .04), (2, .03), (4, .02)])}
CF = "Capitale finale (€)"


def _gira(a):
    v, da, al, cap = a
    V.costi("pct")
    C.INIZIO, C.FINE = da, al
    sc = VAR[v][1]
    it = sorted([{**i, "rischio": sc[0][1]} for i in G["it"] if da <= i["d_in"] <= al], key=lambda i: (i["d_in"], i["sym"]))
    c = R.Conto({s: d[da - pd.Timedelta(days=30):al] for s, d in G["D"].items()}, "micro", 1, cap)
    c.anti = {"tipo": "conto", "scalini": [(m, r / sc[0][1]) for m, r in sc]} if len(sc) > 1 else None
    eq = pd.concat([pd.Series({da - pd.Timedelta(days=1): cap}), c.esegui(it)])
    T = pd.DataFrame(c.trades)
    m = {"variante": v, "da": da, "al": al, "capitale": cap, **M.metriche_conto(eq, cap), **M.metriche_trade(T), "Saltati per lotto minimo": c.stat["saltati_minimo"], "Saltati per margine": c.stat["saltati_margine"],
         "Chiusure forzate ESMA": c.stat["chiusure_forzate"], "Data chiusura forzata": ", ".join(sorted({f"{t:%d/%m/%Y}" for t in T[T.motivo.str.contains("forzata")].uscita})),
         "Rischio medio chiesto": sc[0][1] * sum(c.molt_usati) / len(c.molt_usati)}
    assert abs(T.pnl.sum() - m["Guadagno netto (€)"]) < 1e-6 * cap
    return m, {"variante": v, **{str(x.year): y for x, y in eq.resample("YE").last().items()}} if (da, al, cap) == (T5, FINE, 50.0) else None


def main(data, repo):
    G["D"] = {s: B.carica_daily(data, s)["2003":FINE] for s in SY + R.CAMBI}
    G["pct"] = {s: K.COSTO_LATO[s] / G["D"][s].close[V.T_SCELTA:V.T1].mean() for s in SY}
    V.costi("pct")
    G["it"] = [i for s in SY for i in Q._intenti(("B", s))[1]]
    lav = [(v, d, FINE, c) for d, c in ((T5, 50.0), (TRE, 50.0), (ANNO, 50.0), (DA, 50.0), (T5, 100.0), (T5, 10000.0)) for v in VAR]
    fin = [(v, d, d + pd.DateOffset(years=5), 50.0) for d in pd.date_range(DA, T5, freq=pd.DateOffset(months=1)) for v in VAR]
    with Pool(4) as p:
        ris = p.map(_gira, lav + fin, 8)
    X, W = pd.DataFrame([a for a, _ in ris[:len(lav)]]), pd.DataFrame([a for a, _ in ris[len(lav):]])
    P = pd.read_csv(f"{repo}/risultati/cerca_pf_conto.csv")
    for v, r in (("f2", .02), ("f4", .04), ("f6", .06)):      # il rischio fisso deve ridare i numeri gia' pubblicati
        for d in (T5, TRE, ANNO, DA):
            a = P[(P.strategia == "B") & (P.rischio == r) & (P.capitale == 50) & (P.da == str(d.date()))][CF].iloc[0]
            assert abs(X[(X.variante == v) & (X.da == d) & (X.capitale == 50)][CF].iloc[0] - a) < 1e-6
    X.to_csv(f"{repo}/risultati/b_rischio_crescente.csv", index=False)
    pd.DataFrame([b for _, b in ris if b]).to_csv(f"{repo}/risultati/b_rischio_crescente_anni.csv", index=False)
    W[["variante", "da", CF, "Max drawdown", "Profit factor", "Chiusure forzate ESMA"]].to_csv(f"{repo}/risultati/b_rischio_crescente_finestre.csv", index=False)
    pd.set_option("display.width", 220, "display.max_rows", 200)
    print(X[["variante", "da", "capitale", CF, "Max drawdown", "Profit factor", "Sharpe", "Trade", "Rischio medio chiesto", "Chiusure forzate ESMA", "Data chiusura forzata"]].round({CF: 2, "Max drawdown": 3, "Profit factor": 2, "Sharpe": 2, "Rischio medio chiesto": 4}).to_string(index=False, max_colwidth=36))
    f, g = W.pivot(index="da", columns="variante", values=CF), W.groupby("variante", sort=False)
    print(pd.DataFrame({"mediana": g[CF].median(), "min": g[CF].min(), "max": g[CF].max(), "sotto50": g[CF].apply(lambda x: (x < 50).mean()), "calo_med": g["Max drawdown"].median(), "calo_max": g["Max drawdown"].min(),
          "forzate": g["Chiusure forzate ESMA"].apply(lambda x: (x > 0).mean()), "batte_f4": f.gt(f.f4, axis=0).mean(), "batte_f2": f.gt(f.f2, axis=0).mean()}).round(2).loc[list(VAR)].to_string())


if __name__ == "__main__":
    main(*sys.argv[1:3])
