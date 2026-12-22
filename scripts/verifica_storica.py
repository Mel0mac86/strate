"""Verifica fuori campione della configurazione consigliata (RSI(2) + ORB) su dati mai usati per sceglierla, e stress test.

Le strategie sono state scelte guardando dicembre 2023 - dicembre 2026. OANDA ha pero' le candele dal 2003, quindi le
stesse regole, con gli stessi parametri, si possono provare dal 2004 al 10/12/2023.

  1. motore percentuale: ogni strumento e il portafoglio, per periodo (gennaio 2004 - dicembre 2026)
  2. walk-forward come in ottimizza.py (parametri fissi, revisione ogni 6 mesi), ma con gli ultimi 3 anni di dati come
     passato, dal giugno 2006
  3. conto da 50 EUR: tutte le finestre di 3 anni che partono ogni 3 mesi e finiscono prima dell'11/12/2023
  4. le 4 strategie di partenza (STRATEGIE.md), anche a costi zero, e l'S&P 500 comprato e tenuto come paragone
  5. stress test sul periodo 2023-2026: costi piu' alti e ingresso/uscita di RSI(2) in ritardo rispetto all'apertura

Costi: gli indici nel 2004 valevano molto meno di oggi. Un costo fisso in punti sarebbe irrealistico, quindi spread e
slippage sono in % del prezzo (uguale a quella media del 2023-2026). Il costo fisso in punti e' riportato come caso peggiore.

Uso: python scripts/verifica_storica.py <cartella_dati> <cartella_repo>      (circa 2 minuti con 4 processi)
"""
import json, os, sys
from multiprocessing import Pool
import numpy as np
import pandas as pd

sys.path.insert(0, os.path.dirname(__file__))
import backtest as B  # noqa: E402
import conto_50euro as C  # noqa: E402
import costs as K  # noqa: E402
import ottimizza as O  # noqa: E402

T0, T_SCELTA, T1 = pd.Timestamp("2004-01-02"), pd.Timestamp("2023-12-11"), O.FINE
PERIODI = [("2004-2007", "2004-01-02", "2007-12-31"), ("2008-2009", "2008-01-01", "2009-12-31"),
           ("2010-2014", "2010-01-01", "2014-12-31"), ("2015-2019", "2015-01-01", "2019-12-31"),
           ("2020-2023", "2020-01-01", "2023-12-10"), ("tutto fuori campione (2004-2023)", "2004-01-02", "2023-12-10"),
           ("periodo di scelta (2023-2026)", "2023-12-11", "2026-12-10")]
RSI_SYM, ORB_SYM = ["DE30", "JP225", "NAS100", "SPX500", "US30"], ["NAS100", "SPX500"]
LIVELLI = (1, 2, 4)
G = {}  # dati condivisi con i processi figli (fork)
COSTO_ORIG = K.costo_lato


def costi(modo, fattore=1.0):
    """Imposta il modello di costo: 'pct' = % del prezzo media 2023-2026, 'punti' = punti fissi (originale), 'zero'."""
    f = {"pct": lambda s, p: fattore * G["pct"][s] * p, "punti": lambda s, p: fattore * COSTO_ORIG(s, p),
         "zero": lambda s, p: 0.0}[modo]
    B.costo_lato = C.costo_lato = f


def _trades(sym):
    m5 = B.carica_5m(G["data"], sym, "America/New_York", dal="2003")
    return sym, B.trades_orb(m5[m5.index >= "2004-01-01"], G["D"][sym], "09:30", 30, "16:00")


def _ritardi(sym):
    """Prezzo di ogni giorno di trading a N minuti dall'apertura della candela giornaliera (dalle candele M5)."""
    m5 = B.carica_5m(G["data"], sym, "America/New_York")
    loc = m5.index.tz_localize(None)
    giorno = (loc + pd.Timedelta(hours=7)).normalize()   # la giornata inizia alle 17:00 di New York
    df = pd.DataFrame({"g": giorno, "t": loc, "o": m5.open.values}).sort_values("t")
    df["min"] = (df.t - df.groupby("g").t.transform("first")).dt.total_seconds() / 60
    out = {}
    for r in (0, 30, 60, 180):
        out[r] = df[df["min"] >= r].groupby("g").o.first()
    ny = df[df.t.dt.time >= pd.Timestamp("09:30").time()]
    ny = ny[ny.t.dt.time < pd.Timestamp("16:00").time()]
    out["apertura USA 9:30"] = ny.groupby("g").o.first()
    return sym, out


def libreria_fissa():
    """Rendimenti a RISK per trade con i costi impostati in quel momento."""
    L = []
    for s in B.INDICI:
        d = G["D"][s]
        sig = B.sig_rsi2(d)
        r, tr, _, _ = B.simula_daily(d, s, sig)
        L.append(dict(fam="RSI2", sym=s, param=O.FISSI["RSI2"], tipo="daily", ret=r, sig=sig, tr=tr))
    for s in ORB_SYM:
        r, tr, _, _ = B.simula_intraday(G["orb"][s], G["D"][s], s)
        r = r.reindex(G["D"][s].index).fillna(0)
        L.append(dict(fam="ORB", sym=s, param=O.FISSI["ORB"], tipo="orb", ret=r, trades=G["orb"][s], tr=tr))
    return L


def _daily_s34(sym):
    d = B.carica_daily(G["data"], sym)
    out = {}
    for nome, sy, fn in (("Trend oro/argento", ["XAUUSD", "XAGUSD"], lambda x: B.sig_donchian(x, 55, 20, True)),
                         ("Momentum 12 mesi, 14 CFD", B.TUTTI, lambda x: B.sig_tsmom(x, 252, True)),
                         ("RSI(2), 6 indici", B.INDICI, B.sig_rsi2)):
        if sym in sy:
            for modo in ("pct", "zero"):
                costi(modo)
                out[(nome, modo)] = _simula(d, sym, fn(d), modo)
    return sym, out


def _simula(d, sym, sig, modo):
    vecchio = B.finanziamento_annuo
    if modo == "zero":
        B.finanziamento_annuo = lambda s, i: (pd.Series(0.0, i), pd.Series(0.0, i))
    r = B.simula_daily(d, sym, sig)[0]
    B.finanziamento_annuo = vecchio
    return r


def stat(r):
    eq = (1 + r).cumprod()
    anni = (r.index[-1] - r.index[0]).days / 365.25
    return {"sharpe": round(O.sharpe(r), 2), "cagr_pct": round(float((max(eq.iloc[-1], 0) ** (1 / anni) - 1) * 100), 1),
            "max_dd_pct": round(float((eq / eq.cummax() - 1).min() * 100), 1)}


def _finestra(a):
    partenza, livello, chiave = a
    C.INIZIO, C.FINE = partenza, partenza + pd.DateOffset(years=3) - pd.Timedelta(days=1)
    costi("pct")
    conto = C.Conto(G["Dconto"], "micro", livello)
    eq = conto.esegui([dict(x) for x in G["intenti"][chiave] if C.INIZIO <= x["d_in"] <= C.FINE])
    return {"partenza": str(partenza.date()), "livello": livello, "selezione": chiave, **O.misura(eq),
            "trade": conto.stat["eseguiti"], "saltati_minimo": conto.stat["saltati_minimo"],
            "chiusure_forzate": conto.stat["chiusure_forzate"]}


def _stress(a):
    nome, partenza, fattore, ritardo = a
    costi("punti", fattore)
    C.INIZIO, C.FINE = partenza, O.FINE
    it = []
    for x in G["intenti"]["test"]:
        x = dict(x)
        if ritardo and x["strat"] == "RSI2":
            px = G["rit"][x["sym"]][ritardo]
            x["px_in"] = float(px.get(x["d_in"], x["px_in"]))
            if x["d_out"].hour == 0:
                x["px_out"] = float(px.get(x["d_out"], x["px_out"]))
        it.append(x)
    conto = C.Conto(G["Dconto"], "micro", 4)
    m = O.misura(conto.esegui(it))
    return {"test": nome, "partenza": partenza, **m, "forzate": conto.stat["chiusure_forzate"]}


def main(data, repo):
    G["data"] = data
    G["D"] = {s: B.carica_daily(data, s) for s in B.INDICI}
    fx = {s: B.carica_daily(data, s) for s in ("EURUSD", "GBPUSD", "USDJPY")}
    G["Dconto"] = {**G["D"], **fx}
    tutti = {**G["D"], **{s: B.carica_daily(data, s) for s in B.TUTTI if s not in B.INDICI}}
    G["pct"] = {s: K.COSTO_LATO[s] / tutti[s].close[T_SCELTA:T1].mean() if s in K.COSTO_LATO else K.COSTO_LATO_PCT[s] for s in tutti}
    with Pool(4) as p:
        r3 = p.map_async(_daily_s34, B.TUTTI, 1)
        r1, r2 = p.map_async(_trades, ORB_SYM, 1), p.map_async(_ritardi, RSI_SYM, 1)
        G["orb"], G["rit"], s34 = dict(r1.get()), dict(r2.get()), dict(r3.get())
    print("trade ORB:", {s: len(t) for s, t in G["orb"].items()}, flush=True)

    # 1) motore percentuale per periodo
    righe, port = [], {}
    for modo in ("pct", "punti"):
        costi(modo)
        L = libreria_fissa()
        if modo == "pct":
            Lp = L
        serie = {}
        for x in L:
            serie[(x["fam"], x["sym"])] = x["ret"]
        rsi = pd.concat([serie[("RSI2", s)] for s in RSI_SYM], axis=1, sort=True).fillna(0).mean(axis=1)
        orb = pd.concat([serie[("ORB", s)] for s in ORB_SYM], axis=1, sort=True).fillna(0).mean(axis=1)
        # ogni famiglia al 15% di volatilita' nel periodo di scelta, cioe' il livello 1x
        k = {n: 0.15 / (r[T_SCELTA:T1].std() * np.sqrt(252)) for n, r in (("rsi", rsi), ("orb", orb))}
        P = {"RSI(2), 5 indici": rsi * k["rsi"], "ORB, Nasdaq + S&P": orb * k["orb"]}
        P["RSI(2) + ORB"] = P["RSI(2), 5 indici"].add(P["ORB, Nasdaq + S&P"], fill_value=0)
        if modo == "pct":
            port = P
            for (f, s), r in serie.items():
                P[f"{'RSI(2)' if f == 'RSI2' else 'ORB'} {s}"] = r * (k["rsi"] if f == "RSI2" else k["orb"])
        for nome, r in P.items():
            for et, a, b in PERIODI:
                q = r[a:b]
                righe.append({"costi": modo, "serie": nome, "periodo": et, **stat(q),
                              "sharpe_4x_cagr_pct": stat(4 * q)["cagr_pct"], "dd_4x_pct": stat(4 * q)["max_dd_pct"]})
    pd.DataFrame(righe).to_csv(f"{repo}/risultati/verifica_storica_periodi.csv", index=False)

    # 4) le 4 strategie di partenza, con e senza costi, tutte portate al 15% di volatilita' nel periodo di scelta
    quattro = []
    curve4 = {}
    for nome in ("RSI(2), 6 indici", "ORB Nasdaq 30 minuti", "Trend oro/argento", "Momentum 12 mesi, 14 CFD"):
        for modo in ("pct", "zero"):
            if nome.startswith("ORB"):
                costi(modo)
                r = B.simula_intraday(G["orb"]["NAS100"], G["D"]["NAS100"], "NAS100")[0].reindex(G["D"]["NAS100"].index).fillna(0)
            else:
                r = pd.concat([v[(nome, modo)] for v in s34.values() if (nome, modo) in v], axis=1, sort=True).mean(axis=1)
            if modo == "pct":
                kk = 0.15 / (r[T_SCELTA:T1].std() * np.sqrt(252))
                curve4[nome] = r * kk
            for et, a, b in PERIODI:
                if nome.startswith("Trend") and a < "2007":
                    a = "2007-01-01"   # oro e argento: dati dal marzo 2006, il canale a 55 giorni parte dopo
                quattro.append({"strategia": nome, "costi": modo, "periodo": et, **stat((r * kk)[a:b])})
    spx = G["D"]["SPX500"].close.pct_change().fillna(0)
    for et, a, b in PERIODI:
        quattro.append({"strategia": "S&P 500 comprato e tenuto (senza leva, senza dividendi)", "costi": "zero", "periodo": et, **stat(spx[a:b])})
    pd.DataFrame(quattro).to_csv(f"{repo}/risultati/verifica_storica_4_strategie.csv", index=False)

    # 2) walk-forward storico: ultimi 3 anni come passato, revisione ogni 6 mesi
    costi("pct")
    conf = [x for y in range(2006, 2024) for x in (pd.Timestamp(y, 6, 11), pd.Timestamp(y, 12, 11))]
    sel = []
    for a, b in zip(conf[:-1], conf[1:]):
        s = O.seleziona(Lp, a, da=max(a - pd.DateOffset(years=3), T0), fissi=True)
        sel.append((a, b, s))
    pd.DataFrame([{"dal": a.date(), **{f: "+".join(x["sym"] for x, _ in s[f]["scelte"]) if f in s else "" for f in ("RSI2", "ORB")}}
                  for a, _, s in sel]).to_csv(f"{repo}/risultati/verifica_storica_selezioni.csv", index=False)
    wf_parti = [O.curva_percentuale([x]) if x[2] else pd.Series(0.0, port["RSI(2) + ORB"][x[0]:x[1] - pd.Timedelta(days=1)].index)
                for x in sel]
    wf = pd.concat(wf_parti).sort_index()
    wfs = {f"{m}x": stat(m * wf) for m in LIVELLI}

    # 3) finestre di 3 anni sul conto da 50 EUR
    def intenti(selezioni):
        return O.intenti_da_selezioni(G["D"], selezioni, ["RSI2", "ORB"])
    solo = lambda fam, ss: [(x, 1.0) for x in Lp if x["fam"] == fam and x["sym"] in ss]
    dist = pd.read_csv(f"{repo}/risultati/ottimizzazione_scelte_dal_2026-12-11.csv")
    rk = {f: float(dist[dist.famiglia == O.FAM[f]].rischio_prudente.iloc[0]) for f in ("RSI2", "ORB")}
    orb_oggi = list(dist[dist.famiglia == O.FAM["ORB"]].strumento)
    fissa = {"RSI2": {"k": rk["RSI2"] * len(RSI_SYM) / B.RISK, "scelte": solo("RSI2", RSI_SYM)},
             "ORB": {"k": rk["ORB"] * len(orb_oggi) / B.RISK, "scelte": solo("ORB", orb_oggi)}}
    G["intenti"] = {"EA (scelte di oggi)": intenti([(T0, T_SCELTA, fissa)]), "walk-forward 3 anni": intenti(sel)}
    lavori = []
    for ch, primo in (("EA (scelte di oggi)", "2004-03-01"), ("walk-forward 3 anni", "2006-09-01")):
        for p_ in pd.date_range(primo, "2020-12-01", freq="3MS"):
            lavori += [(p_, lv, ch) for lv in LIVELLI]
    # 5) stress test: scelte walk-forward di ottimizza.py sul periodo di scelta
    costi("punti")
    confini = O.PERIODI + [O.FINE + pd.Timedelta(days=1)]
    Ltest = [{**x, "ret": x["ret"][x["ret"].index >= ("2020-01-01" if x["tipo"] == "daily" else "2023-01-03")]} for x in libreria_fissa()]
    seltest = [(confini[i], confini[i + 1], O.seleziona(Ltest, confini[i], fissi=True)) for i in range(len(O.PERIODI))]
    G["intenti"]["test"] = intenti(seltest)
    prove = [("base", 1.0, None), ("costi x1,5", 1.5, None), ("costi x2", 2.0, None), ("costi x3", 3.0, None)] + \
            [(f"RSI(2) {r} minuti dopo l'apertura" if isinstance(r, int) else "RSI(2) all'apertura USA (9:30 NY)", 1.0, r)
             for r in (30, 60, 180, "apertura USA 9:30")]
    js = [(n, p_, f, r) for n, f, r in prove for p_ in O.PARTENZE]
    with Pool(4) as p:
        F = p.map_async(_finestra, lavori, 4)
        S = p.map_async(_stress, js, 2)
        F, S = pd.DataFrame(F.get()), pd.DataFrame(S.get())
    F.to_csv(f"{repo}/risultati/verifica_storica_finestre.csv", index=False)
    rias = []
    for (ch, lv), g in F.groupby(["selezione", "livello"]):
        c = g.rend_annuo_pct
        rias.append({"selezione": ch, "livello": int(lv), "finestre": len(g), "cagr_mediano_pct": round(float(c.median()), 1),
                     "cagr_25pct": round(float(c.quantile(.25)), 1), "cagr_75pct": round(float(c.quantile(.75)), 1),
                     "cagr_min_pct": float(c.min()), "cagr_max_pct": float(c.max()),
                     "in_perdita_pct": round(float((c < 0).mean() * 100)), "sotto_25_euro_pct": round(float((g.capitale_finale < 25).mean() * 100)),
                     "forzate_pct": round(float((g.chiusure_forzate > 0).mean() * 100)), "dd_mediano_pct": round(float(g.max_dd_pct.median()), 1),
                     "dd_peggiore_pct": float(g.max_dd_pct.min()), "finale_mediano": round(float(g.capitale_finale.median()), 2)})
    st = []
    for n, g in S.groupby("test", sort=False):
        b = g[g.partenza == O.INIZIO].iloc[0]
        st.append({"test": n, "capitale_finale": float(b.capitale_finale), "cagr_pct": float(b.rend_annuo_pct),
                   "cagr_mediano_pct": round(float(g.rend_annuo_pct.median()), 1), "cagr_peggiore_pct": float(g.rend_annuo_pct.min()),
                   "in_perdita": int((g.rend_annuo_pct < 0).sum()), "dd_peggiore_pct": float(g.max_dd_pct.min()),
                   "partenze_con_forzata": int((g.forzate > 0).sum())})
    out = {"walk_forward_percentuale": wfs, "finestre_3_anni": rias, "stress": st,
           "costo_pct_per_lato": {s: round(v * 100, 4) for s, v in G["pct"].items()},
           "configurazione_fissa": {"rsi2": RSI_SYM, "orb": orb_oggi, **{f"rischio_{k_}": v for k_, v in rk.items()}}}
    json.dump(out, open(f"{repo}/risultati/verifica_storica.json", "w"), indent=1, ensure_ascii=False)
    pd.set_option("display.width", 250, "display.max_rows", 300, "display.max_colwidth", 45)
    q4 = pd.DataFrame(quattro)
    print(q4.pivot_table(index=["strategia", "costi"], columns="periodo", values="sharpe", sort=False).to_string())
    print(q4[q4.periodo.str.contains("20.*-2023\\)|2026")].to_string(index=False))
    print(json.dumps(wfs)); print(pd.DataFrame(rias).to_string(index=False)); print(pd.DataFrame(st).to_string(index=False))


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2])
