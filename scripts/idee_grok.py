"""Prova le 5 idee proposte da Grok su B 2% + zona di rumore 4%, con le regole scritte da lui e i valori vicini che suggerisce.

Regola fissata prima: l'idea passa se migliora il risultato sia nel 2004-2012 sia nel 2013-2021; gli ultimi 5 anni sono la verifica.
Le idee 1 e 4 cambiano il rischio: per non premiare chi rischia di piu', i pesi sono riscalati in modo che il rischio medio del 2004-2021 sia quello attuale.
Risultati in ATR giornalieri, costi inclusi. Uso: python scripts/idee_grok.py <cartella_dati> <cartella_repo>   (circa 1 minuto)"""
import json, os, sys
from multiprocessing import Pool
import numpy as np
import pandas as pd

sys.path.insert(0, os.path.dirname(__file__))
import orb_contro_b as X  # noqa: E402
import perdite as P  # noqa: E402
import trailing as TS  # noqa: E402
from b_antimartingala import ANNO, B, C, DA, FINE, M, R, SY, T5, TRE, V  # noqa: E402
from cerca_pf import stato  # noqa: E402

G, CF, DD, PF, FZ = P.G, "Capitale finale (€)", "Max drawdown", "Profit factor", "Chiusure forzate ESMA"
Z0 = pd.Timestamp("2004-01-02")


# ----------------------------------------------------------------------------- idea 3: isteresi in uscita
def zona_isteresi(buffer):
    """Come orb_migliorata.rumore, ma si esce solo se il prezzo rientra nella zona di piu' di buffer x movimento medio dell'ora."""
    out = []
    for s in SY:
        S = G["S"][s]
        O, H, L, Cl = (S["M"][k] for k in ("open", "high", "low", "close"))
        ap, atr = O[:, :1], S["e"]["atr"]
        mov = pd.DataFrame(np.abs(Cl / ap - 1)).rolling(14).mean().shift().values
        ieri = np.concatenate([[np.nan], Cl[:-1, 77]])[:, None]
        su, giu, m = np.fmax(ap, ieri), np.fmin(ap, ieri), X.RUM[0]
        ok = S["ok"][:, 0] & S["ok"][:, 77] & (S["ok"].sum(1) >= 60) & np.isfinite(mov).all(1) & (atr > 0) & np.isfinite(S["e"]["su"]) & (S["g"] >= Z0)
        for d in np.flatnonzero(ok):
            pos = 0
            for b in range(5, 77, 6):
                c, q = Cl[d, b], mov[d, b]
                if (pos == 1 and c < su[d, 0] * (1 + (m - buffer) * q)) or (pos == -1 and c > giu[d, 0] * (1 - (m - buffer) * q)):
                    out.append((s, S["g"][d], pos, ent, O[d, b + 1], i, b, atr[d], min(L[d, i:b + 1]) if pos > 0 else max(H[d, i:b + 1]))); pos = 0
                if pos == 0 and (c > su[d, 0] * (1 + m * q) or c < giu[d, 0] * (1 - m * q)):
                    pos, ent, i = (1 if c > su[d, 0] * (1 + m * q) else -1), O[d, b + 1], b + 1
            if pos:
                out.append((s, S["g"][d], pos, ent, Cl[d, 77], i, 77, atr[d], min(L[d, i:]) if pos > 0 else max(H[d, i:])))
    T = pd.DataFrame(out, columns=["sym", "g", "dir", "ent", "usc", "i", "j", "dist", "peggio"])
    k = T.sym.map({s: G["S"][s]["k"] for s in SY})
    return T.assign(r=(T.dir * (T.usc - T.ent) - k * (T.ent + T.usc)) / T.dist, fermato=False, w=1.0)


# ----------------------------------------------------------------------------- idee 1 e 4: rischio diverso da trade a trade
def pesi_orari(p):
    T = G["T"]["RUM"]
    m = 570 + 5 * T.i
    return T.assign(w=np.where(m <= 630, p[0], np.where(m <= 780, p[1], p[2])) / 4)


def pesi_indici(uno, contro):
    """Segnale dell'altro indice allo stesso controllo: uguale = rischio pieno, assente = `uno`, opposto = `contro`."""
    T, altri = G["T"]["RUM"], {}
    for t in T.itertuples():
        altri.setdefault((t.sym, t.g), []).append((t.i, t.j, t.dir))
    w = []
    for t in T.itertuples():
        d = next((q for i, j, q in altri.get((SY[1 - SY.index(t.sym)], t.g), []) if i <= t.i <= j), 0)
        w.append(uno if d == 0 else 1.0 if d == t.dir else contro)
    return T.assign(w=w)


# ----------------------------------------------------------------------------- idee 2 e 5: strategia B
def b_segnale(filtro=None):
    """Rigenera i trade di B; con `filtro` si compra solo se ATR(20) <= filtro x ATR(60)."""
    out = []
    for s in SY:
        d = G["D"][s]
        c, r2 = d.close, B.rsi(d.close, 2)
        tr = pd.concat([d.high - d.low, (d.high - c.shift()).abs(), (d.low - c.shift()).abs()], axis=1).max(axis=1)
        entra = (r2 < 15) & (c > c.rolling(100).mean())
        if filtro:
            entra &= tr.rolling(20).mean() <= filtro * tr.rolling(60).mean()
        x = stato(entra, r2 > 70)
        x[:200] = 0
        a = None
        for g in range(1, len(d)):
            if x[g - 1] and a is None:
                a = g
            elif not x[g - 1] and a is not None:
                out.append((s, a, g, d.index[a], d.index[g], d.open.values[a], d.open.values[g], d.atr.values[a - 1], P.netto_b(s, d, a, g))); a = None
        if a is not None:
            out.append((s, a, len(d) - 1, d.index[a], d.index[-1] + pd.Timedelta(hours=23), d.open.values[a], c.values[-1], d.atr.values[a - 1], P.netto_b(s, d, a, len(d) - 1, c.values[-1])))
    T = pd.DataFrame(out, columns=["sym", "a", "b", "d_in", "d_out", "px_in", "px_out", "base", "r"])
    return T[T.d_in >= DA].reset_index(drop=True).assign(g=lambda y: y.d_in, w=1.0, stop=False)


def b_due_stadi(quota, trail, giorni):
    """Meta' si vende al segnale (RSI > 70). Il resto segue il prezzo: stop a `trail` ATR dal massimo toccato dopo il segnale, aggiornato a fine giornata;
    si chiude comunque alla prossima uscita del segnale o dopo `giorni` giorni di borsa."""
    T = b_segnale()
    righe = [T.assign(w=quota)]
    resto = []
    for s in SY:
        d, t = G["D"][s], T[T.sym == s].reset_index(drop=True)
        o, h, l, c, atr = d.open.values, d.high.values, d.low.values, d.close.values, d.atr.values
        for n, q in t.iterrows():
            z = q.copy()
            z["w"] = 1 - quota
            if q.d_out == q.d_out.normalize():
                lim = min([q.b + giorni, len(d) - 1] + ([t.b[n + 1]] if n + 1 < len(t) else []))
                mx = o[q.b]
                z["b"], z["d_out"], z["px_out"], z["r"] = lim, d.index[lim], o[lim], P.netto_b(s, d, q.a, lim)
                for g in range(q.b, lim):
                    st = mx - trail * atr[q.b - 1]
                    if l[g] <= st:
                        px = min(o[g], st) if g > q.b else st
                        z["b"], z["d_out"], z["px_out"], z["r"], z["stop"] = g, d.index[g], px, P.netto_b(s, d, q.a, g, px, 1.5), True
                        break
                    mx = max(mx, h[g])
            resto.append(z)
    return pd.concat(righe + [pd.DataFrame(resto)], ignore_index=True)


PROVE = {"0. Uscita sul prezzo medio (già trovata)": ("RUM", None, True),
         "1. Rischio per ora 5 / 4 / 2,5%": ("RUM", ("ore", 5, 4, 2.5), True), "1b. Al contrario: 2,5 / 4 / 5%": ("RUM", ("ore", 2.5, 4, 5), False),
         "2. B solo se ATR20 ≤ 1,3 × ATR60": ("B", ("vol", 1.3), True), "2b. con 1,2": ("B", ("vol", 1.2), False), "2c. con 1,5": ("B", ("vol", 1.5), False),
         "3. Isteresi 0,25": ("RUM", ("ist", .25), True), "3b. con 0,15": ("RUM", ("ist", .15), False), "3c. con 0,35": ("RUM", ("ist", .35), False),
         "4. Conferma dell'altro indice 4 / 2 / 0%": ("RUM", ("ind", .5, 0), True), "4b. 4 / 4 / 0%": ("RUM", ("ind", 1, 0), False), "4c. 4 / 0 / 0%": ("RUM", ("ind", 0, 0), False),
         "5. B in due stadi, trailing 0,75": ("B", ("due", .5, .75, 12), True), "5b. trailing 0,5": ("B", ("due", .5, .5, 12), False), "5c. trailing 1": ("B", ("due", .5, 1.0, 12), False)}


def trade(n):
    s, p, _ = PROVE[n]
    if p is None:
        e = TS.zona_ts("media", 0, 6)
        return G["T"]["RUM"].assign(usc=e.px, r=e.r, w=1.0)
    f = {"ore": lambda *a: pesi_orari(a), "vol": b_segnale, "ist": zona_isteresi, "ind": pesi_indici, "due": b_due_stadi}[p[0]]
    return f(*p[1:])


def _prova(n):
    s, p, princ = PROVE[n]
    T, base = trade(n), G["T"][s]
    k = 1.0
    if p and p[0] in ("ore", "ind"):                                   # stesso rischio totale nel 2004-2021
        k = (base.g < P.T5).sum() / T.w[T.g < P.T5].sum()
    y = (T.r * T.w * k)
    o = {"idea": n, "strategia": s, "principale": princ, "scala": k}
    rng = np.random.default_rng(1)
    q, q0 = y.groupby(T.g).sum(), base.r.groupby(base.g).sum()
    diff = q.sub(q0, fill_value=0)
    for m, a, b in (("p1", Z0, P.META), ("p2", P.META, P.T5), ("dopo", P.T5, FINE + pd.Timedelta(days=1))):
        x, z = y[(T.g >= a) & (T.g < b)], base.r[(base.g >= a) & (base.g < b)]
        o |= {f"somma_{m}": x.sum(), f"base_{m}": z.sum(), f"pf_{m}": P.pf(x[x != 0]), f"base_pf_{m}": P.pf(z), f"n_{m}": int((T.w[x.index] > 0).sum())}
    for m, c in (("prima", diff.index < P.T5), ("dopo", diff.index >= P.T5)):
        d = diff[c].values
        o[f"prob_{m}"] = float((d[rng.integers(0, len(d), (4000, len(d)))].sum(1) <= 0).mean())
    an = diff.groupby(diff.index.year).sum()
    o["anni_meglio"], o["anni"] = int((an > 1e-9).sum()), int(len(an))
    return o


def intenti(zt, bt):
    z = zt[zt.w > 0]
    out = [{**i, "f": .04 * w} for i, w in zip(X.intraday("RUM", z), z.w)]
    for t in bt[bt.w > 0].itertuples():
        # il conto chiude a inizio giornata: uno stop nel giorno d'ingresso si sposta al giorno dopo, allo stesso prezzo
        fine = max(t.d_out, t.d_in + pd.offsets.BDay(1)) if t.stop else t.d_out
        out.append(dict(strat="B", sym=t.sym, dir=1, d_in=t.d_in, px_in=t.px_in, d_out=fine, px_out=t.px_out, base=t.base, tipo="D", k_in=1.0, k_out=1.5 if t.stop else 1.0, f=.02 * t.w))
    return out


def _gira(a):
    n, da, al, cap = a
    V.costi("pct")
    C.INIZIO, C.FINE = da, al
    it = sorted([{**i, "rischio": i["f"]} for i in G["it"][n] if da <= i["d_in"] <= al], key=lambda i: (i["d_in"], i["strat"], i["sym"]))
    c = R.Conto({s: d[da - pd.Timedelta(days=30):al] for s, d in G["D"].items()}, "micro", 1, cap)
    eq = pd.concat([pd.Series({da - pd.Timedelta(days=1): cap}), c.esegui(it)])
    return {"variante": n, "da": da, "al": al, "capitale": cap, **M.metriche_conto(eq, cap), **M.metriche_trade(pd.DataFrame(c.trades)), "Saltati per lotto minimo": c.stat["saltati_minimo"], FZ: c.stat["chiusure_forzate"]}


def main(data, repo):
    P.carica(data)
    TS.limiti()
    # controlli: con i parametri neutri si devono riottenere i trade di partenza
    b0, z0 = b_segnale(), zona_isteresi(0)
    k = lambda T, c: T.sort_values(["sym", *c])
    assert len(b0) == len(G["T"]["B"]) and np.allclose(k(b0, ["d_in"]).r, k(G["T"]["B"], ["d_in"]).r)
    assert len(z0) == len(G["T"]["RUM"]) and np.allclose(k(z0, ["g", "i"]).r, k(G["T"]["RUM"], ["g", "i"]).r)
    with Pool(4) as p:
        U = pd.DataFrame(p.map(_prova, PROVE, 1))
    U["passa"] = (U.somma_p1 > U.base_p1) & (U.somma_p2 > U.base_p2)
    U["confermata"] = U.passa & (U.somma_dopo > U.base_dopo)
    U.to_csv(f"{repo}/risultati/idee_grok.csv", index=False)
    pd.set_option("display.width", 230, "display.max_rows", 200, "display.max_colwidth", 45, "display.max_columns", 40)
    print(U.drop(columns=["strategia", "principale"]).round(2).to_string(index=False))

    Tz, Tb = G["T"]["RUM"].assign(w=1.0), b0
    tr = {n: trade(n) for n in PROVE if PROVE[n][2]}
    G["it"] = {"Com'è ora": intenti(Tz, Tb), **{n: intenti(t, Tb) if PROVE[n][0] == "RUM" else intenti(Tz, t) for n, t in tr.items()}}
    lav = [(n, d, FINE, c) for d, c in ((T5, 50.0), (TRE, 50.0), (ANNO, 50.0), (DA, 50.0), (T5, 10000.0)) for n in G["it"]]
    fin = [(n, d, d + pd.DateOffset(years=5), 50.0) for d in pd.date_range(DA, T5, freq=pd.DateOffset(months=3)) for n in G["it"]]
    with Pool(4) as p:
        ris = p.map(_gira, lav + fin, 1)
    A, W = pd.DataFrame(ris[:len(lav)]), pd.DataFrame(ris[len(lav):])
    v = pd.read_csv(f"{repo}/risultati/orb_contro_b.csv")
    for d in (T5, TRE, ANNO, DA):
        q = v[(v.conto == "B 2% + Rumore 4%") & (v.da == str(d.date())) & (v.capitale == 50)][CF].iloc[0]
        assert abs(A[(A.variante == "Com'è ora") & (A.da == d) & (A.capitale == 50)][CF].iloc[0] / q - 1) < 1e-9
    A.to_csv(f"{repo}/risultati/idee_grok_conto.csv", index=False)
    W[["variante", "da", CF, DD, PF, FZ]].to_csv(f"{repo}/risultati/idee_grok_finestre.csv", index=False)
    print(A[["variante", "da", "capitale", CF, DD, PF, "Sharpe", "Trade", "Win rate", "Saltati per lotto minimo", FZ]].to_string(index=False, float_format=lambda x: f"{x:.3f}"))
    f, g = W.pivot(index="da", columns="variante", values=CF), W.groupby("variante", sort=False)
    print(pd.DataFrame({"mediana": g[CF].median(), "min": g[CF].min(), "calo_max": g[DD].min(), "batte": f.gt(f["Com'è ora"] * (1 + 1e-9), axis=0).mean()}).round(2).loc[list(G["it"])].to_string())


if __name__ == "__main__":
    main(*sys.argv[1:3])
