"""RSI(2) su 13 indici e metalli + trend Donchian 55/20 solo long su oro e rame, su un conto unico (mql4/RSI2_TREND.mq4).

  1. ultimi 3 anni, ultimo anno e 23 anni con diversi rischi per le due strategie
  2. fragilita': 40 ordini diversi in cui eseguire i trade dello stesso giorno (decide chi trova margine libero)
  3. l'Expert Advisor vero nell'emulatore di MT4, sui prezzi a 5 minuti: confronto trade per trade, riavvii, ritardi, lotti di un broker normale

Uso: python scripts/rsi2_trend.py <cartella_dati> <cartella_repo> <cartella_lavoro> [capitale, 50 se manca]   (circa 1 minuto e mezzo)
Con un capitale diverso da 50 i risultati vanno in risultati/rsi2_trend_<capitale>*"""
import json, os, random, subprocess, sys
from multiprocessing import Pool
import numpy as np
import pandas as pd

sys.path.insert(0, os.path.dirname(__file__))
import backtest as B  # noqa: E402
import conto_50euro as C  # noqa: E402
import costs as K  # noqa: E402
import metriche as M  # noqa: E402
import ottimizza as O  # noqa: E402
import rsi2_tutti as R  # noqa: E402
import rsi2_ultimo_anno as U  # noqa: E402,F401  (registra il Nikkei in yen)
import verifica_storica as V  # noqa: E402

G, FINE = V.G, O.FINE
DA, TRE, ANNO = pd.Timestamp("2003-12-11"), pd.Timestamp("2023-12-11"), pd.Timestamp("2025-12-11")
STRUMENTI = sorted(["SPX500", "NAS100", "US30", "US2000", "DE30", "EU50", "ES35", "NL25", "JP225Y", "HK33", "CHINAH", "XAUUSD", "XCUUSD"])
TREND = ["XAUUSD", "XCUUSD"]
CONF = [(.02, 0), (.01, 0), (0, .02), (.02, .01), (.02, .02), (.01, .02), (.01, .01), (.005, .01)]


def _gira(a):
    prova, rr, rt, da, cap, seme = a
    V.costi("pct")
    C.INIZIO, C.FINE = da, FINE
    ordine = STRUMENTI[:]
    if seme is not None:
        random.Random(seme).shuffle(ordine)
    rischio = {"RSI2": rr, "TREND": rt}
    it = [{**i, "rischio": rischio[i["strat"]]} for i in sorted(G["intenti"], key=lambda i: (i["d_in"], i["strat"], ordine.index(i["sym"]))) if i["d_in"] >= da and rischio[i["strat"]] > 0]
    c = R.Conto({s: d[da - pd.Timedelta(days=30):] for s, d in G["D"].items()}, "micro", 1, cap)
    eq = c.esegui(it)
    eq = pd.concat([pd.Series({da - pd.Timedelta(days=1): cap}), eq])
    T = pd.DataFrame(c.trades)
    m = {"prova": prova, "rischio_rsi": rr, "rischio_trend": rt, "da": da, "capitale": cap, "seme": seme, **M.metriche_conto(eq, cap), **M.metriche_trade(T),
         "Saltati per lotto minimo": c.stat["saltati_minimo"], "Saltati per margine": c.stat["saltati_margine"], "Chiusure forzate ESMA": c.stat["chiusure_forzate"],
         "Data chiusura forzata": ", ".join(sorted({f"{t:%d/%m/%Y}" for t in T[T.motivo.str.contains("forzata")].uscita}))}
    assert abs(T.pnl.sum() - m["Guadagno netto (€)"]) < 1e-6 * cap
    for s in ("RSI2", "TREND"):
        x = T[T.strat == s].pnl
        m.update({f"Trade {s}": len(x), f"Guadagno {s} (€)": x.sum(), f"Win rate {s}": (x > 0).mean() if len(x) else np.nan})
    return (m, T, eq) if prova == "base" else (m, None, None)


def ea(data, repo, lav, cap):
    """Compila l'EA e lo fa girare con 4 processi alla volta."""
    subprocess.run([sys.executable, f"{repo}/test_ea/prepara_trend.py", data, repo, lav], check=True)
    subprocess.run(["g++", "-std=c++20", "-O2", "-DEA_TREND", "-Wall", "-Wextra", "-Werror", "-Wno-unused-parameter", "-Wno-misleading-indentation", f"-I{lav}", f"{repo}/test_ea/emulatore.cpp", "-o", f"{lav}/emulatore"], check=True)
    x = dict(r.split("=") for r in open(f"{repo}/mql4/RSI2_TREND_prudente.set").read().split())
    pr = (float(x["RischioRSI2"]), float(x["RischioTrend"]))
    prove = [("normale", 2, 0, cap, []), ("normale", 2, 2, cap, []), ("normale", *pr, cap, []), ("riavvii", *pr, cap, []), ("occupato", *pr, cap, []), ("ritardo 60 minuti", *pr, cap, ["minuti=60"])]
    prove += [("broker normale", *r, c, ["lista=simboli_std.csv"]) for r in ((2, 2), pr) for c in ((50, 1000, 5000) if cap == 50 else (cap,))]
    prove += [("normale", 1, 1, cap, [])] if cap != 50 else []
    com = [[f"{lav}/emulatore", lav, str(c), "1", "1", n if n in ("riavvii", "occupato") else f"t{k}", f"rsi={a}", f"trend={b}", *e] for k, (n, a, b, c, e) in enumerate(prove)]
    from concurrent.futures import ThreadPoolExecutor
    with ThreadPoolExecutor(4) as ex:
        testi = list(ex.map(lambda q: subprocess.run(q, check=True, capture_output=True, text=True).stdout, com))
    out = []
    for (n, a, b, c, _), q, t in zip(prove, com, testi):
        T = pd.read_csv(f"{lav}/trade_{q[5]}.csv")
        T["giorno"] = pd.to_datetime(T.apertura, unit="s").dt.normalize()
        e = pd.concat([pd.Series([float(c)]), pd.read_csv(f"{lav}/curva_{q[5]}.csv", header=None)[1]])
        out.append({"prova": n, "rsi": a / 100, "trend": b / 100, "capitale": c, "finale": float(t.split("finale=")[1].split()[0]), "forzate": int(t.split("forzate=")[1].split()[0]), "calo_max": float((e / e.cummax() - 1).min()), "trade": len(T),
                    "doppi": int(T.duplicated(["strat", "sym", "giorno"]).sum()), "log": t.strip().split("\n")[:-1], "strumenti": int(T.sym.nunique()), "T": T})
    return out


def main(data, repo, lav, cap=50):
    cap = int(cap)
    fuori = f"{repo}/risultati/rsi2_trend" + ("" if cap == 50 else f"_{cap}")
    G["D"] = {s: B.carica_daily(data, s)[:FINE] for s in STRUMENTI + R.CAMBI}
    G["pct"] = {s: K.COSTO_LATO[s] / G["D"][s].close[V.T_SCELTA:V.T1].mean() for s in STRUMENTI}
    dopo = FINE + pd.Timedelta(days=1)
    G["intenti"] = [i for s in STRUMENTI for i in O.intenti_periodo("RSI2", s, G["D"][s], B.sig_rsi2(G["D"][s]), 1.0, DA, dopo)]
    G["intenti"] += [i for s in TREND for i in O.intenti_periodo("TREND", s, G["D"][s], B.sig_donchian(G["D"][s], 55, 20, True), 1.0, DA, dopo)]
    lavori = [("base", *c, d, float(cap), None) for d in (DA, TRE, ANNO) for c in CONF] + [("base", *c, TRE, 10000.0, None) for c in CONF]
    lavori += [("ordine", *c, TRE, float(cap), s) for c in ((.02, 0), (.02, .02), (.01, .02)) for s in range(40)]
    with Pool(4) as p:
        ris = p.map(_gira, lavori, 1)
    W = pd.DataFrame([x[0] for x in ris])
    W.to_csv(f"{fuori}.csv", index=False)
    v = {(m["rischio_rsi"], m["rischio_trend"], m["da"], m["capitale"]): (T, e) for m, T, e in ris if T is not None}
    if cap == 50:
        # la configurazione senza trend deve ridare il numero di INDICI_METALLI.md
        X = pd.read_csv(f"{repo}/risultati/indici_metalli.csv")
        x = X[(X.prova == "gruppo") & (X.gruppo == "Profittevoli") & (X.rischio == .02) & (X.capitale == 50) & (X.da == "2023-12-11")]["Capitale finale (€)"].iloc[0]
        assert abs(v[(.02, 0, TRE, float(cap))][1].iloc[-1] - x) < 1e-6
    mesi = pd.DataFrame({f"{a}|{b}": v[(a, b, TRE, float(cap))][1].resample("ME").last() for a, b in ((.02, 0), (.02, .02), (.01, .02))})
    mesi.to_csv(f"{fuori}_mesi.csv", index_label="mese")
    pd.concat([v[(a, b, TRE, float(cap))][0].assign(rischio_rsi=a, rischio_trend=b) for a, b in ((.02, .02), (.01, .02))]).to_csv(f"{fuori}_trade.csv", index=False)

    E = ea(data, repo, lav, cap)
    for e in E:
        T = e.pop("T")
        if e["prova"] == "normale":
            P = v[(e["rsi"], e["trend"], TRE, float(cap))][0]
            m = P.merge(T, left_on=["strat", "sym", "entrata"], right_on=["strat", "sym", "giorno"], how="outer", indicator=True)
            e.update(python=len(P), comuni=int((m._merge == "both").sum()), finale_python=float(v[(e["rsi"], e["trend"], TRE, float(cap))][1].iloc[-1]))
    json.dump(E, open(f"{fuori}_ea.json", "w"), indent=1)
    pd.set_option("display.width", 250, "display.max_columns", 50, "display.max_rows", 200)
    c = ["rischio_rsi", "rischio_trend", "da", "capitale", "Capitale finale (€)", "Rendimento annuo composto (CAGR)", "Max drawdown", "Sharpe", "Trade", "Win rate", "Profit factor", "Saltati per lotto minimo", "Saltati per margine", "Chiusure forzate ESMA", "Data chiusura forzata", "Guadagno RSI2 (€)", "Guadagno TREND (€)"]
    print(W[W.prova == "base"][c].to_csv(index=False, float_format="%.3f"))
    print(W[W.prova == "ordine"].groupby(["rischio_rsi", "rischio_trend"]).agg(minimo=(c[4], "min"), mediana=(c[4], "median"), massimo=(c[4], "max"), forzate=(c[13], lambda z: (z > 0).mean())))
    for e in E:
        print(e)


if __name__ == "__main__":
    main(*sys.argv[1:5])
