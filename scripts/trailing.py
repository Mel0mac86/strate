"""Trailing stop provato in modi diversi su B 2% + zona di rumore 4%.

Stessa regola di perdite.py: un trailing passa se migliora la somma dei risultati sia nel 2004-2012 sia nel 2013-2021; gli ultimi 5 anni sono la verifica.
Lo stop si aggiorna solo con le barre gia' chiuse (5 minuti per la zona, giornaliere per B) e paga 1,5 volte il costo normale. Risultati in ATR, costi inclusi.
Uso: python scripts/trailing.py <cartella_dati> <cartella_repo>   (circa 1 minuto)"""
import os, sys
from multiprocessing import Pool
import numpy as np
import pandas as pd

sys.path.insert(0, os.path.dirname(__file__))
import orb_contro_b as X  # noqa: E402
import perdite as P  # noqa: E402
from b_antimartingala import ANNO, B, C, DA, FINE, M, R, SY, T5, TRE, V  # noqa: E402

G, CF, DD, PF, FZ = P.G, "Capitale finale (€)", "Max drawdown", "Profit factor", "Chiusure forzate ESMA"
INF = np.inf


def limiti():
    """Limite della zona a ogni barra da 5 minuti e prezzo medio della giornata (senza volumi, al posto del VWAP)."""
    G["ZL"] = {}
    for s in SY:
        S, T = G["S"][s], G["T"]["RUM"]
        O, H, L, Cl = (S["M"][k] for k in ("open", "high", "low", "close"))
        k = S["g"].get_indexer(T.g[T.sym == s])
        mov = pd.DataFrame(np.abs(Cl / O[:, :1] - 1)).rolling(14).mean().shift().values * X.RUM[0]
        ieri = np.concatenate([[np.nan], Cl[:-1, 77]])[:, None]
        su, giu = np.fmax(O[:, :1], ieri) * (1 + mov), np.fmin(O[:, :1], ieri) * (1 - mov)
        medio = np.cumsum((H + L + Cl) / 3, 1) / np.arange(1, 79)
        G["ZL"][s] = su[k], giu[k], medio[k]


def zona_ts(tipo, a=0, x=0):
    """Ritorna risultato in ATR, prezzo di uscita e True se l'uscita paga il costo dello stop. NaN = trade saltato perche' quello prima e' ancora aperto."""
    T, ris = G["T"]["RUM"], {}
    for s in SY:
        t = T[T.sym == s]
        O, H, L, Cl = G["ZB"][s]
        su, giu, med = G["ZL"][s]
        k_, prima = G["S"][s]["k"], (None, -1)
        for n, (id_, g, d, e, i, j, at, u) in enumerate(zip(t.index, t.g, t.dir, t.ent, t.i, t.j, t.dist, t.usc)):
            if g == prima[0] and i <= prima[1]:
                ris[id_] = (np.nan, np.nan, False); continue
            lo, hi, op, cl = (L[n], H[n], O[n], Cl[n]) if d > 0 else (-H[n], -L[n], -O[n], -Cl[n])
            lim, me = (su[n] if d > 0 else -giu[n]), d * med[n]
            en, us, cs, stop, mx, mc = d * e, d * u, 1.0, -INF, d * e, d * e
            corre = tipo == "corre"                                    # il trailing sostituisce l'uscita al rientro nella zona
            fine = 77 if corre or j == 77 else j - 1
            if corre:
                us = cl[77]
            esce = j if not corre else 77
            for b in range(i, fine + 1):
                if tipo in ("fisso", "corre"):
                    stop = mx - x * at
                elif tipo == "dopo" and mx >= en + a * at:             # parte solo dopo un guadagno di a ATR
                    stop = mx - x * at
                elif tipo == "quota" and mx >= en + a * at:            # restituisce al massimo la quota x del guadagno
                    stop = en + (1 - x) * (mx - en)
                elif tipo == "gradini" and (b - i) % 6 == 0:           # si aggiorna ogni 30 minuti
                    stop = max(stop, mx - x * at)
                elif tipo == "barre" and b - i >= 1 and b >= x:        # minimo delle ultime x barre da 5 minuti
                    stop = max(stop, lo[b - x:b].min()) if b - i >= x else stop
                elif tipo == "sera" and b >= a:                        # solo dopo una certa ora
                    stop = mx - x * at
                if lo[b] <= stop:
                    us, cs, esce = (min(op[b], stop) if b > i else stop), 1.5, b; break
                mx, mc = max(mx, hi[b]), max(mc, cl[b])
                if b < fine and ((tipo == "chiusura" and cl[b] < mc - x * at) or (tipo == "limite" and (b + 1) % x == 0 and cl[b] < lim[b]) or (tipo == "media" and (b + 1) % x == 0 and cl[b] < me[b])):
                    us, esce = op[b + 1], b; break
            ris[id_] = ((us - en - k_ * (e + cs * abs(us))) / at, d * us, cs > 1)
            prima = (g, esce)
    return pd.DataFrame.from_dict(ris, orient="index", columns=["r", "px", "stop"]).reindex(T.index)


def b_ts(tipo, a=0, x=0):
    """Come sopra per B, su candele giornaliere. `corre`: dopo RSI > 70 non vende, ma segue il prezzo con lo stop."""
    T, ris = G["T"]["B"], {}
    for s in SY:
        d = G["D"][s]
        o, h, l, c, atr, ult = d.open.values, d.high.values, d.low.values, d.close.values, d.atr.values, -1
        for t in T[T.sym == s].itertuples():
            if t.a <= ult:
                ris[t.Index] = (np.nan, pd.NaT, np.nan, False); continue
            en, at, stop, mx, mc = o[t.a], atr[t.a - 1], -INF, o[t.a], o[t.a]
            ris[t.Index], esce = (t.r, pd.Timestamp(t.d_out), t.px_out, False), t.b
            fine = len(d) - 1 if tipo == "corre" else t.b - 1
            for g in range(t.a, fine + 1):
                if tipo == "fisso":
                    stop = mx - x * at
                elif tipo == "dopo" and mx >= en + a * at:
                    stop = mx - x * at
                elif tipo == "quota" and mx >= en + a * at:
                    stop = en + (1 - x) * (mx - en)
                elif tipo == "barre" and g > t.a:
                    stop = max(stop, l[g - x:g].min())
                elif tipo == "corre" and g >= t.b:
                    stop = max(stop, h[t.a:g].max() - x * at)
                if l[g] <= stop:
                    px = min(o[g], stop) if g > t.a else stop
                    ris[t.Index], esce = (P.netto_b(s, d, t.a, g, px, 1.5), d.index[g], px, True), g; break
                mx, mc = max(mx, h[g]), max(mc, c[g])
                if tipo == "chiusura" and c[g] < mc - x * at and g + 1 < t.b:
                    ris[t.Index], esce = (P.netto_b(s, d, t.a, g + 1), d.index[g + 1], o[g + 1], False), g + 1; break
            else:
                if tipo == "corre" and t.b <= len(d) - 1:
                    ris[t.Index], esce = (P.netto_b(s, d, t.a, len(d) - 1, c[-1]), d.index[-1] + pd.Timedelta(hours=23), c[-1], False), len(d)
            ult = esce if tipo == "corre" else -1
            if tipo == "corre" and esce < len(d) and not ris[t.Index][3]:
                ult = t.b
    return pd.DataFrame.from_dict(ris, orient="index", columns=["r", "d_out", "px", "stop"]).reindex(T.index)


PROVE = {"RUM": [("fisso", 0, x) for x in (.15, .25, .35, .5, .75, 1)] + [("dopo", a, x) for a in (.25, .5, 1) for x in (.15, .25, .5)] + [("quota", a, x) for a in (.25, .5, 1) for x in (.3, .5, .7)] + [("chiusura", 0, x) for x in (.15, .25, .5, .75)]
         + [("gradini", 0, x) for x in (.15, .25, .5)] + [("barre", 0, x) for x in (3, 6, 12, 24)] + [("sera", a, x) for a in (54, 66) for x in (.15, .25, .5)] + [("limite", 0, x) for x in (1, 3)] + [("media", 0, x) for x in (1, 6)] + [("corre", 0, x) for x in (.25, .5, .75, 1, 1.5)],
         "B": [("fisso", 0, x) for x in (1, 1.5, 2, 3, 4, 5)] + [("dopo", a, x) for a in (.5, 1, 1.5) for x in (.25, .5, 1)] + [("quota", a, x) for a in (.5, 1) for x in (.3, .5, .7)] + [("chiusura", 0, x) for x in (1, 2, 3)] + [("barre", 0, x) for x in (1, 2, 3, 5)] + [("corre", 0, x) for x in (.5, 1, 1.5, 2, 3)]}


def _prova(a):
    s, t = a
    T, r = G["T"][s], (zona_ts if s == "RUM" else b_ts)(*t).r
    o = {"strategia": s, "tipo": t[0], "a": t[1], "x": t[2], "saltati": int(r.isna().sum())}
    for n, m in P.periodi(T.g).items():
        q = r[m].dropna()
        o |= {f"somma_{n}": q.sum(), f"base_{n}": T.r[m].sum(), f"pf_{n}": P.pf(q), f"vinti_{n}": (q > 0).mean(), f"peggiore_{n}": q.min()}
    return o


def conto_it(zt=None, bt=None):
    b, z = G["T"]["B"], G["T"]["RUM"]
    out = []
    y = z if zt is None else z.assign(usc=zona_ts(*zt).px, fermato=zona_ts(*zt).stop)
    out += [{**i, "f": .04} for i in X.intraday("RUM", y[y.usc.notna()])]
    e = b_ts(*bt) if bt else None
    for t in b.itertuples():
        i = dict(strat="B", sym=t.sym, dir=1, d_in=t.d_in, px_in=t.px_in, d_out=t.d_out, px_out=t.px_out, base=t.base, tipo="D", k_in=1.0, k_out=1.0, f=.02)
        if e is not None:
            q = e.loc[t.Index]
            if pd.isna(q.r):
                continue
            # il conto chiude a inizio giornata: uno stop nel giorno d'ingresso si sposta al giorno dopo, allo stesso prezzo
            i |= {"d_out": max(q.d_out, t.d_in + pd.offsets.BDay(1)) if q.stop else q.d_out, "px_out": q.px, "k_out": 1.5 if q.stop else 1.0}
        out.append(i)
    return out


def _gira(a):
    n, da, al = a
    V.costi("pct")
    C.INIZIO, C.FINE = da, al
    it = sorted([{**i, "rischio": i["f"]} for i in G["it"][n] if da <= i["d_in"] <= al], key=lambda i: (i["d_in"], i["strat"], i["sym"]))
    c = R.Conto({s: d[da - pd.Timedelta(days=30):al] for s, d in G["D"].items()}, "micro", 1, 50.0)
    eq = pd.concat([pd.Series({da - pd.Timedelta(days=1): 50.0}), c.esegui(it)])
    return {"variante": n, "da": da, "al": al, **M.metriche_conto(eq, 50.0), **M.metriche_trade(pd.DataFrame(c.trades)), FZ: c.stat["chiusure_forzate"]}


def main(data, repo):
    P.carica(data)
    limiti()
    for x in (.25, .75):                                               # il trailing fisso deve ridare quello di perdite.py
        assert np.allclose(zona_ts("fisso", 0, x).r, P.uscita_zona(G["T"]["RUM"], "trailing", x))
    assert np.allclose(zona_ts("fisso", 0, 1e6).r, G["T"]["RUM"].r) and np.allclose(b_ts("fisso", 0, 1e6).r, G["T"]["B"].r)
    with Pool(4) as p:
        U = pd.DataFrame(p.map(_prova, [(s, t) for s in PROVE for t in PROVE[s]], 1))
    U["prima"], U["base_prima"] = U.somma_p1 + U.somma_p2, U.base_p1 + U.base_p2
    U["scelto"] = (U.somma_p1 > U.base_p1) & (U.somma_p2 > U.base_p2)
    U.to_csv(f"{repo}/risultati/trailing.csv", index=False)
    pd.set_option("display.width", 220, "display.max_rows", 200)
    print(U[["strategia", "tipo", "a", "x", "saltati", "somma_p1", "base_p1", "somma_p2", "base_p2", "somma_dopo", "base_dopo", "pf_dopo", "vinti_dopo", "peggiore_dopo", "scelto"]].round(2).to_string(index=False))


if __name__ == "__main__":
    main(*sys.argv[1:3])
