"""ORB su Nasdaq 100 e S&P 500: versione base, migliorie scelte SOLO sui dati fino al 10/12/2021 e verifica sugli ultimi 5 anni.

  * ORB: ordine stop sulla rottura del range dei primi minuti (9:30 New York), uscita alle 16:00, un trade al giorno
  * zona di rumore (Zarattini, Aziz e Barbon, 2024, senza VWAP): ogni 30 minuti compra se il prezzo e' salito dall'apertura piu' del movimento medio di quell'ora negli
    ultimi 14 giorni, vende se e' sceso di piu'; esce quando rientra nella zona o alle 16:00
Regola di scelta fissata prima: almeno 40 trade l'anno, media positiva sia nel 2004-2012 sia nel 2013-2021, poi il t piu' alto sul 2004-2021.
Risultati in R (perdita se scatta lo stop; per la zona di rumore 1 ATR giornaliero), costi inclusi.
Uso: python scripts/orb_migliorata.py <cartella_dati> <cartella_repo>   (circa 1 minuto)"""
import os, sys
from itertools import product
from multiprocessing import Pool
import numpy as np
import pandas as pd

sys.path.insert(0, os.path.dirname(__file__))
import backtest as B  # noqa: E402
import costs as K  # noqa: E402
import verifica_storica as V  # noqa: E402

G = V.G
SY = ["NAS100", "SPX500"]
INIZIO, META, T5, FINE = (pd.Timestamp(x) for x in ("2004-01-02", "2013-01-01", "2021-12-11", "2026-12-10"))
MERCATI = {"Nasdaq 100": ["NAS100"], "S&P 500": ["SPX500"], "Nasdaq + S&P 500": SY}
VERSI = ("lunghi e corti", "solo lunghi", "trend SMA200", "prima candela", "trend + prima candela", "gap")
RANGE, VOL = ("ogni range", "range stretto", "range largo"), ("sempre", "volatilità alta")


def matrici(m5):
    """Giorni x 78 barre da 5 minuti fra le 9:30 e le 16:00. Le barre mancanti (nessuno scambio) ripetono l'ultima chiusura."""
    n = (m5.index.hour * 60 + m5.index.minute - 570) // 5
    x = m5[(n >= 0) & (n < 78)].copy()
    x["g"], x["b"] = pd.DatetimeIndex(x.index.date), n[(n >= 0) & (n < 78)]
    P = {c: x.pivot(index="g", columns="b", values=c).reindex(columns=range(78)) for c in ("open", "high", "low", "close")}
    c = P["close"].ffill(axis=1).shift(axis=1)
    return {k: v.fillna(c).values if k != "close" else v.ffill(axis=1).values for k, v in P.items()}, P["close"].notna().values, P["close"].index


def prepara(sym):
    d = B.carica_daily(G["data"], sym)[:FINE]
    M, ok, g = matrici(B.carica_5m(G["data"], sym, "America/New_York", dal="2003")[:"2026-12-10"])
    # solo dati noti prima dell'apertura: ultima candela giornaliera chiusa prima di oggi
    e = pd.DataFrame({"su": (d.close > d.close.rolling(200).mean()).astype(float).where(d.close.rolling(200).mean().notna()), "atr": d.atr, "va": d.atr / d.close})
    e["alta"] = (e.va > e.va.rolling(252).median()).astype(float)
    i = d.index.searchsorted(g) - 1
    return sym, {"M": M, "ok": ok, "g": g, "e": {k: e[k].values[i] for k in e}, "k": G["pct"][sym]}


def orb(S, minuti, verso, rng, vol, obiettivo, stop):
    """Un trade al giorno. Se nella barra d'ingresso il prezzo tocca anche lo stop si conta la perdita (ipotesi prudente)."""
    O, H, L, Cl = (S["M"][k] for k in ("open", "high", "low", "close"))
    k, n = minuti // 5, len(O)
    hi, lo = H[:, :k].max(1), L[:, :k].min(1)
    amp = hi - lo
    valido = S["ok"][:, :k].all(1) & S["ok"][:, 77] & (S["ok"][:, k:].sum(1) >= 10) & (amp > 0)
    su, giu = S["e"]["su"] == 1, S["e"]["su"] == 0
    pc = Cl[:, k - 1] > O[:, 0]
    pg = Cl[:, k - 1] < O[:, 0]
    ieri = np.concatenate([[np.nan], Cl[:-1, 77]])
    a, b = {"lunghi e corti": (np.ones(n, bool),) * 2, "solo lunghi": (np.ones(n, bool), np.zeros(n, bool)), "trend SMA200": (su, giu), "prima candela": (pc, pg),
            "trend + prima candela": (su & pc, giu & pg), "gap": (O[:, 0] > ieri, O[:, 0] < ieri)}[verso]
    if rng != "ogni range":
        q = pd.Series(np.where(valido, amp / S["e"]["atr"], np.nan))
        med = q.shift().rolling(60, min_periods=30).median().values
        valido &= (q.values < med) if rng == "range stretto" else (q.values > med)
    if vol != "sempre":
        valido &= S["e"]["alta"] == 1
    col, idx = np.arange(78), np.arange(n)
    up, dn = (H >= hi[:, None]) & a[:, None], (L <= lo[:, None]) & b[:, None]
    tocco = (up | dn) & (col >= k) & valido[:, None]
    fatto, i = tocco.any(1), tocco.argmax(1)
    u, v, o = up[idx, i], dn[idx, i], O[idx, i]
    lungo = np.where(u & v, o > lo, u)
    s = np.where(lungo, 1, -1)
    ent = np.where(lungo, np.maximum(o, hi), np.minimum(o, lo))
    R = stop * amp
    st = np.where(lungo, hi - R, lo + R)
    colpo = np.where(lungo[:, None], L <= st[:, None], H >= st[:, None])
    subito = colpo[idx, i]
    dopo = col > i[:, None]
    c1 = colpo & dopo
    js = np.where(c1.any(1), c1.argmax(1), 99)
    jt, tg = np.full(n, 99), ent + s * (obiettivo or 0) * R
    if obiettivo:
        c2 = np.where(lungo[:, None], H >= tg[:, None], L <= tg[:, None]) & dopo
        jt = np.where(c2.any(1), c2.argmax(1), 99)
    ps, pt = O[idx, np.minimum(js, 77)], O[idx, np.minimum(jt, 77)]
    usc = np.where(subito, st, np.where((js <= jt) & (js < 99), np.where(lungo, np.minimum(ps, st), np.maximum(ps, st)), np.where(jt < 99, np.where(lungo, np.maximum(pt, tg), np.minimum(pt, tg)), Cl[:, 77])))
    fermato = subito | ((js <= jt) & (js < 99))
    r = (s * (usc - ent) - S["k"] * (ent * 1.5 + usc * np.where(fermato, 1.5, 1.0))) / np.where(R > 0, R, 1)
    D = pd.DataFrame({"g": S["g"], "dir": s, "ent": ent, "fermato": fermato, "usc": usc, "dist": R, "peggio": st, "r": r})
    return D[fatto]


def rumore(S, mult, verso, vol, ritardo=0, giorni=14, passo=6):
    O, H, L, Cl = (S["M"][k] for k in ("open", "high", "low", "close"))
    ap = O[:, :1]
    mov = pd.DataFrame(np.abs(Cl / ap - 1)).rolling(giorni).mean().shift().values * mult
    ieri = np.concatenate([[np.nan], Cl[:-1, 77]])[:, None]
    sopra, sotto = np.fmax(ap, ieri) * (1 + mov), np.fmin(ap, ieri) * (1 - mov)
    su, atr = S["e"]["su"], S["e"]["atr"]
    ok = S["ok"][:, 0] & S["ok"][:, 77] & (S["ok"].sum(1) >= 60) & np.isfinite(mov).all(1) & (atr > 0) & np.isfinite(su)
    if vol != "sempre":
        ok &= S["e"]["alta"] == 1
    out = []
    for d in np.flatnonzero(ok):
        lu, co = {"lunghi e corti": (1, 1), "solo lunghi": (1, 0), "trend SMA200": (su[d] == 1, su[d] == 0)}[verso]
        pos = 0
        for b in range(passo - 1, 77 - ritardo, passo):               # chiusure delle 10:00, 10:30, ... 15:30: si esegue all'apertura della barra dopo
            c = Cl[d, b]
            if (pos == 1 and c < sopra[d, b]) or (pos == -1 and c > sotto[d, b]):
                out.append((d, pos, ent, O[d, b + 1 + ritardo], i, b + ritardo)); pos = 0
            if pos == 0 and ((lu and c > sopra[d, b]) or (co and c < sotto[d, b])):
                pos, ent, i = (1 if c > sopra[d, b] else -1), O[d, b + 1 + ritardo], b + 1 + ritardo
        if pos:
            out.append((d, pos, ent, Cl[d, 77], i, 77))
    x = pd.DataFrame(out, columns=["d", "dir", "ent", "usc", "i", "j"])
    peggio = [L[t.d, t.i:t.j + 1].min() if t.dir > 0 else H[t.d, t.i:t.j + 1].max() for t in x.itertuples()]
    dist = atr[x.d.values]
    r = (x.dir * (x.usc - x.ent) - S["k"] * (x.ent + x.usc)) / dist
    return pd.DataFrame({"g": S["g"][x.d.values], "dir": x.dir, "ent": x.ent, "fermato": False, "usc": x.usc, "dist": dist, "peggio": peggio, "r": r, "i": x.i, "j": x.j})


ORB = list(product((5, 15, 30, 60), VERSI, RANGE, VOL, (None, 2.0), (1.0, .5)))
RUM = list(product((1.0, 1.5), ("lunghi e corti", "solo lunghi", "trend SMA200"), VOL))
BASE = (30, "lunghi e corti", "ogni range", "sempre", None, 1.0)


def nome(p):
    if len(p) == 3:
        return f"Zona di rumore ×{p[0]:g}, {p[1]}" + ("" if p[2] == "sempre" else f", {p[2]}")
    m, v, r, a, o, s = p
    return f"ORB {m} minuti, {v}" + "".join(f", {x}" for x in (r, a) if x not in ("ogni range", "sempre")) + (f", obiettivo {o:g}R" if o else "") + (", stop a metà range" if s < 1 else "")


def trade(sym, p):
    D = (rumore if len(p) == 3 else orb)(G["S"][sym], *p)
    return D[D.g >= INIZIO].assign(sym=sym)


def stat(r):
    q = -r[r <= 0].sum()
    return {"trade": len(r), "pf": r[r > 0].sum() / q if q > 0 else np.nan, "media": r.mean(), "vincenti": (r > 0).mean(), "t": r.mean() / r.std(ddof=1) * len(r) ** .5 if len(r) > 2 else np.nan}


def _uno(p):
    T = {s: trade(s, p) for s in SY}
    out = []
    for m, ss in MERCATI.items():
        x = pd.concat([T[s] for s in ss]).sort_values("g")
        a = x[x.g < T5]
        out.append({"nome": nome(p), "par": repr(p), "mercato": m, **{f"{k}_prima": v for k, v in stat(a.r.values).items()}, "media_1": a[a.g < META].r.mean(), "media_2": a[a.g >= META].r.mean(), **{f"{k}_dopo": v for k, v in stat(x[x.g >= T5].r.values).items()}})
    return out


def carica(data):
    G["data"] = data
    D = {s: B.carica_daily(data, s) for s in SY}
    G["pct"] = {s: K.COSTO_LATO[s] / D[s].close[V.T_SCELTA:V.T1].mean() for s in SY}
    with Pool(2) as p:
        G["S"] = dict(p.map(prepara, SY))


def controllo(data):
    """La versione base deve ridare gli stessi trade di backtest.trades_orb."""
    for s in SY:
        vecchi = B.trades_orb(B.carica_5m(data, s, "America/New_York", dal="2022"), None, "09:30", 30, "16:00")
        a = pd.DataFrame(vecchi).iloc[:, :5].set_axis(["g", "dir", "ent", "f", "usc"], axis=1)
        a, b = a[a.g <= FINE].reset_index(drop=True), trade(s, BASE)
        b = b[b.g >= a.g[0]].reset_index(drop=True)
        print("controllo", s, len(a), len(b), "massima differenza", abs(a.usc - b.usc).max(), abs(a.ent - b.ent).max())
        assert len(a) == len(b) and (a.g == b.g).all() and (a.dir == b.dir).all() and np.allclose(a.usc, b.usc) and np.allclose(a.ent, b.ent)


def scegli(W):
    ok = W[(W.trade_prima >= 40 * 17.9) & (W.media_1 > 0) & (W.media_2 > 0)]
    return ok.sort_values("t_prima", ascending=False)


def main(data, repo):
    carica(data)
    controllo(data)
    with Pool(4) as p:
        W = pd.DataFrame([x for y in p.imap_unordered(_uno, ORB + RUM, 8) for x in y]).sort_values(["nome", "mercato"])
    W.to_csv(f"{repo}/risultati/orb_migliorata.csv", index=False)
    pd.set_option("display.width", 250, "display.max_columns", 50, "display.max_rows", 200, "display.max_colwidth", 95)
    c = ["nome", "mercato", "trade_prima", "pf_prima", "t_prima", "trade_dopo", "pf_dopo", "t_dopo", "vincenti_dopo"]
    X = scegli(W)
    print("prove", len(W), "ammesse", len(X))
    print("\nbase"); print(W[W.par == repr(BASE)][c].round(2).to_string(index=False))
    print("\nscelte sul 2004-2021"); print(X[c].head(20).round(2).to_string(index=False))
    print("\nzona di rumore"); print(W[W.nome.str.startswith("Zona")][c].round(2).to_string(index=False))
    print("\nmigliori 5 anni (senno di poi)"); print(W[W.trade_dopo >= 100].sort_values("t_dopo", ascending=False)[c].head(10).round(2).to_string(index=False))
    print("correlazione di rango t prima/dopo", round(W.t_prima.rank().corr(W.t_dopo.rank()), 2), "| prime 20: PF mediano prima", round(X.pf_prima.head(20).median(), 2), "dopo", round(X.pf_dopo.head(20).median(), 2))


if __name__ == "__main__":
    main(*sys.argv[1:3])
