"""Trade in perdita di B 2% + zona di rumore 4%: cosa hanno in comune, e se si potevano evitare con quello che si sa all'ingresso.

Un filtro aumenta il guadagno solo se i trade che toglie, presi tutti insieme, perdono. Regola fissata prima di guardare i risultati:
  * filtro: il gruppo tolto deve perdere sia nel 2004-2012 sia nel 2013-2021 (almeno 20 trade di B o 100 della zona in ogni meta')
  * uscita diversa: la somma dei risultati deve migliorare in tutte e due le meta'
Gli ultimi 5 anni servono solo per la verifica. Soglie (terzili) calcolate sul 2004-2021. Risultati in R = ATR giornalieri, costi inclusi.
Uso: python scripts/perdite.py <cartella_dati> <cartella_repo>   (circa 1 minuto)"""
import os, sys
from multiprocessing import Pool
import numpy as np
import pandas as pd

sys.path.insert(0, os.path.dirname(__file__))
import orb_contro_b as X  # noqa: E402
import orb_migliorata as Z  # noqa: E402
from b_antimartingala import B, FINE, K, Q, R, SY, V  # noqa: E402

G, INIZIO, META, T5 = Z.G, Z.INIZIO, Z.META, Z.T5
pf = lambda r: r[r > 0].sum() / -r[r <= 0].sum() if (r <= 0).any() else np.nan


# ----------------------------------------------------------------------------- zona di rumore
def zona(s):
    S, d = G["S"][s], G["D"][s]
    T = Z.rumore(S, *X.RUM)
    T = T[T.g >= INIZIO].reset_index(drop=True)
    k = S["g"].get_indexer(T.g)
    M, atr = S["M"], S["e"]["atr"][k]
    ap, ieri = M["open"][k, 0], M["close"][k - 1, 77]
    p = d.index.searchsorted(T.g) - 1                                  # ultima giornata chiusa prima di oggi
    var, amp = (d.close / d.close.shift() - 1).values[p], ((d.high - d.low) / d.atr.shift()).values[p]
    T["sym"], T["strat"] = s, "RUM"
    T["Ora di ingresso"] = [f"{(570 + 5 * i) // 60}:{(570 + 5 * i) % 60:02d}" for i in T.i]
    T["Direzione"] = np.where(T.dir > 0, "acquisto", "vendita")
    T["Indice"] = s
    T["Indice e direzione"] = s + " " + T["Direzione"]
    T["Giorno"] = np.array(["lunedì", "martedì", "mercoledì", "giovedì", "venerdì"])[T.g.dt.dayofweek]
    T["Trade della giornata"] = np.minimum(T.groupby("g").cumcount() + 1, 3).map({1: "primo", 2: "secondo", 3: "terzo o oltre"})
    T["Media a 200 giorni"] = np.where((S["e"]["su"][k] == 1) == (T.dir > 0), "a favore", "contro")
    T["Volatilità"] = np.where(S["e"]["alta"][k] == 1, "alta", "bassa")
    T["Giornata di ieri"] = np.where(np.sign(var) == T.dir, "stessa direzione", "direzione opposta")
    T["Apertura rispetto a ieri"] = np.where(np.sign(ap - ieri) == T.dir, "gap a favore", "gap contro")
    pr = T.r.shift().where(T.g.shift() == T.g)
    T["Trade prima, stesso giorno"] = np.where(pr.isna(), "nessuno", np.where(pr > 0, "vinto", "perso"))
    T["Ultimo trade"] = np.where(T.r.shift() > 0, "vinto", "perso")
    fx = T.g + pd.offsets.MonthBegin(0)
    T["Periodo del mese"] = np.where(T.g.dt.day <= 3, "primi 3 giorni", np.where((T.g.dt.dayofweek == 4) & T.g.dt.day.between(15, 21), "terzo venerdì", np.where(fx - T.g <= pd.Timedelta(days=3), "ultimi 3 giorni", "altri giorni")))
    T["_Distanza dall'apertura"] = T.dir * (T.ent - ap) / atr
    T["_Gap di apertura"] = np.abs(ap - ieri) / atr
    T["_Ampiezza di ieri"] = amp
    T["_Volatilità giornaliera"] = atr / ap
    G["ZB"][s] = (M["open"][k], M["high"][k], M["low"][k], M["close"][k])
    return T


def uscita_zona(T, tipo, x):
    """Stesso ingresso, uscita modificata. Nella barra in cui si toccano stop e obiettivo conta lo stop."""
    out = []
    for s in SY:
        t = T[T.sym == s]
        O, H, L, C = G["ZB"][s]
        k_, r = G["S"][s]["k"], []
        for n, (d, e, i, j, a, u) in enumerate(zip(t.dir, t.ent, t.i, t.j, t.dist, t.usc)):
            lo, hi = (L[n], H[n]) if d > 0 else (-H[n], -L[n])        # prezzi visti dal lato della posizione
            op, en, us, stop, tg, cs = d * O[n], d * e, d * u, -np.inf, np.inf, 1.0
            fine = j - 1 if j < 77 else 77
            if tipo in ("stop", "pari"):
                stop = en - x * a if tipo == "stop" else -np.inf
            if tipo == "obiettivo":
                tg = en + x * a
            piu = en
            for b in range(i, fine + 1):
                if tipo == "trailing":
                    stop = max(stop, piu - x * a)
                if tipo == "pari" and piu >= en + x * a:
                    stop = en
                if lo[b] <= stop:
                    us, cs = (min(op[b], stop) if b > i else stop), 1.5; break
                if hi[b] >= tg:
                    us = max(op[b], tg) if b > i else tg; break
                if tipo == "minuti" and b - i + 1 >= x / 5 and d * C[n][b] < en:   # dopo x minuti chiude se e' in perdita
                    us = d * C[n][b]; break
                piu = max(piu, hi[b])
            r.append((us - en - k_ * (e + cs * abs(us))) / a)
        out.append(pd.Series(r, t.index))
    return pd.concat(out).reindex(T.index)


# ----------------------------------------------------------------------------- strategia B
def netto_b(s, d, a, b, px=None, extra=1.0):
    """Risultato in ATR: ingresso all'apertura del giorno a, uscita all'apertura del giorno b (o a px dentro il giorno b)."""
    e, u = d.open.values[a], d.open.values[b] if px is None else px
    fl = G["fl"][s]
    return (u - e - G["S"][s]["k"] * (e + extra * u) - (fl[b] - fl[a])) / d.atr.values[a - 1]


def b_trade(s):
    d = G["D"][s]
    notti = np.append(np.diff(d.index.values).astype("timedelta64[D]").astype(int), 0)
    G["fl"][s] = np.concatenate([[0], np.cumsum(K.finanziamento_annuo(s, d.index)[0].values / 36500 * d.close.values * notti)])
    it = [i for i in Q._intenti(("B", s))[1] if i["d_in"] >= INIZIO]
    T = pd.DataFrame(it)
    a = d.index.get_indexer(T.d_in)
    chiuso = (pd.to_datetime(T.d_out) == pd.to_datetime(T.d_out).dt.normalize()).values
    b = d.index.get_indexer(pd.to_datetime(T.d_out).dt.normalize())
    p, c, r2 = a - 1, d.close, B.rsi(d.close, 2)
    T["a"], T["b"], T["g"] = a, b, T.d_in
    T["r"] = [netto_b(s, d, x, y, None if q else d.close.values[y]) for x, y, q in zip(a, b, chiuso)]
    T["Indice"] = s
    T["Giorno"] = np.array(["lunedì", "martedì", "mercoledì", "giovedì", "venerdì"])[T.g.dt.dayofweek]
    T["Media a 200 giorni"] = np.where((c > c.rolling(200).mean()).values[p], "sopra", "sotto")
    T["Volatilità"] = np.where((d.atr / c > (d.atr / c).rolling(252).median()).values[p], "alta", "bassa")
    T["Trade prima"] = np.where(T.r.shift() > 0, "vinto", "perso")
    T["RSI all'ingresso"] = pd.cut(r2.values[p], [-1, 5, 10, 15], labels=["sotto 5", "5-10", "10-15"]).astype(str)
    T["Media a 100 giorni"] = np.where(c.rolling(100).mean().diff(10).values[p] > 0, "in salita", "in discesa")
    T["_Distanza dalla media a 100"] = ((c - c.rolling(100).mean()) / d.atr).values[p]
    T["_Calo del giorno prima"] = ((c.shift() - c) / d.atr).values[p]
    T["_Volatilità giornaliera"] = (d.atr / c).values[p]
    T["_Calo dal massimo di 20 giorni"] = ((d.high.rolling(20).max() - c) / d.atr).values[p]
    return T


def uscita_b(T, tipo, x, dove=False):
    r, w = [], []
    for t in T.itertuples():
        d = G["D"][t.sym]
        o, l, c, atr = d.open.values, d.low.values, d.close.values, d.atr.values
        ris = t.r
        st, fine = o[t.a] - x * atr[t.a - 1], None
        for g in range(t.a, t.b + 1):
            if tipo == "stop" and g < t.b and l[g] <= st:
                ris = netto_b(t.sym, d, t.a, g, min(o[g], st), 1.5); fine = (d.index[g], min(o[g], st)); break
            if g + 1 >= t.b:
                break
            if (tipo == "giorni" and g - t.a + 1 >= x) or (tipo == "utile" and c[g] > o[t.a]) or (tipo == "sma100" and c[g] < c[g - 99:g + 1].mean()):
                ris = netto_b(t.sym, d, t.a, g + 1); break
        r.append(ris); w.append(fine)
    return (pd.Series(r, T.index), w) if dove else pd.Series(r, T.index)


# ----------------------------------------------------------------------------- prove
def periodi(g):
    return {"p1": g < META, "p2": (g >= META) & (g < T5), "dopo": g >= T5}


def gruppi(T, strat):
    righe, prima = [], T.g < T5
    for c in [c for c in T.columns if c[0].isupper()] + [c for c in T.columns if c[0] == "_"]:
        v = T[c]
        if c[0] == "_":
            q = v[prima].quantile([1 / 3, 2 / 3]).values
            v = pd.Series(np.where(v <= q[0], "terzo più basso", np.where(v <= q[1], "terzo centrale", "terzo più alto")), T.index)
        for k in sorted(v.unique()):
            x = {"strategia": strat, "cosa": c.lstrip("_"), "gruppo": k}
            for n, m in periodi(T.g).items():
                r = T.r[m & (v == k)]
                x |= {f"n_{n}": len(r), f"media_{n}": r.mean(), f"pf_{n}": pf(r), f"vinti_{n}": (r > 0).mean(), f"somma_{n}": r.sum(), f"t_{n}": r.mean() / r.std() * len(r) ** .5 if len(r) > 2 else np.nan}
            righe.append(x)
    return righe


def modello(T, strat):
    """Regressione lineare su tutte le caratteristiche insieme, stimata sul 2004-2021: i trade che giudica peggiori vanno davvero male dopo?"""
    A = pd.get_dummies(T[[c for c in T.columns if c[0].isupper()]], drop_first=True).astype(float)
    for c in [c for c in T.columns if c[0] == "_"]:
        A[c] = T[c]
    p = (T.g < T5).values
    A = ((A - A[p].mean()) / A[p].std().replace(0, 1)).fillna(0).clip(-4, 4).values
    y = T.r.values
    w = np.linalg.solve(A[p].T @ A[p] + 50 * np.eye(A.shape[1]), A[p].T @ (y[p] - y[p].mean()))
    f = A @ w
    s = np.quantile(f[p], .2)
    au = lambda m: (lambda v, q: float((v[:, None] > q[None, :]).mean()))(f[m & (y > 0)], f[m & (y <= 0)])
    r = lambda m: (int(m.sum()), float(y[m].mean()), float((y[m] > 0).mean()))
    return {"strategia": strat, "auc_prima": au(p), "auc_dopo": au(~p), "peggiori_prima": r(p & (f <= s)), "altri_prima": r(p & (f > s)), "peggiori_dopo": r(~p & (f <= s)), "altri_dopo": r(~p & (f > s))}


US_Z = [("stop", x) for x in (.25, .5, .75, 1.0, 1.5, 2.0)] + [("obiettivo", x) for x in (.5, 1.0, 1.5, 2.0)] + [("trailing", x) for x in (.25, .5, .75, 1.0)] + [("pari", x) for x in (.25, .5)] + [("minuti", x) for x in (15, 30, 60)]
US_B = [("stop", x) for x in (1.0, 1.5, 2.0, 3.0, 4.0, 5.0, 6.0, 8.0, 10.0)] + [("giorni", x) for x in (3, 5, 7, 10, 15)] + [("utile", 0), ("sma100", 0)]


def _us(a):
    s, t, x = a
    T = G["T"][s]
    r = (uscita_zona if s == "RUM" else uscita_b)(T, t, x)
    o = {"strategia": s, "uscita": t, "x": x}
    for n, m in periodi(T.g).items():
        o |= {f"somma_{n}": r[m].sum(), f"base_{n}": T.r[m].sum(), f"pf_{n}": pf(r[m]), f"vinti_{n}": (r[m] > 0).mean(), f"peggiore_{n}": r[m].min(), f"base_peggiore_{n}": T.r[m].min()}
    return o


def carica(data):
    Z.carica(data)
    G["D"] = {s: B.carica_daily(data, s)["2003":FINE] for s in SY + R.CAMBI}
    V.costi("pct")
    G["ZB"], G["fl"] = {}, {}
    zt = pd.concat([zona(s) for s in SY], ignore_index=True)
    # l'altro indice ha gia' (o apre insieme) una posizione nella stessa direzione?
    alt = {(t.sym, t.g): [] for t in zt.itertuples()}
    for t in zt.itertuples():
        alt[(t.sym, t.g)].append((t.i, t.j, t.dir))
    zt["Altro indice"] = ["conferma" if any(i <= t.i <= j and q == t.dir for i, j, q in alt.get((SY[1 - SY.index(t.sym)], t.g), [])) else "non conferma" for t in zt.itertuples()]
    bt = pd.concat([b_trade(s) for s in SY], ignore_index=True)
    ins = bt.groupby("g").sym.transform("size")
    bt["Altro indice"] = np.where(ins > 1, "compra lo stesso giorno", "non compra")
    G["T"] = {"B": bt, "RUM": zt}


def main(data, repo):
    carica(data)
    for s, u in (("RUM", uscita_zona), ("B", uscita_b)):               # controllo: senza modifiche i risultati devono essere quelli di partenza
        assert np.allclose(u(G["T"][s], "stop", 1e6), G["T"][s].r), s
    with Pool(4) as p:
        U = pd.DataFrame(p.map(_us, [("RUM", *x) for x in US_Z] + [("B", *x) for x in US_B], 1))
    F = pd.DataFrame(gruppi(G["T"]["B"], "B") + gruppi(G["T"]["RUM"], "RUM"))
    mn = F.strategia.map({"B": 20, "RUM": 100})
    F["scelto"] = (F.n_p1 >= mn) & (F.n_p2 >= mn) & (F.somma_p1 < 0) & (F.somma_p2 < 0)
    U["scelto"] = (U.somma_p1 > U.base_p1) & (U.somma_p2 > U.base_p2)
    F.to_csv(f"{repo}/risultati/perdite_gruppi.csv", index=False); U.to_csv(f"{repo}/risultati/perdite_uscite.csv", index=False)
    MO = pd.DataFrame([modello(G["T"][s], s) for s in ("B", "RUM")])
    MO.to_json(f"{repo}/risultati/perdite_modello.json", orient="records", indent=1)
    pd.set_option("display.width", 230, "display.max_rows", 200, "display.max_columns", 40)
    for s, T in G["T"].items():
        y = T[T.g >= T5]
        print(s, "5 anni: trade", len(y), "persi", (y.r <= 0).sum(), "somma vinti", round(y.r[y.r > 0].sum(), 1), "somma persi", round(y.r[y.r <= 0].sum(), 1), "| 10 perdite peggiori", round(y.r.nsmallest(10).sum(), 1), "| 10% peggiori", round(y.r.nsmallest(len(y) // 10).sum(), 1))
    print(F[["strategia", "cosa", "gruppo", "n_p1", "media_p1", "n_p2", "media_p2", "n_dopo", "media_dopo", "pf_dopo", "vinti_dopo", "somma_dopo", "scelto"]].round(3).to_string(index=False))
    print(U[["strategia", "uscita", "x", "somma_p1", "base_p1", "somma_p2", "base_p2", "somma_dopo", "base_dopo", "pf_dopo", "vinti_dopo", "peggiore_dopo", "base_peggiore_dopo", "scelto"]].round(2).to_string(index=False))
    print(MO.T.to_string())


if __name__ == "__main__":
    main(*sys.argv[1:3])
