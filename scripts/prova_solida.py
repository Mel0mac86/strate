"""Prove di resistenza della strategia piu' solida: RSI(2) su S&P 500, Nasdaq 100 e Dow Jones, 2% del conto a trade su 1 ATR.

  1. partenze: un conto da 50 EUR ogni 3 mesi dal dicembre 2003, tenuto 1, 3, 5 e 10 anni
  2. varianti su 23 anni di fila: costi, rischio, stop di emergenza, un indice in meno, 48 combinazioni di parametri
  3. ingressi a caso: gli stessi trade spostati tutti insieme in un altro periodo, con il prezzo sopra la media a 200 giorni
  4. scenari: 10.000 anni e quinquenni ricomposti a blocchi di 3 mesi
  5. quanto capitale serve oggi, con il lotto minimo del broker
  6. l'Expert Advisor vero nell'emulatore di MT4 (test_ea/), confrontato con il backtest sugli ultimi 3 anni

Uso: python scripts/prova_solida.py <cartella_dati> <cartella_repo> <cartella_lavoro>   (circa 1 minuto)"""
import json, os, subprocess, sys
from multiprocessing import Pool
import numpy as np
import pandas as pd

sys.path.insert(0, os.path.dirname(__file__))
import backtest as B  # noqa: E402
import conto_50euro as C  # noqa: E402
import conto_unico as Q  # noqa: E402
import costs as K  # noqa: E402
import ottimizza as O  # noqa: E402
import rsi2_tutti as R  # noqa: E402
import verifica_storica as V  # noqa: E402

G, FINE, DA, TRE = V.G, O.FINE, pd.Timestamp("2003-12-11"), pd.Timestamp("2023-12-11")
USA, CF, DD, FZ = ["SPX500", "NAS100", "US30"], "Capitale finale (€)", "Max drawdown", "Chiusure forzate ESMA"
PARAM = [(a, b, c) for a in (5, 10, 15, 20) for b in (100, 150, 200, 250) for c in (3, 5, 10)]


def intenti(simboli=USA, par=(10, 200, 5), stop=0.0):
    out = []
    for s in simboli:
        d = G["D"][s]
        for i in O.intenti_periodo("RSI2", s, d, B.sig_rsi2(d, *par), 1.0, DA, FINE + pd.Timedelta(days=1)):
            if stop:
                # stop di emergenza: chiuso al livello, o all'apertura se il mercato apre gia' sotto
                liv = i["px_in"] - stop * i["base"]
                g = d[(d.index >= i["d_in"]) & (d.index < i["d_out"].normalize())]
                tocco = g.index[g.low <= liv]
                if len(tocco):
                    t = tocco[0]
                    px = min(liv, d.open[t]) if t > i["d_in"] else liv
                    # il simulatore chiude all'inizio del giorno: se lo stop scatta il giorno dell'ingresso si registra il giorno dopo
                    i.update(d_out=t if t > i["d_in"] else d.index[d.index.get_loc(t) + 1], px_out=px, k_out=1.5)
            out.append(i)
    return sorted(out, key=lambda i: i["d_in"])


def _gira(a):
    """(prova, variante di intenti, rischio, da, al, capitale, lotto minimo, costi: modo e fattore)"""
    prova, var, rischio, da, al, cap, lotto, modo, fattore = a
    V.costi(modo, fattore)
    C.INIZIO, C.FINE, Q.CAP = da, al, cap
    G["intenti"], G["gruppi"] = G["varianti"][var], {"x": USA}
    minimo = dict(C.BROKER["micro"]["min"])
    C.BROKER["micro"]["min"].update({s: lotto for s in USA})
    costi = V.costi
    V.costi = lambda *_: None   # Q.conto rimetterebbe i costi normali
    try:
        m, T, eq = Q.conto(("x", rischio, da, al, True))
    finally:
        V.costi = costi
        C.BROKER["micro"]["min"].update(minimo)
    m.update(prova=prova, variante=var, capitale=cap, lotto=lotto, al=al)
    return (m, T, eq) if prova in ("base", "ea") else (m, None, None)


def ea(repo, lavoro, data):
    """Compila l'EA nell'emulatore e lo fa girare con le impostazioni della strategia; poi con attesa e stop."""
    subprocess.run([sys.executable, f"{repo}/test_ea/prepara.py", data, repo, lavoro], check=True)
    subprocess.run(["g++", "-std=c++20", "-O2", "-Wall", "-Wextra", "-Wno-unused-parameter", "-Wno-misleading-indentation", f"-I{lavoro}", f"{repo}/test_ea/emulatore.cpp", "-o", f"{lavoro}/emulatore"], check=True)
    out, base = [], ["simboli=SPX500+NAS100+US30", "rsi=2", "orb=0"]
    prove = [("Standard", 50, []), ("Standard", 1000, []), ("Attesa di 15 minuti", 1000, ["minuti=15"]), ("Attesa di 60 minuti", 1000, ["minuti=60"]), ("Attesa di 150 minuti", 1000, ["minuti=150"]),
             ("riavvii", 1000, []), ("occupato", 1000, []), ("File .set", 1000, None), ("File .set", 10000, None)]
    pp = []
    for i, (n, cap, extra) in enumerate(prove):
        # il nome dello scenario comincia per "riavvii"/"occupato" solo quando serve quel comportamento
        sc = n if n in ("riavvii", "occupato") else f"solida{i}"
        if extra is None:   # le impostazioni si leggono dal file consegnato
            x = dict(r.split("=") for r in open(f"{repo}/mql4/RSI2_3_indici_USA.set").read().split())
            assert x["Livello"] == "1.0"
            arg = [base[0], f"rsi={x['RischioRSI2Base']}", f"orb={x['AttivaORB']}", f"minuti={x['MinutiDopoApertura']}", f"stop={x['StopEmergenzaATR']}"]
        else:
            arg = base + extra
        pp.append((n, cap, sc, subprocess.Popen([f"{lavoro}/emulatore", lavoro, str(cap), "1", "1", sc, *arg], stdout=subprocess.PIPE, text=True)))
    for n, cap, sc, p in pp:
        testo = p.communicate()[0]
        assert p.returncode == 0, testo
        T = pd.read_csv(f"{lavoro}/trade_{sc}.csv")
        c = pd.read_csv(f"{lavoro}/curva_{sc}.csv", header=None)[1]
        c = pd.concat([pd.Series([cap]), c])
        T["giorno"] = pd.to_datetime(T.apertura, unit="s").dt.normalize()
        out.append({"prova": n, "capitale": cap, "finale": float(testo.split("finale=")[1].split()[0]), "forzate": int(testo.split("forzate=")[1].split()[0]), "trade": len(T), "vincenti": float((T.pnl > 0).mean()),
                    "calo_max": float((c / c.cummax() - 1).min()), "doppi": int(T.duplicated(["sym", "giorno"]).sum()), "T": T})
    return out


def main(data, repo, lavoro):
    G["D"] = {s: B.carica_daily(data, s)[:FINE] for s in USA + R.CAMBI}
    G["pct"] = {s: K.COSTO_LATO[s] / G["D"][s].close[TRE:FINE].mean() for s in USA}
    G["varianti"] = {"base": intenti(), **{f"stop {k} ATR": intenti(stop=k) for k in (2, 3, 5)}, **{f"senza {R.NOMI[s]}": intenti([z for z in USA if z != s]) for s in USA},
                     **{f"RSI<{a} SMA{b} uscita{c}": intenti(par=(a, b, c)) for a, b, c in PARAM}}
    st = lambda prova, var="base", rischio=.02, da=DA, al=FINE, cap=50.0, lotto=.01, modo="pct", f=1.0: (prova, var, rischio, da, al, cap, lotto, modo, f)
    # con 50 EUR il lotto minimo oggi cambia molto i risultati: le varianti si confrontano con 10.000 EUR, dove conta solo la strategia
    lav = [st("base"), st("base", cap=10000.0)]
    lav += [st(f"costi x{x}", cap=10000.0, f=x) for x in (1.5, 2.0, 3.0)] + [st("costi fissi in punti come oggi", cap=10000.0, modo="punti")]
    lav += [st(f"rischio {100 * x:g}%", rischio=x, cap=10000.0) for x in (.005, .01, .015, .025, .03, .04)]
    lav += [st("parametri" if v.startswith("RSI<") else "variante", var=v, cap=10000.0) for v in G["varianti"] if v != "base"]
    for anni in (1, 3, 5, 10):
        lav += [st(f"partenze {anni} anni", da=a, al=a + pd.DateOffset(years=anni) - pd.Timedelta(days=1), cap=10000.0) for a in pd.date_range(DA, FINE, freq=pd.DateOffset(months=3)) if a + pd.DateOffset(years=anni) - pd.Timedelta(days=1) <= FINE]
    lav += [st("capitale", da=TRE, cap=float(c), lotto=l) for l in (.01, .1, 1.0) for c in (50, 100, 200, 500, 1000, 2000, 5000, 10000, 50000)]
    lav += [st("ea", da=TRE, cap=c, modo="punti") for c in (50.0, 1000.0)]
    lav.sort(key=lambda x: -(x[4] - x[3]).days)
    with Pool(4) as p:
        U = p.map(_gira, lav, 1)
    W = pd.DataFrame([u[0] for u in U])
    W.to_csv(f"{repo}/risultati/prova_solida.csv", index=False)

    # ingressi a caso: tutti i trade dei 3 indici spostati insieme di K giorni di borsa, per ogni K possibile. Restano uguali durate,
    # raggruppamenti e legame fra gli indici; si tengono solo gli ingressi con il prezzo sopra la SMA200, come nella strategia
    V.costi("pct")
    somma = quanti = 0
    for s in USA:
        d = G["D"][s]
        d, sopra, atr = (z[d.index >= DA] for z in (d, (d.close > d.close.rolling(200).mean()).shift(1, fill_value=False), d.atr.shift(1)))
        fin, o, t = K.finanziamento_annuo(s, d.index)[0].values / 36500, d.open.values, np.array((d.index - d.index[0]).days)
        it = [i for i in G["varianti"]["base"] if i["sym"] == s]
        k = d.index.searchsorted([i["d_in"] for i in it])
        dur = np.minimum(d.index.searchsorted([i["d_out"].normalize() for i in it]), len(d) - 1) - k
        M = len(d) - 60
        kk = (k[None, :] + np.arange(M)[:, None]) % M          # riga 0 = trade veri
        kk[0] = k
        ff = np.minimum(kk + dur, len(d) - 1)
        g = (o[ff] - o[kk] - G["pct"][s] * (o[kk] + o[ff]) - o[kk] * fin[kk] * (t[ff] - t[kk])) / atr.values[kk]
        ok = sopra.values[kk]
        assert ok[0].all()
        n = 5600   # i calendari dei 3 indici differiscono di pochi giorni: si usano gli stessi spostamenti
        somma, quanti = somma + (g * ok)[:n].sum(axis=1), quanti + ok[:n].sum(axis=1)
    media = somma / quanti
    vero, caso = float(media[0]), media[21:-20]                # esclusi gli spostamenti di meno di un mese

    # leva: valore delle posizioni aperte insieme / conto, al rischio del 2%
    leva = pd.Series(0.0, index=G["D"]["SPX500"][DA:].index)
    for i in G["varianti"]["base"]:
        leva[(leva.index >= i["d_in"]) & (leva.index < i["d_out"].normalize())] += .02 * i["px_in"] / i["base"]
    peggior = min(float((G["D"][s].low / G["D"][s].close.shift() - 1)[DA:].min()) for s in USA)

    # scenari a blocchi di 3 mesi dai rendimenti giornalieri del conto da 10.000 EUR
    eq = next(u[2] for u in U if u[0]["prova"] == "base" and u[0]["capitale"] == 10000)
    r, rng, L = eq.pct_change().dropna().values, np.random.default_rng(7), 63
    scen = {}
    for anni in (1, 5):
        n = 252 * anni
        i = rng.integers(0, len(r) - L, (10000, n // L))
        x = np.cumprod(1 + r[i[:, :, None] + np.arange(L)].reshape(10000, -1), axis=1)
        cum = np.concatenate([np.ones((10000, 1)), x], axis=1)
        dd = (cum / np.maximum.accumulate(cum, axis=1) - 1).min(axis=1)
        scen[anni] = {"mediano": np.median(x[:, -1]) - 1, "p5": np.quantile(x[:, -1], .05) - 1, "p95": np.quantile(x[:, -1], .95) - 1, "perdita": (x[:, -1] < 1).mean(), "meta": (x.min(axis=1) < .5).mean(), "dd_mediano": np.median(dd), "dd_p5": np.quantile(dd, .05)}

    E = ea(repo, lavoro, data)
    conf = []
    for cap in (50, 1000):
        P = next(u[1] for u in U if u[0]["prova"] == "ea" and u[0]["capitale"] == cap)
        e = next(x for x in E if x["prova"] == "Standard" and x["capitale"] == cap)
        m = P.merge(e["T"], left_on=["sym", "entrata"], right_on=["sym", "giorno"], how="outer", indicator=True)
        w = W[(W.prova == "ea") & (W.capitale == cap)].iloc[0]
        conf.append({"capitale": cap, "python": len(P), "ea": len(e["T"]), "comuni": int((m._merge == "both").sum()), "finale_python": w[CF], "finale_ea": e["finale"], "dd_python": w[DD], "dd_ea": e["calo_max"]})
        print(m[m._merge != "both"][["sym", "entrata", "giorno", "_merge"]].to_string())
    X = {"caso": {"vero": vero, "medio": float(caso.mean()), "p95": float(np.quantile(caso, .95)), "p99": float(np.quantile(caso, .99)), "quota_meglio": float((caso >= vero).mean()), "trade": int(quanti[0]), "prove": len(caso)}, "leva": {"media": float(leva[leva > 0].mean()), "massima": float(leva.max()), "giorno": str(leva.idxmax().date()), "quota_oltre_5": float((leva > 5).mean()), "giorno_peggiore_mercato": peggior},
         "oggi": {s: {"atr_eur": float(G["D"][s].atr.iloc[-1] / G["D"]["EURUSD"].close.iloc[-1]), "atr_2023_eur": float(G["D"][s].atr[:TRE].iloc[-2] / G["D"]["EURUSD"].close[:TRE].iloc[-2])} for s in USA},
         "scenari": scen, "ea": [{k: v for k, v in e.items() if k != "T"} for e in E], "confronto": conf}
    json.dump(X, open(f"{repo}/risultati/prova_solida.json", "w"), indent=1, default=float)
    pd.set_option("display.width", 250, "display.max_columns", 40, "display.max_rows", 300)
    c = ["prova", "variante", "rischio", "capitale", "lotto", CF, "Rendimento annuo composto (CAGR)", DD, "Sharpe", "Trade", "Win rate", "Profit factor", "Saltati per lotto minimo", FZ]
    print(W[~W.prova.str.startswith(("partenze", "parametri"))][c].round(3).to_string())
    w = W[W.prova == "parametri"]
    print(w.sort_values("Rendimento annuo composto (CAGR)")[c[1:2] + c[6:10]].round(3).to_string())
    h = W[W.prova.str.startswith("partenze")]
    print(h.groupby("prova")["Rendimento annuo composto (CAGR)"].agg(["size", "median", "min", "max", lambda z: (z < 0).mean()]).round(3)); print(h.groupby("prova")[DD].min())
    print(json.dumps(X, indent=1, default=float))


if __name__ == "__main__":
    main(*sys.argv[1:4])
