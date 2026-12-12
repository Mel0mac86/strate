"""Ottimizzazione walk-forward (senza guardare il futuro) delle strategie, poi test sul conto da 50 EUR.

Metodo:
  1. libreria di varianti: per ogni famiglia di strategie e per ogni strumento, tutte le combinazioni di parametri,
     simulate con il motore percentuale di backtest.py (stessi costi reali)
  2. ogni 6 mesi (dic-2023, giu-2024, ..., giu-2026) si sceglie, guardando SOLO i dati precedenti:
       - per ogni strumento la variante con lo Sharpe migliore (tenuta solo se Sharpe passato > SOGLIA)
       - le famiglie da usare (Sharpe passato della famiglia > SOGLIA)
       - il rischio di ogni famiglia, in modo che abbia volatilita' 15% sui dati passati
     e la si usa nei 6 mesi successivi (fuori campione)
  3. le scelte vengono eseguite sul conto reale da 50 EUR (conto_50euro.Conto: lotti minimi, margine ESMA,
     chiusura forzata, swap, cambio)
Come confronto si calcola anche l'ottimo "in-sample" (parametri scelti guardando tutti i 3 anni): e' il limite
irrealistico che si otterrebbe barando.

Uso: python scripts/ottimizza.py <cartella_dati> <cartella_repo>
"""
import itertools, json, os, sys
import numpy as np
import pandas as pd

sys.path.insert(0, os.path.dirname(__file__))
import backtest as B  # noqa: E402
import conto_50euro as C  # noqa: E402

SOGLIA = 0.3
INIZIO, FINE = pd.Timestamp(B.PERIODO[0]), pd.Timestamp(B.PERIODO[1])
PERIODI = [pd.Timestamp(x) for x in ("2023-12-11", "2024-06-11", "2024-12-11", "2025-06-11", "2025-12-11", "2026-06-11")]
INIZIO_TRAIN = {"daily": pd.Timestamp("2021-01-04"), "orb": pd.Timestamp("2023-01-03")}
FAM = {"RSI2": "RSI(2) mean reversion", "ORB": "Opening Range Breakout", "TREND": "Trend Donchian",
       "MOM": "Momentum"}


def sharpe(r):
    return r.mean() / r.std() * np.sqrt(252) if r.std() > 0 else 0.0


# ----------------------------------------------------------------------------- libreria
def libreria(data):
    D = {s: B.carica_daily(data, s) for s in B.TUTTI}
    Dd = {s: d[d.index >= "2020-01-01"] for s, d in D.items()}
    L = []  # elementi: fam, sym, param, tipo, ret (Series), sig (daily) o trades (orb)

    def add_daily(fam, sym, param, sig):
        r = B.simula_daily(Dd[sym], sym, sig)[0]
        L.append(dict(fam=fam, sym=sym, param=param, tipo="daily", ret=r, sig=sig))

    for sym in B.INDICI + ["XAUUSD", "XAGUSD"]:
        for soglia, usc, tr in itertools.product((5, 10, 15, 20, 25), (3, 5, 10), (100, 200)):
            add_daily("RSI2", sym, f"RSI2<{soglia}, uscita>SMA{usc}, filtro SMA{tr}",
                      B.sig_rsi2(Dd[sym], soglia, tr, usc))
    for sym in ("XAUUSD", "XAGUSD", "WTICO", "BTCUSD"):
        for a, b in ((20, 10), (40, 20), (55, 20), (100, 50)):
            add_daily("TREND", sym, f"Donchian {a}/{b}", B.sig_donchian(Dd[sym], a, b, True))
    for sym in B.TUTTI:
        for n in (63, 126, 252):
            add_daily("MOM", sym, f"Momentum {n}g", B.sig_tsmom(Dd[sym], n, True))
    print("libreria daily:", len(L), flush=True)

    for sym in ("NAS100", "SPX500"):
        m5 = B.carica_5m(data, sym, "America/New_York")
        sma = {n: (D[sym].close > D[sym].close.rolling(n).mean()).shift(1) for n in (50, 200)}
        for minuti, tgt in itertools.product((15, 30, 45, 60), (None, 1.0, 1.5, 2.0)):
            tl = B.trades_orb(m5, D[sym], "09:30", minuti, "16:00", tgt)
            for filtro in (None, 50, 200):
                if filtro:
                    ok = sma[filtro]
                    tlf = [t for t in tl if t[0] in ok.index and ok.get(t[0]) is not None
                           and not pd.isna(ok.get(t[0])) and (t[1] == 1) == bool(ok.get(t[0]))]
                else:
                    tlf = tl
                r = B.simula_intraday(tlf, D[sym], sym)[0].reindex(D[sym].index).fillna(0)
                r = r[r.index >= "2023-01-03"]
                nome = f"ORB {minuti}m" + (f", TP {tgt:g}R" if tgt else ", uscita 16:00") + \
                       (f", solo nella direzione della SMA{filtro}" if filtro else "")
                L.append(dict(fam="ORB", sym=sym, param=nome, tipo="orb", ret=r, trades=tlf))
        print("libreria ORB", sym, flush=True)
    return D, Dd, L


# ----------------------------------------------------------------------------- selezione
FISSI = {"RSI2": "RSI2<10, uscita>SMA5, filtro SMA200", "ORB": "ORB 30m, uscita 16:00",
         "TREND": "Donchian 55/20", "MOM": "Momentum 252g"}


def seleziona(L, fino_a, da=None, fissi=False):
    """Sceglie usando solo i rendimenti nell'intervallo [da, fino_a). Ritorna {fam: {"k":..., "scelte":[item...]}}.
    fissi=True: i parametri restano quelli "da manuale", si scelgono solo strumenti, famiglie e rischio."""
    out = {}
    for fam in FAM:
        scelte = []
        for sym in sorted({x["sym"] for x in L if x["fam"] == fam}):
            best, bs = None, -9
            for x in L:
                if x["fam"] != fam or x["sym"] != sym or (fissi and x["param"] != FISSI[fam]):
                    continue
                a = da or INIZIO_TRAIN[x["tipo"]]
                r = x["ret"][(x["ret"].index >= a) & (x["ret"].index < fino_a)]
                s = sharpe(r)
                if s > bs:
                    best, bs = x, s
            if best is not None and bs > SOGLIA:
                scelte.append((best, bs))
        if not scelte:
            continue
        a = da or INIZIO_TRAIN[scelte[0][0]["tipo"]]
        rf = pd.concat([x["ret"] for x, _ in scelte], axis=1, sort=True).fillna(0).mean(axis=1)
        rf = rf[(rf.index >= a) & (rf.index < fino_a)]
        sf = sharpe(rf)
        if sf > SOGLIA:
            k = 0.15 / (rf.std() * np.sqrt(252))
            out[fam] = {"k": k, "sharpe": sf, "scelte": scelte}
    return out


def intenti_periodo(fam, sym, d, sig, rischio, a, b):
    """Intenti daily con ingresso in [a, b); posizione aperta a fine periodo chiusa all'apertura del giorno b."""
    o, c, atr, idx = d.open.values, d.close.values, d.atr.values, d.index
    sig = sig.reindex(idx).fillna(0).values
    out, pos, cur = [], 0, None
    t0, t1 = idx.searchsorted(a), idx.searchsorted(b)
    for t in range(max(t0, 1), min(t1, len(d))):
        if idx[t] > FINE:
            break
        target = int(sig[t - 1])
        if target != pos:
            if cur:
                cur.update(d_out=idx[t], px_out=o[t]); out.append(cur); cur = None
            if target != 0 and atr[t - 1] > 0:
                cur = dict(strat=fam, sym=sym, dir=target, d_in=idx[t], px_in=o[t], base=atr[t - 1],
                           tipo="D", k_in=1.0, k_out=1.0, rischio=rischio)
            pos = target
    if cur:
        if t1 < len(d) and idx[t1] <= FINE:
            cur.update(d_out=idx[t1], px_out=o[t1])
        else:
            last = min(t1, len(d)) - 1
            while idx[last] > FINE:
                last -= 1
            cur.update(d_out=idx[last] + pd.Timedelta(hours=23), px_out=c[last])
        out.append(cur)
    return out


def intenti_da_selezioni(Dd, selezioni, famiglie=None, peso=None):
    """selezioni: lista di (inizio, fine, sel). famiglie: sottoinsieme da usare. peso: moltiplicatore per famiglia."""
    out = []
    for a, b, sel in selezioni:
        for fam, info in sel.items():
            if famiglie and fam not in famiglie:
                continue
            n = len(info["scelte"])
            rischio = B.RISK * info["k"] / n * (peso or {}).get(fam, 1.0)
            for x, _ in info["scelte"]:
                if x["tipo"] == "daily":
                    out += intenti_periodo(fam, x["sym"], Dd[x["sym"]], x["sig"], rischio, a, b)
                else:
                    tl = [t for t in x["trades"] if a <= t[0] < b]
                    out += C.intenti_orb(fam, x["sym"], tl, rischio)
    return out


def curva_percentuale(selezioni):
    parti = []
    for a, b, sel in selezioni:
        tot = None
        for fam, info in sel.items():
            rf = pd.concat([x["ret"] for x, _ in info["scelte"]], axis=1, sort=True).fillna(0).mean(axis=1) * info["k"]
            tot = rf if tot is None else tot.add(rf, fill_value=0)
        if tot is not None:
            parti.append(tot[(tot.index >= a) & (tot.index < b) & (tot.index <= FINE)])
    return pd.concat(parti).sort_index()


# ----------------------------------------------------------------------------- main
LIV = {"prudente": 1, "medio": 2, "aggressivo": 4}
COMBO = {"solo RSI(2)": ["RSI2"], "RSI(2) + ORB": ["RSI2", "ORB"], "RSI(2) + ORB + Trend": ["RSI2", "ORB", "TREND"],
         "tutte le famiglie": None}
FRENO = {"senza freno": None, "freno: rischio dimezzato se -20% dal picco": (0.20, 0.5)}
PARTENZE = [pd.Timestamp("2023-12-11")] + list(pd.date_range("2024-02-01", "2025-12-01", freq="2MS"))


def esegui(D, intenti, mult, inizio=INIZIO, freno=None, capitale=50.0):
    C.INIZIO = inizio
    conto = C.Conto(D, "micro", mult, capitale)
    conto.freno = freno
    eq = conto.esegui(intenti)
    C.INIZIO = INIZIO
    return eq, conto.stat


def misura(eq, capitale=50.0):
    anni = max((eq.index[-1] - eq.index[0]).days / 365.25, 1e-9)
    return {"capitale_finale": round(eq.iloc[-1], 2),
            "rend_annuo_pct": round(((eq.iloc[-1] / capitale) ** (1 / anni) - 1) * 100, 1) if eq.iloc[-1] > 0 else -100.0,
            "max_dd_pct": round((eq / eq.cummax() - 1).min() * 100, 1), "sharpe": round(sharpe(eq.pct_change().fillna(0)), 2)}


def main(data, repo):
    D, Dd, L = libreria(data)
    print("varianti totali:", len(L), flush=True)
    confini = PERIODI + [FINE + pd.Timedelta(days=1)]
    metodi = {
        "walk-forward, parametri ottimizzati": [(confini[i], confini[i + 1], seleziona(L, confini[i])) for i in range(len(PERIODI))],
        "walk-forward, parametri fissi": [(confini[i], confini[i + 1], seleziona(L, confini[i], fissi=True)) for i in range(len(PERIODI))],
    }
    insample = [(INIZIO, confini[-1], seleziona(L, confini[-1], da=INIZIO))]

    for nome, sel in list(metodi.items()) + [("in-sample", insample)]:
        reg = [{"periodo": f"{a.date()} -> {(b - pd.Timedelta(days=1)).date()}", "famiglia": FAM[f], "strumento": x["sym"],
                "variante": x["param"], "sharpe_passato": round(s_, 2), "k_famiglia": round(i_["k"], 2)}
               for a, b, sl in sel for f, i_ in sl.items() for x, s_ in i_["scelte"]]
        pd.DataFrame(reg).to_csv(f"{repo}/risultati/ottimizzazione_scelte_{nome.replace(' ', '_').replace(',', '')}.csv", index=False)

    perc = {n: curva_percentuale(sel) for n, sel in list(metodi.items()) + [("in-sample", insample)]}
    perc_tab = {n: {"rend_tot_pct": round(((1 + r).prod() - 1) * 100, 1), "sharpe": round(sharpe(r), 2)} for n, r in perc.items()}

    # configurazione non ottimizzata dei report precedenti (RSI2 + ORB + Trend, parametri base, rischi sommati)
    _, V = C.costruisci(data)
    base = {s_: next(iter(v.values())) for s_, v in V.items()}
    prec = lambda: [x for s_ in ("S1", "S2", "S3") for x in base[s_](C.RISCHIO_BASE[s_])]

    righe = []
    configs = []
    for metodo, sel in metodi.items():
        for cn, fams in COMBO.items():
            for liv, m in LIV.items():
                for fn_, fr in FRENO.items():
                    configs.append((metodo, cn, liv, fn_, m, fr, lambda sel=sel, fams=fams: intenti_da_selezioni(Dd, sel, fams)))
    for liv, m in LIV.items():
        for fn_, fr in FRENO.items():
            configs.append(("nessuna ottimizzazione (config. precedente)", "RSI(2) + ORB + Trend", liv, fn_, m, fr, prec))
            configs.append(("in-sample (bara)", "tutte le famiglie", liv, fn_, m, fr, lambda: intenti_da_selezioni(Dd, insample)))
    curve = {}
    for metodo, cn, liv, fn_, m, fr, fn in configs:
        intenti = fn()
        eq, st = esegui(D, intenti, m, freno=fr)
        r = {"metodo": metodo, "combinazione": cn, "rischio": liv, "freno": fn_, **misura(eq),
             "trade": st["eseguiti"], "chiusure_forzate": st["chiusure_forzate"]}
        # robustezza: 13 date di partenza (ogni 2 mesi da dic-2023 a dic-2025), sempre fino al 10/12/2026
        cagr, dds, cf = [], [], 0
        for p in PARTENZE:
            e2, s2 = esegui(D, [dict(x) for x in intenti], m, inizio=p, freno=fr)
            mm = misura(e2)
            cagr.append(mm["rend_annuo_pct"]); dds.append(mm["max_dd_pct"]); cf += s2["chiusure_forzate"] > 0
        ultimo, _ = esegui(D, [dict(x) for x in intenti], m, inizio=pd.Timestamp("2025-12-11"), freno=fr)
        r.update({"partenze_rend_annuo_mediano": float(np.median(cagr)), "partenze_rend_annuo_peggiore": min(cagr),
                  "partenze_in_perdita": int(sum(c < 0 for c in cagr)), "partenze_dd_peggiore": min(dds),
                  "partenze_con_chiusura_forzata": int(cf),
                  "ultimo_anno_capitale_finale": round(ultimo.iloc[-1], 2),
                  "ultimo_anno_rend_pct": round((ultimo.iloc[-1] / 50 - 1) * 100, 1)})
        righe.append(r)
        curve[f"{metodo} | {cn} | {liv} | {fn_}"] = eq
        print("ok", metodo, cn, liv, fn_, flush=True)
    R = pd.DataFrame(righe)
    R.to_csv(f"{repo}/risultati/ottimizzazione_conto50.csv", index=False)
    pd.DataFrame(curve).to_csv(f"{repo}/risultati/ottimizzazione_curve.csv.gz")
    json.dump(perc_tab, open(f"{repo}/risultati/ottimizzazione_percentuale.json", "w"), indent=1, ensure_ascii=False)
    pd.set_option("display.width", 320, "display.max_rows", 300, "display.max_colwidth", 45)
    print(json.dumps(perc_tab, indent=1, ensure_ascii=False))
    print(R.sort_values("partenze_rend_annuo_mediano", ascending=False).to_string(index=False))


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2])
