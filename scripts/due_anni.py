"""Quale strategia ha guadagnato di piu' negli ultimi 2 anni (11/12/2024 - 10/12/2026) su un conto da 50 EUR?

71 varianti di cerca_pf.py su 31 CFD e 8 gruppi, l'ORB, i due portafogli RSI(2) dei test precedenti (11 e 13 CFD) e la strategia B con le regole di
martingala. Ogni combinazione con almeno 20 trade nei 2 anni e in guadagno viene simulata al 2, 4, 6 e 10% di rischio. Le migliori vengono poi
controllate sui 2 anni prima, 5 anni e 22 anni. Uso: python scripts/due_anni.py <cartella_dati> <cartella_repo>   (circa 2 minuti)"""
import os, random, sys
from multiprocessing import Pool
import numpy as np
import pandas as pd

sys.path.insert(0, os.path.dirname(__file__))
import pf_guadagno as Q  # noqa: E402
from b_antimartingala import MART  # noqa: E402
from pf_guadagno import B, C, CF, DA, DD, FINE, FZ, G, K, M, P, PF, R, T5, V  # noqa: E402

DUE, PRIMA, ANNO = pd.Timestamp("2024-12-11"), pd.Timestamp("2022-12-11"), Q.ANNO
RISCHI = (.02, .04, .06, .10)
RSI = "RSI(2) < 10, sopra SMA200, esce chiusura > SMA5"
STRAT_B = "RSI(2) < 15, sopra SMA100, esce RSI > 70"
SIM = {**Q.SIM, "11 CFD in guadagno": ["SPX500", "NAS100", "US30", "US2000", "ES35", "NL25", "JP225", "HK33", "CHINAH", "XCUUSD", "LTCUSD"],
       "13 indici e metalli": ["SPX500", "NAS100", "US30", "US2000", "DE30", "EU50", "ES35", "NL25", "JP225", "HK33", "CHINAH", "XAUUSD", "XCUUSD"]}
ORB = {f"ORB {m} minuti{', obiettivo 1R' if t else ''}": (m, t) for m in (15, 30, 60) for t in (None, 1.0)}


def _orb(sym):
    m5 = B.carica_5m(G["data"], sym, "America/New_York", dal="2003")
    C.INIZIO, C.FINE = DA, FINE
    return {(n, sym): C.intenti_orb(n, sym, B.trades_orb(m5, G["D"][sym], "09:30", m, "16:00", t), 1.0) for n, (m, t) in ORB.items()}


def _pf(k):
    """Trade e PF in ATR (senza swap e costi: serve solo a scartare chi perde) nei 2 anni."""
    n, merc = k
    r = np.array([i["dir"] * (i["px_out"] - i["px_in"]) / i["base"] for s in SIM[merc] for i in G["it"][n, s][DUE] if i["d_in"] >= DUE])
    return len(r), r.sum()


def _gira(a, tutto=False, seme=None):
    n, merc, rischio, regola, da, al, cap = a
    V.costi("pct")
    C.INIZIO, C.FINE = da, al
    ss = SIM[merc]
    ordine = sorted(ss)
    if seme is not None:
        random.Random(seme).shuffle(ordine)
    it = sorted([{**i, "rischio": rischio} for s in ss for i in G["it"][n, s][da] if da <= i["d_in"] <= al], key=lambda i: (i["d_in"], ordine.index(i["sym"])))
    c = R.Conto({s: d[da - pd.Timedelta(days=30):al] for s, d in G["D"].items() if s in ss or s in R.CAMBI}, "micro", 1, cap)
    c.anti = MART[regola][1]
    eq = pd.concat([pd.Series({da - pd.Timedelta(days=1): cap}), c.esegui(it)])
    T = pd.DataFrame(c.trades, columns=None if c.trades else ["pnl"])
    m = {"strategia": n, "mercato": merc, "rischio": rischio, "regola": regola, "da": da, "al": al, "capitale": cap, **M.metriche_conto(eq, cap), **M.metriche_trade(T),
         "Saltati per lotto minimo": c.stat["saltati_minimo"], "Saltati per margine": c.stat["saltati_margine"], FZ: c.stat["chiusure_forzate"]}
    return (m, T, eq) if tutto else m


def prepara(data, serve=None):
    G["data"] = data
    # tutte le coppie strategia-strumento, senza le strategie intraday
    nomi = pd.read_csv(os.path.join(os.path.dirname(__file__), "../risultati/cerca_pf.csv")).strategia.unique()
    serve = serve or {(n, s) for n in nomi if not n.startswith(("ORB", "Overnight")) for s in P.NOMI}
    Q.prepara(data, serve, (DUE, PRIMA, T5, DA, ANNO))
    with Pool(2) as p:
        for x in p.map(_orb, ["NAS100", "SPX500"]):
            G["it"].update({k: {d: v for d in G["date"]} for k, v in x.items()})


def main(data, repo):
    prepara(data)
    W = pd.read_csv(f"{repo}/risultati/cerca_pf.csv")[["strategia", "mercato"]]
    combo = [tuple(x) for x in W.itertuples(index=False) if not x.strategia.startswith("Overnight") and all((x.strategia, s) in G["it"] for s in SIM[x.mercato])]
    combo += [(RSI, "11 CFD in guadagno"), (RSI, "13 indici e metalli")]
    combo = [k for k in combo if (lambda z: z[0] >= 20 and z[1] > 0)(_pf(k))]
    lav = [(*k, r, "fisso", DUE, FINE, 50.0) for k in combo for r in RISCHI] + [(STRAT_B, "S&P 500 + Nasdaq", r, m, DUE, FINE, 50.0) for m in ("classica", "limitata", "morbida", "dalembert") for r in RISCHI]
    with Pool(4) as p:
        X = pd.DataFrame(p.map(_gira, lav, 8))
    X.to_csv(f"{repo}/risultati/due_anni.csv", index=False)
    X = X.sort_values(CF, ascending=False)
    ok = X[(X[DD] >= -.5) & (X[FZ] == 0) & (X.Trade >= 20)]
    ch = ["strategia", "mercato", "rischio", "regola"]
    b = X[(X.strategia == STRAT_B) & (X.mercato == "S&P 500 + Nasdaq") & (X.rischio.isin((.02, .04))) & (X.regola == "fisso")]
    top = pd.concat([X.drop_duplicates(["strategia", "mercato", "regola"]).head(8), ok.drop_duplicates(["strategia", "mercato", "regola"]).head(12), b]).drop_duplicates(ch)
    with Pool(4) as p:
        Y = pd.DataFrame(p.map(_gira, [(*[t[c] for c in ch], d, a, c) for _, t in top.iterrows() for d, a, c in ((PRIMA, DUE - pd.Timedelta(days=1), 50.0), (ANNO, FINE, 50.0), (T5, FINE, 50.0), (DA, FINE, 50.0), (DUE, FINE, 10000.0))], 1))
    Y.to_csv(f"{repo}/risultati/due_anni_periodi.csv", index=False)
    pd.set_option("display.width", 260, "display.max_columns", 50, "display.max_rows", 200, "display.max_colwidth", 66)
    c = ch + [CF, DD, PF, "Trade", "Win rate", FZ]
    print("combinazioni", len(combo), "simulazioni", len(X), "ammesse", len(ok))
    print("\nsenza limiti"); print(X[c].head(12).round(3).to_string(index=False))
    print("\ncalo <= 50%, nessuna forzata"); print(ok.drop_duplicates(["strategia", "mercato", "regola"])[c].head(15).round(3).to_string(index=False))
    Z = Y.assign(p=Y.da.dt.strftime("%Y") + "_" + Y.capitale.astype(int).astype(str)).pivot_table(index=ch, columns="p", values=[CF, DD, FZ], sort=False)
    print("\naltri periodi"); print(Z[CF].round(1).join(Z[DD].round(2), rsuffix="_dd").join(Z[FZ], rsuffix="_fz").reset_index().to_string(index=False))


if __name__ == "__main__":
    main(*sys.argv[1:3])
