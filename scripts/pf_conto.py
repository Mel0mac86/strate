"""Conto da 50 EUR per le strategie con il profit factor piu' alto (dopo cerca_pf.py) e parametri vicini alla vincente.
Uso: python scripts/pf_conto.py <cartella_dati> <cartella_repo>   (meno di 1 minuto)"""
import os, sys
from multiprocessing import Pool
import numpy as np
import pandas as pd

sys.path.insert(0, os.path.dirname(__file__))
import backtest as B  # noqa: E402
import cerca_pf as P  # noqa: E402
import conto_50euro as C  # noqa: E402
import costs as K  # noqa: E402
import metriche as M  # noqa: E402
import ottimizza as O  # noqa: E402
import rsi2_tutti as R  # noqa: E402
import verifica_storica as V  # noqa: E402

G, FINE = V.G, O.FINE
DA, TRE, ANNO, T5 = pd.Timestamp("2004-12-11"), pd.Timestamp("2023-12-11"), pd.Timestamp("2025-12-11"), P.T5
STRAT = {"A": ("RSI(2) < 15, sopra SMA100, esce chiusura > massimo di ieri", ["NAS100"]),
         "B": ("RSI(2) < 15, sopra SMA100, esce RSI > 70", ["NAS100", "SPX500"]),
         "C": ("Sotto la banda di Bollinger 20/2.5, sopra SMA200, esce alla media", sorted(R.INDICI))}


def _intenti(a):
    k, sym = a
    d = G["D"][sym]
    s = np.asarray(P.segnali(d)[STRAT[k][0]], int).copy()
    s[:200] = 0
    return k, O.intenti_periodo(k, sym, d, pd.Series(s, d.index), 1.0, DA, FINE + pd.Timedelta(days=1))


def _gira(a):
    k, rischio, da, cap = a
    V.costi("pct")
    C.INIZIO, C.FINE = da, FINE
    it = sorted([{**i, "rischio": rischio} for i in G["intenti"][k] if i["d_in"] >= da], key=lambda i: (i["d_in"], i["sym"]))
    syms = set(STRAT[k][1]) | set(R.CAMBI)
    c = R.Conto({s: d[da - pd.Timedelta(days=30):] for s, d in G["D"].items() if s in syms}, "micro", 1, cap)
    eq = pd.concat([pd.Series({da - pd.Timedelta(days=1): cap}), c.esegui(it)])
    T = pd.DataFrame(c.trades, columns=None if c.trades else ["pnl"])
    m = {"strategia": k, "rischio": rischio, "da": da, "capitale": cap, **M.metriche_conto(eq, cap), **M.metriche_trade(T), "Saltati per lotto minimo": c.stat["saltati_minimo"],
         "Saltati per margine": c.stat["saltati_margine"], "Chiusure forzate ESMA": c.stat["chiusure_forzate"]}
    assert abs(T.pnl.sum() - m["Guadagno netto (€)"]) < 1e-6 * cap
    f = eq.resample("YE").last()
    return m, {"strategia": k, "rischio": rischio, **{str(x.year): v for x, v in f.items()}} if da == T5 and cap == 50 else None


def vicini(d):
    """PF della vincente cambiando soglia dell'RSI e lunghezza della media, ultimi 5 anni."""
    r2, out = B.rsi(d.close, 2), []
    fl = K.finanziamento_annuo("NAS100", d.index)[0].values
    notti = np.append(np.diff(d.index.values).astype("timedelta64[D]").astype(int), 0)
    cum = np.concatenate([[0], np.cumsum(fl / 36500 * d.close.values * notti)])
    for n in (50, 75, 100, 125, 150, 200):
        for so in (5, 10, 12, 15, 18, 20, 25):
            s = P.stato((r2 < so) & (d.close > d.close.rolling(n).mean()), d.close > d.high.shift())
            s[:200] = 0
            v = np.flatnonzero(np.diff(s)) + 1
            r = []
            for a, b in zip(v[::2], v[1::2]):
                if b + 1 < len(d) and d.index[a + 1] >= T5:
                    e, u = d.open.values[a + 1], d.open.values[b + 1]
                    r.append((u - e - B.costo_lato("NAS100", e) - B.costo_lato("NAS100", u) - cum[b + 1] + cum[a + 1]) / d.atr.values[a])
            out.append({"media": n, "soglia": so, **P.stat(np.array(r))})
    return pd.DataFrame(out)


def main(data, repo):
    G["D"] = {s: B.carica_daily(data, s)["2003":FINE] for s in list(R.INDICI) + R.CAMBI}
    G["pct"] = {s: K.COSTO_LATO[s] / G["D"][s].close[V.T_SCELTA:V.T1].mean() for s in R.INDICI}
    V.costi("pct")
    N = vicini(G["D"]["NAS100"])
    W = pd.read_csv(f"{repo}/risultati/cerca_pf.csv")
    w = W[(W.strategia == STRAT["A"][0]) & (W.mercato == "Nasdaq 100")].iloc[0]
    x = N[(N.media == 100) & (N.soglia == 15)].iloc[0]
    assert x.trade == w.trade and abs(x.pf - w.pf) < 1e-9
    N.to_csv(f"{repo}/risultati/cerca_pf_vicini.csv", index=False)
    with Pool(4) as p:
        G["intenti"] = {k: [] for k in STRAT}
        for k, i in p.map(_intenti, [(k, s) for k, v in STRAT.items() for s in v[1]], 1):
            G["intenti"][k] += i
    lav = [(k, r, d, c) for k in STRAT for r in (.01, .02, .04, .06) for d, c in ((T5, 50.0), (T5, 100.0), (T5, 10000.0), (TRE, 50.0), (ANNO, 50.0), (DA, 50.0))]
    with Pool(4) as p:
        ris = p.map(_gira, lav, 1)
    X = pd.DataFrame([a for a, _ in ris])
    X.to_csv(f"{repo}/risultati/cerca_pf_conto.csv", index=False)
    pd.DataFrame([b for _, b in ris if b]).to_csv(f"{repo}/risultati/cerca_pf_anni.csv", index=False)
    pd.set_option("display.width", 250, "display.max_columns", 50, "display.max_rows", 200)
    print(X[["strategia", "rischio", "da", "capitale", "Capitale finale (€)", "Rendimento annuo composto (CAGR)", "Max drawdown", "Sharpe", "Trade", "Win rate", "Profit factor", "Saltati per lotto minimo", "Saltati per margine", "Chiusure forzate ESMA"]].round(3).to_string(index=False))
    print(pd.DataFrame([b for _, b in ris if b]).round(1).to_string(index=False))


if __name__ == "__main__":
    main(*sys.argv[1:3])
