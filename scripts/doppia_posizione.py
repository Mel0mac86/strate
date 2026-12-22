"""Configurazione CAGR massimo (RSI(2) + ORB, walk-forward parametri fissi, rischio standard 4x) con ogni
operazione aperta DUE volte. Varianti:
  A. due posizioni uguali (stessa entrata e stessa uscita), a 4x l'una (= 8x), 3x l'una, 2x l'una, o solo su
     una delle due strategie
  B. uscita divisa: la seconda posizione chiude prima con un take profit (RSI(2): +0,5 o +1 ATR; ORB: +1R o +2R),
     la prima segue la regola normale; in una versione, dopo il take profit lo stop della prima va a pareggio (ORB)
  C. piramide: la seconda si apre solo se il trade va in guadagno (RSI(2): chiusura sopra il prezzo d'ingresso,
     ingresso all'apertura successiva; ORB: ordine stop a +0,5R o +1R dall'ingresso)
  D. media: la seconda si apre solo se il trade va in perdita (RSI(2): chiusura sotto il prezzo d'ingresso;
     ORB: ordine limite a -0,5R, stesso stop)
Ipotesi prudenti sulle barre: se nella stessa barra a 5 minuti sono toccati sia lo stop sia un altro livello,
vale lo stop (dopo l'eventuale apertura della seconda posizione). Il take profit giornaliero di RSI(2) e' un
ordine limite: si controlla il massimo del giorno; se e' toccato il giorno d'ingresso la posizione e' chiusa in
giornata. Ognuna: percorso dall'11/12/2023, 13 date di partenza, ultimo anno.

Uso: python scripts/doppia_posizione.py <cartella_dati> <cartella_repo>
"""
import os, sys
import numpy as np
import pandas as pd

sys.path.insert(0, os.path.dirname(__file__))
import anti_martingala as A  # noqa: E402
import backtest as B  # noqa: E402
import conto_50euro as C  # noqa: E402
import ottimizza as O  # noqa: E402

_dimensiona = C.Conto.dimensiona


def _dimensiona_registra(self, it, equity, margine_usato, g):
    """Come Conto.dimensiona, ma somma per ogni segnale il rischio davvero preso da tutte le sue posizioni,
    in rapporto al rischio standard del segnale (1 = come una sola posizione standard)."""
    u = _dimensiona(self, it, equity, margine_usato, g)
    if u > 0 and "sig" in it:
        if not hasattr(self, "per_segnale"):
            self.per_segnale = {}
        self.per_segnale[it["sig"]] = self.per_segnale.get(it["sig"], 0.0) + \
            u * it["base"] * self.eur(it["sym"], g) / (it["r0"] * self.mult * equity)
    return u


C.Conto.dimensiona = _dimensiona_registra


def r_medio(intenti, strat):
    """Guadagno medio per segnale, prima dei costi, in multipli del rischio di una posizione standard
    (ORB: R = distanza dallo stop; RSI(2): ATR)."""
    tot = {}
    for x in intenti:
        if x["strat"] == strat:
            tot[x["sig"]] = tot.get(x["sig"], 0.0) + x["dir"] * (x["px_out"] - x["px_in"]) / x["base"] * x["rischio"] / x["r0"]
    return round(float(np.mean(list(tot.values()))), 3) if tot else 0.0

MULT = 4
# (gruppo, nome, regola, parametri, peso di ogni posizione, strategie raddoppiate, rischio massimo per segnale)
VARIANTI = [
    ("Riferimento", "1 posizione da 4x (standard)", None, {}, 1.0, (), "4x"),
    ("A. Due posizioni uguali", "2 × 4x", "copia", {}, 1.0, ("RSI2", "ORB"), "8x"),
    ("A. Due posizioni uguali", "2 × 3x", "copia", {}, 0.75, ("RSI2", "ORB"), "6x"),
    ("A. Due posizioni uguali", "2 × 2x", "copia", {}, 0.5, ("RSI2", "ORB"), "4x"),
    ("A. Due posizioni uguali", "2 × 4x solo sull'ORB", "copia", {}, 1.0, ("ORB",), "8x ORB, 4x RSI(2)"),
    ("A. Due posizioni uguali", "2 × 4x solo su RSI(2)", "copia", {}, 1.0, ("RSI2",), "8x RSI(2), 4x ORB"),
    ("B. Uscita divisa", "2 × 2x, la 2ª chiude a +0,5 ATR / +1R", "tp", {"atr": 0.5, "r": 1.0}, 0.5, ("RSI2", "ORB"), "4x"),
    ("B. Uscita divisa", "2 × 2x, la 2ª chiude a +1 ATR / +2R", "tp", {"atr": 1.0, "r": 2.0}, 0.5, ("RSI2", "ORB"), "4x"),
    ("B. Uscita divisa", "2 × 4x, la 2ª chiude a +0,5 ATR / +1R", "tp", {"atr": 0.5, "r": 1.0}, 1.0, ("RSI2", "ORB"), "8x"),
    ("B. Uscita divisa", "2 × 4x, la 2ª chiude a +0,5 ATR / +1R, poi stop a pareggio (ORB)", "tp",
     {"atr": 0.5, "r": 1.0, "pareggio": True}, 1.0, ("RSI2", "ORB"), "8x"),
    ("C. Piramide", "4x + 2ª da 4x se in guadagno (ORB a +0,5R)", "piramide", {"r": 0.5}, 1.0, ("RSI2", "ORB"), "8x"),
    ("C. Piramide", "4x + 2ª da 4x se in guadagno (ORB a +1R, stop a pareggio)", "piramide",
     {"r": 1.0, "pareggio": True}, 1.0, ("RSI2", "ORB"), "8x"),
    ("C. Piramide", "2x + 2ª da 2x se in guadagno (ORB a +0,5R)", "piramide", {"r": 0.5}, 0.5, ("RSI2", "ORB"), "4x"),
    ("D. Media", "4x + 2ª da 4x se in perdita (ORB a −0,5R)", "media", {"r": 0.5}, 1.0, ("RSI2", "ORB"), "8x"),
    ("D. Media", "2x + 2ª da 2x se in perdita (ORB a −0,5R)", "media", {"r": 0.5}, 0.5, ("RSI2", "ORB"), "4x"),
]


# ----------------------------------------------------------------------------- sessioni ORB (come B.trades_orb)
def sessioni(m5, minuti=30, t_open="09:30", t_close="16:00"):
    t0 = pd.Timestamp(t_open).time()
    t_fr = (pd.Timestamp(t_open) + pd.Timedelta(minutes=minuti)).time()
    t_last = (pd.Timestamp(t_close) - pd.Timedelta(minutes=5)).time()
    out = {}
    for g, day in m5.groupby(m5.index.date):
        tt = day.index.time
        rng = day[(tt >= t0) & (tt < t_fr)]
        sess = day[(tt >= t_fr) & (tt <= t_last)]
        if len(rng) < minuti // 5 or len(sess) < 10 or sess.index[-1].time() != t_last:
            continue
        hi, lo = rng.high.max(), rng.low.min()
        if hi - lo > 0:
            out[pd.Timestamp(g)] = (sess.open.values, sess.high.values, sess.low.values, sess.close.values, hi, lo)
    return out


def gambe_orb(s, regola, par):
    """Ritorna (gamba1, gamba2 o None). Gamba = (px_in, px_out, stop per il rischio, k_in, k_out)."""
    o, h, l, c, hi, lo = s
    dist = hi - lo
    i = None
    for k in range(len(o)):
        if h[k] >= hi and l[k] <= lo:
            # entrambi i lati nella stessa barra: ingresso e stop, perdita di 1R (come in backtest._breakout).
            # La seconda posizione, se prevista, fa la stessa fine; la piramide si assume non scattata.
            if o[k] <= lo:
                pos, ent, stop0 = -1, o[k], hi
            else:
                pos, ent, stop0 = 1, max(o[k], hi), lo
            g1 = (ent, stop0, stop0, 1.5, 1.5)
            if regola in ("copia", "tp"):
                return g1, g1
            if regola == "media":
                return g1, (ent - pos * par["r"] * dist, stop0, stop0, 1.0, 1.5)
            return g1, None
        if h[k] >= hi:
            i, pos, ent, stop0 = k, 1, max(o[k], hi), lo
            break
        if l[k] <= lo:
            i, pos, ent, stop0 = k, -1, min(o[k], lo), hi
            break
    if i is None:
        return None
    n = len(o)
    toccato = lambda j, liv: (l[j] <= liv) if pos == 1 else (h[j] >= liv)          # stop sotto (long)
    oltre = lambda j, liv: (h[j] >= liv) if pos == 1 else (l[j] <= liv)            # livello sopra (long)
    fill_stop = lambda j, liv: min(o[j], liv) if pos == 1 else max(o[j], liv)
    fill_su = lambda j, liv: max(o[j], liv) if pos == 1 else min(o[j], liv)
    STOP, LIM = 1.5, 1.0

    if regola in (None, "copia"):
        g1 = None
        for j in range(i + 1, n):
            if toccato(j, stop0):
                g1 = (ent, fill_stop(j, stop0), stop0, STOP, STOP); break
        g1 = g1 or (ent, c[-1], stop0, STOP, LIM)
        return g1, (g1 if regola == "copia" else None)

    if regola == "tp":
        tgt = ent + pos * par["r"] * dist
        g1 = g2 = None
        stop1 = stop0
        for j in range(i + 1, n):
            if g1 is None and toccato(j, stop1):
                g1 = (ent, fill_stop(j, stop1), stop0, STOP, STOP)
            if g2 is None and toccato(j, stop0):
                g2 = (ent, fill_stop(j, stop0), stop0, STOP, STOP)
            if g2 is None and oltre(j, tgt):
                g2 = (ent, fill_su(j, tgt), stop0, STOP, LIM)
                if par.get("pareggio"):
                    stop1 = ent  # dalla barra successiva
            if g1 is not None and g2 is not None:
                break
        g1 = g1 or (ent, c[-1], stop0, STOP, LIM)
        g2 = g2 or (ent, c[-1], stop0, STOP, LIM)
        return g1, g2

    if regola == "piramide":
        liv = ent + pos * par["r"] * dist
        stop, add = stop0, None
        for j in range(i + 1, n):
            if add is None and oltre(j, liv):
                add = fill_su(j, liv)
                if par.get("pareggio"):
                    stop = ent
                if toccato(j, stop):  # nella stessa barra: aperta e poi fermata (ipotesi prudente)
                    return (ent, stop, stop0, STOP, STOP), (add, stop, stop, STOP, STOP)
                continue
            if toccato(j, stop):
                px = fill_stop(j, stop)
                return (ent, px, stop0, STOP, STOP), ((add, px, stop, STOP, STOP) if add is not None else None)
        return (ent, c[-1], stop0, STOP, LIM), ((add, c[-1], stop, STOP, LIM) if add is not None else None)

    if regola == "media":
        liv = ent - pos * par["r"] * dist
        add = None
        for j in range(i + 1, n):
            if add is None and toccato(j, liv):
                add = fill_stop(j, liv)  # ordine limite: fill al livello o all'apertura se c'e' un gap
            if toccato(j, stop0):
                px = fill_stop(j, stop0)
                return (ent, px, stop0, STOP, STOP), ((add, px, stop0, LIM, STOP) if add is not None else None)
        return (ent, c[-1], stop0, STOP, LIM), ((add, c[-1], stop0, LIM, LIM) if add is not None else None)
    raise ValueError(regola)


# ----------------------------------------------------------------------------- seconda posizione RSI(2)
def seconda_daily(it, d, regola, par):
    idx, o, h, c = d.index, d.open.values, d.high.values, d.close.values
    t_in = idx.get_loc(it["d_in"])
    fine = it["d_out"]
    if regola == "copia":
        return dict(it)
    if regola == "tp":
        tgt = it["px_in"] + it["dir"] * par["atr"] * it["base"]
        if h[t_in] >= tgt:  # toccato il giorno d'ingresso: chiusa in giornata
            return {**it, "tipo": "I", "d_out": it["d_in"], "px_out": tgt, "stop": d.low.values[t_in], "k_out": 1.0}
        t = t_in + 1
        while t < len(idx) and idx[t] < fine:
            if h[t] >= tgt:
                return {**it, "d_out": idx[t], "px_out": max(o[t], tgt)}
            t += 1
        return dict(it)
    if regola in ("piramide", "media"):
        t = t_in + 1
        while t < len(idx) and idx[t] < fine.normalize():
            if (c[t - 1] > it["px_in"]) == (regola == "piramide") and c[t - 1] != it["px_in"]:
                return {**it, "d_in": idx[t], "px_in": o[t]}
            t += 1
        return None
    raise ValueError(regola)


def costruisci_intenti(base, Dd, S, regola, par, peso, raddoppia):
    out, n2 = [], 0
    for k, it in enumerate(base):
        w = peso if it["strat"] in raddoppia else 1.0
        it = {**it, "rischio": it["rischio"] * w, "sig": k, "r0": it["rischio"]}
        if regola is None or it["strat"] not in raddoppia:
            out.append(it); continue
        if it["tipo"] == "D":
            out.append(it)
            b = seconda_daily(it, Dd[it["sym"]], regola, par)
        else:
            gg = gambe_orb(S[it["sym"]][it["d_in"]], regola, par)
            g1, g2 = gg
            assert regola != "copia" or abs(g1[1] - it["px_out"]) < 1e-9, "ORB diverso dall'originale"
            mk = lambda g: {**it, "px_in": g[0], "px_out": g[1], "stop": g[2], "k_in": g[3], "k_out": g[4]}
            out.append(mk(g1))
            b = mk(g2) if g2 is not None else None
        if b is not None:
            out.append(b); n2 += 1
    return out, n2


def main(data, repo):
    D, Dd, L = O.libreria(data)
    confini = O.PERIODI + [O.FINE + pd.Timedelta(days=1)]
    sel = [(confini[i], confini[i + 1], O.seleziona(L, confini[i], fissi=True)) for i in range(len(O.PERIODI))]
    base = O.intenti_da_selezioni(Dd, sel, ["RSI2", "ORB"])
    S = {s: sessioni(B.carica_5m(data, s, "America/New_York")) for s in sorted({x["sym"] for x in base if x["tipo"] == "I"})}
    # controllo: la prima gamba senza varianti riproduce i trade ORB originali
    for it in base:
        if it["tipo"] == "I":
            g1, _ = gambe_orb(S[it["sym"]][it["d_in"]], None, {})
            assert abs(g1[0] - it["px_in"]) < 1e-9 and abs(g1[1] - it["px_out"]) < 1e-9, it

    righe = []
    for gruppo, nome, regola, par, peso, radd, rmax in VARIANTI:
        it, n2 = costruisci_intenti(base, Dd, S, regola, par, peso, radd)
        eq, conto = A.esegui(D, it, MULT, None)
        mm = O.misura(eq)
        cagr, dds, cf = [], [], 0
        for p in O.PARTENZE:
            e2, c2 = A.esegui(D, it, MULT, None, inizio=p)
            m2 = O.misura(e2)
            cagr.append(m2["rend_annuo_pct"]); dds.append(m2["max_dd_pct"]); cf += c2.stat["chiusure_forzate"] > 0
        ult, _ = A.esegui(D, it, MULT, None, inizio=pd.Timestamp("2025-12-11"))
        tr = pd.DataFrame(conto.trades)
        r = {"gruppo": gruppo, "variante": nome, "rischio_max_per_segnale": rmax, **mm,
             "segnali": len(base), "seconde_posizioni": n2, "trade_eseguiti": conto.stat["eseguiti"],
             "saltati_minimo": conto.stat["saltati_minimo"], "saltati_margine": conto.stat["saltati_margine"],
             "chiusure_forzate": conto.stat["chiusure_forzate"],
             "rischio_effettivo_per_segnale": round(float(np.mean(list(conto.per_segnale.values()))) * MULT, 2),
             "posizioni_al_lotto_minimo_pct": round(conto.stat["forzati_minimo"] / max(conto.stat["eseguiti"], 1) * 100, 1),
             "orb_r_medio_per_segnale": r_medio(it, "ORB"), "rsi2_atr_medio_per_segnale": r_medio(it, "RSI2"),
             "vincenti_pct": round(float((tr.pnl > 0).mean() * 100), 1) if len(tr) else 0.0,
             "partenze_rend_annuo_mediano": float(np.median(cagr)), "partenze_rend_annuo_peggiore": min(cagr),
             "partenze_in_perdita": int(sum(c < 0 for c in cagr)), "partenze_dd_peggiore": min(dds),
             "partenze_con_chiusura_forzata": int(cf), "ultimo_anno_rend_pct": round((ult.iloc[-1] / 50 - 1) * 100, 1)}
        righe.append(r)
        print("ok", nome, r["capitale_finale"], r["rend_annuo_pct"], r["partenze_rend_annuo_mediano"],
              r["partenze_rend_annuo_peggiore"], r["partenze_dd_peggiore"], r["partenze_con_chiusura_forzata"], n2,
              r["rischio_effettivo_per_segnale"], r["posizioni_al_lotto_minimo_pct"], r["orb_r_medio_per_segnale"],
              r["rsi2_atr_medio_per_segnale"], flush=True)
    R = pd.DataFrame(righe)
    R.to_csv(f"{repo}/risultati/doppia_posizione.csv", index=False)
    pd.set_option("display.width", 300, "display.max_rows", 100, "display.max_colwidth", 60)
    print(R.to_string(index=False))
    print("FINE_DOPPIA", flush=True)


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2])
