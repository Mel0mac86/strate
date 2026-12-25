"""Strategia B (RSI(2) < 15 sopra SMA100, uscita RSI > 70, Nasdaq + S&P 500) con rischio 4% e antimartingala: stesse regole di anti_martingala.py.
Ogni variante e' confrontata anche con un rischio fisso uguale al suo rischio medio. Scrive risultati/b_antimartingala.csv, _anni.csv.
Con "martingala" come terzo argomento prova invece la martingala (rischio piu' alto dopo le perdite) e scrive risultati/b_martingala*.csv.
Uso: python scripts/b_antimartingala.py <cartella_dati> <cartella_repo> [martingala]"""
import os, sys
from multiprocessing import Pool
import numpy as np
import pandas as pd

sys.path.insert(0, os.path.dirname(__file__))
import backtest as B  # noqa: E402
import conto_50euro as C  # noqa: E402
import costs as K  # noqa: E402
import metriche as M  # noqa: E402
import pf_conto as Q  # noqa: E402
import rsi2_tutti as R  # noqa: E402
import verifica_storica as V  # noqa: E402

G, FINE, T5, DA, TRE, ANNO, BASE = V.G, Q.FINE, Q.T5, Q.DA, Q.TRE, Q.ANNO, .04
SY = ["NAS100", "SPX500"]
VAR = {"fisso": ("Rischio fisso 4%", None),
       "morbida": ("Morbida: ×1,25 dopo ogni vincita, massimo ×2 (8%)", {"tipo": "streak", "su": 1.25, "giu": None, "max": 2.0, "min": 1.0}),
       "classica": ("Classica: ×1,5 dopo ogni vincita, massimo ×3 (12%)", {"tipo": "streak", "su": 1.5, "giu": None, "max": 3.0, "min": 1.0}),
       "paroli": ("Paroli: raddoppia per 3 vincite (4%, 8%, 16%), poi riparte", {"tipo": "paroli", "passi": 3}),
       "dimezza": ("Dimezza dopo ogni perdita (minimo 1%), torna al 4% con una vincita", {"tipo": "streak", "su": None, "giu": .5, "max": 1.0, "min": .25}),
       "doppia": ("×1,5 dopo una vincita, metà dopo una perdita (da 1% a 12%)", {"tipo": "streak", "su": 1.5, "giu": .5, "max": 3.0, "min": .25}),
       "curva": ("6% se il conto è sopra la sua media a 20 giorni, 2% se è sotto", {"tipo": "equity", "n": 20, "sopra": 1.5, "sotto": .5})}

MART = {"fisso": VAR["fisso"],
        "classica": ("Classica: raddoppia dopo ogni perdita, massimo ×8 (32%)", {"tipo": "streak", "su": None, "giu": 2.0, "min": 1.0, "max": 8.0}),
        "infinita": ("Senza tetto: raddoppia sempre dopo ogni perdita", {"tipo": "streak", "su": None, "giu": 2.0, "min": 1.0, "max": 1024.0}),
        "limitata": ("Limitata: raddoppia una volta sola (massimo 8%)", {"tipo": "streak", "su": None, "giu": 2.0, "min": 1.0, "max": 2.0}),
        "morbida": ("Morbida: ×1,5 dopo ogni perdita, massimo ×3 (12%)", {"tipo": "streak", "su": None, "giu": 1.5, "min": 1.0, "max": 3.0}),
        "dalembert": ("D'Alembert: +2% dopo una perdita, −2% dopo una vincita (da 4% a 12%)", {"tipo": "dalembert", "passo": .5, "min": 1.0, "max": 3.0}),
        "recupero": ("Recupero: 8% quando il conto è sotto il massimo di oltre il 20%", {"tipo": "freno", "freno": (.20, 2.0)})}


def _gira(a):
    v, rischio, da, cap = a
    V.costi("pct")
    C.INIZIO, C.FINE = da, FINE
    it = sorted([{**i, "rischio": rischio} for i in G["it"] if i["d_in"] >= da], key=lambda i: (i["d_in"], i["sym"]))
    c = R.Conto({s: d[da - pd.Timedelta(days=30):] for s, d in G["D"].items()}, "micro", 1, cap)
    regola = {**VAR, **G["var"]}[v][1] if not v.startswith("pari ") else None
    if regola and regola["tipo"] == "freno":
        c.freno = regola["freno"]
    else:
        c.anti = regola
    eq = pd.concat([pd.Series({da - pd.Timedelta(days=1): cap}), c.esegui(it)])
    T = pd.DataFrame(c.trades)
    m = {"variante": v, "rischio": rischio, "da": da, "capitale": cap, **M.metriche_conto(eq, cap), **M.metriche_trade(T), "Rischio medio chiesto": rischio * np.mean(c.molt_usati),
         "Saltati per lotto minimo": c.stat["saltati_minimo"], "Saltati per margine": c.stat["saltati_margine"], "Chiusure forzate ESMA": c.stat["chiusure_forzate"],
         "Data chiusura forzata": ", ".join(sorted({f"{t:%d/%m/%Y}" for t in T[T.motivo.str.contains("forzata")].uscita}))}
    assert abs(T.pnl.sum() - m["Guadagno netto (€)"]) < 1e-6 * cap
    return m, {"variante": v, "da": da, **{str(x.year): y for x, y in eq.resample("YE").last().items()}} if cap == 50 else None


def main(data, repo, tipo="antimartingala"):
    G["var"] = VARIANTI = {"antimartingala": VAR, "martingala": MART}[tipo]
    G["D"] = {s: B.carica_daily(data, s)["2003":FINE] for s in SY + R.CAMBI}
    G["pct"] = {s: K.COSTO_LATO[s] / G["D"][s].close[V.T_SCELTA:V.T1].mean() for s in SY}
    V.costi("pct")
    G["it"] = [i for s in SY for i in Q._intenti(("B", s))[1]]
    per = [(T5, 50.0), (TRE, 50.0), (ANNO, 50.0), (DA, 50.0), (T5, 100.0), (T5, 10000.0), (DA, 10000.0)]
    with Pool(4) as p:
        ris = p.map(_gira, [(v, BASE, d, c) for d, c in per for v in VARIANTI], 1)
        X = pd.DataFrame([a for a, _ in ris])
        # rischio fisso uguale al rischio medio della variante, stesso periodo e capitale
        pari = p.map(_gira, [(f"pari {m.variante}", m._asdict()["r"], m.da, m.capitale) for m in X.assign(r=X["Rischio medio chiesto"]).itertuples() if m.variante != "fisso"], 1)
    X = pd.concat([X, pd.DataFrame([a for a, _ in pari])])
    P = pd.read_csv(f"{repo}/risultati/cerca_pf_conto.csv")
    x = P[(P.strategia == "B") & (P.rischio == BASE) & (P.capitale == 50)].set_index("da")["Capitale finale (€)"]
    for d in (T5, TRE, ANNO, DA):      # il rischio fisso deve ridare i numeri gia' pubblicati
        assert abs(X[(X.variante == "fisso") & (X.da == d) & (X.capitale == 50)]["Capitale finale (€)"].iloc[0] - x[str(d.date())]) < 1e-6
    X.to_csv(f"{repo}/risultati/b_{tipo}.csv", index=False)
    pd.DataFrame([b for _, b in ris if b]).to_csv(f"{repo}/risultati/b_{tipo}_anni.csv", index=False)
    # dopo una vincita e' piu' facile vincere? risultato in ATR del trade dopo, in base all'ultimo trade chiuso prima dell'ingresso
    T = pd.DataFrame([{"e": i["d_in"], "u": i["d_out"].normalize(), "r": (i["px_out"] - i["px_in"]) / i["base"]} for i in G["it"]]).sort_values("u")
    T["prec"] = [T[(T.u <= e)].r.iloc[-1] if (T.u <= e).any() else np.nan for e in T.e]
    T = T.dropna()
    S = T.groupby(T.prec > 0).r.agg(["count", lambda r: (r > 0).mean(), "mean"]); S.columns = ["trade", "vincenti", "media_atr"]; S.index = ["dopo una perdita", "dopo una vincita"]
    S.to_csv(f"{repo}/risultati/b_{tipo}_dipendenza.csv", index_label="caso")
    pd.set_option("display.width", 250, "display.max_columns", 50, "display.max_rows", 200)
    print(X[["variante", "rischio", "da", "capitale", "Capitale finale (€)", "Max drawdown", "Profit factor", "Sharpe", "Trade", "Win rate", "Rischio medio chiesto", "Saltati per margine", "Chiusure forzate ESMA", "Data chiusura forzata"]].round({"rischio": 4, "Capitale finale (€)": 2, "Max drawdown": 3, "Profit factor": 2, "Sharpe": 2, "Win rate": 3, "Rischio medio chiesto": 4}).to_string(index=False))
    print(S)


if __name__ == "__main__":
    main(*sys.argv[1:4])
