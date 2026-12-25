"""La strategia che ha guadagnato di piu' con il profit factor piu' alto: 11/12/2021 - 10/12/2026, conto da 50 EUR.

Prende tutte le combinazioni di cerca_pf.py con almeno 50 trade e PF >= 1.5 (da lanciare prima) e simula il conto (lotti minimi, margine ESMA,
effetto composto) a 8 livelli di rischio. Criteri fissati prima di guardare i risultati: sul conto almeno 50 trade, PF >= 2, nessuna chiusura forzata,
calo massimo entro il 50%. Fra quelle che passano vince il capitale finale; la frontiera mostra gli scambi possibili fra PF e guadagno.
Uso: python scripts/pf_guadagno.py <cartella_dati> <cartella_repo>   (circa 1 minuto e mezzo)"""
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

G, FINE, T5 = V.G, O.FINE, P.T5
T10, DA, TRE, ANNO = P.T10, pd.Timestamp("2004-12-11"), pd.Timestamp("2023-12-11"), pd.Timestamp("2025-12-11")
RISCHI = (.01, .02, .03, .04, .05, .06, .08, .10)
SIM = {**{n: [s] for s, n in P.NOMI.items()}, **P.GRUPPI}
CF, CA, DD, PF, FZ = "Capitale finale (€)", "Rendimento annuo composto (CAGR)", "Max drawdown", "Profit factor", "Chiusure forzate ESMA"


def _intenti(sym):
    d, out = G["D"][sym], {}
    for n, s in P.segnali(d).items():
        if (n, sym) in G["serve"]:
            s = np.asarray(s, int).copy()
            s[:200] = 0
            out[n, sym] = pd.Series(s, d.index)
    return {k: {da: O.intenti_periodo(k[0], sym, d, s, 1.0, da, FINE + pd.Timedelta(days=1)) for da in G["date"]} for k, s in out.items()}


def _gira(a, tutto=False):
    n, merc, rischio, da, cap = a
    V.costi("pct")
    C.INIZIO, C.FINE = da, FINE
    ss = SIM[merc]
    it = sorted([{**i, "rischio": rischio} for s in ss for i in G["it"][n, s][da]], key=lambda i: (i["d_in"], i["sym"]))
    c = R.Conto({s: d[da - pd.Timedelta(days=30):] for s, d in G["D"].items() if s in ss or s in R.CAMBI}, "micro", 1, cap)
    eq = pd.concat([pd.Series({da - pd.Timedelta(days=1): cap}), c.esegui(it)])
    T = pd.DataFrame(c.trades, columns=None if c.trades else ["pnl"])
    m = {"strategia": n, "mercato": merc, "rischio": rischio, "da": da, "capitale": cap, **M.metriche_conto(eq, cap), **M.metriche_trade(T),
            "Saltati per lotto minimo": c.stat["saltati_minimo"], "Saltati per margine": c.stat["saltati_margine"], FZ: c.stat["chiusure_forzate"]}
    return (m, T, eq) if tutto else m


def frontiera(X):
    """Righe non battute da nessun'altra insieme per PF e capitale finale."""
    X = X.sort_values([CF, PF], ascending=False)
    return X[X[PF] > X[PF].cummax().shift().fillna(0)]


def prepara(data, serve, date=(T5, DA, TRE, ANNO)):
    """Carica i prezzi e calcola i trade di ogni coppia (strategia, strumento)."""
    G["D"] = {s: B.carica_daily(data, s)["2003":FINE] for s in list(P.NOMI) + [c for c in R.CAMBI if c not in P.NOMI]}
    G["pct"] = {s: K.COSTO_LATO[s] / G["D"][s].close[V.T_SCELTA:V.T1].mean() if s in K.COSTO_LATO else K.COSTO_LATO_PCT[s] for s in P.NOMI}
    G["serve"], G["date"] = serve, date
    with Pool(4) as p:
        G["it"] = {k: v for x in p.imap_unordered(_intenti, sorted({s for _, s in serve}), 1) for k, v in x.items()}


def main(data, repo):
    W = pd.read_csv(f"{repo}/risultati/cerca_pf.csv")
    W = W[(W.trade >= P.MIN) & (W.pf >= 1.5)]
    intra = W.strategia.str.startswith(("ORB", "Overnight"))
    print("candidate", len(W), "| intraday fra le candidate", intra.sum())
    assert not intra.any()
    prepara(data, {(w.strategia, s) for w in W.itertuples() for s in SIM[w.mercato]})
    with Pool(4) as p:
        X = pd.DataFrame(p.map(_gira, [(w.strategia, w.mercato, r, T5, 50.0) for w in W.itertuples() for r in RISCHI], 8))
    X = X.merge(W[["strategia", "mercato", "pf", "pf_prima", "trade_prima"]], on=["strategia", "mercato"])
    X.to_csv(f"{repo}/risultati/pf_guadagno.csv", index=False)
    ok = X[(X.Trade >= P.MIN) & (X[FZ] == 0) & (X[DD] >= -.5)]
    buone = ok[ok[PF] >= 2].sort_values(CF, ascending=False)
    F = frontiera(ok)
    top = pd.concat([buone.drop_duplicates(["strategia", "mercato"]).head(12), F]).drop_duplicates(["strategia", "mercato", "rischio"])
    with Pool(4) as p:
        Y = pd.DataFrame(p.map(_gira, [(t.strategia, t.mercato, t.rischio, d, c) for t in top.itertuples() for d, c in ((DA, 50.0), (TRE, 50.0), (ANNO, 50.0), (T5, 100.0), (T5, 10000.0))], 1))
    Y.to_csv(f"{repo}/risultati/pf_guadagno_periodi.csv", index=False)
    pd.set_option("display.width", 260, "display.max_columns", 50, "display.max_rows", 200, "display.max_colwidth", 70)
    c = ["strategia", "mercato", "rischio", CF, PF, DD, "Sharpe", "Trade", "Win rate", "pf_prima", "Saltati per margine", FZ]
    print("simulazioni", len(X), "ammesse", len(ok), "con PF>=2:", len(buone), "combinazioni", buone.drop_duplicates(["strategia", "mercato"]).shape[0])
    print("\nPF>=2, una riga per combinazione"); print(buone.drop_duplicates(["strategia", "mercato"])[c].head(15).round(3).to_string(index=False))
    print("\nfrontiera"); print(F[c].round(3).to_string(index=False))
    print("\nsenza limiti"); print(X.sort_values(CF, ascending=False)[c].head(8).round(3).to_string(index=False))
    print("\naltri periodi"); print(Y[["strategia", "mercato", "rischio", "da", "capitale", CF, DD, PF, "Trade", FZ]].round({CF: 1, DD: 3, PF: 2}).to_string(index=False))


if __name__ == "__main__":
    main(*sys.argv[1:3])
