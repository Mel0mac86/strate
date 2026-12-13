"""Unire piu' strategie migliora il CAGR? Tutte le 15 combinazioni delle 4 famiglie (RSI(2), ORB, Trend, Momentum),
walk-forward con parametri fissi (come la configurazione consigliata), ognuna a 6 livelli di rischio.

Per ogni combinazione e livello: conto da 50 EUR dall'11/12/2023, 13 date di partenza, ultimo anno.
Per ogni combinazione: anche il motore percentuale (senza lotti minimi ne' margine) -> volatilita', Sharpe e
leva di Kelly, per vedere quanto la diversificazione abbassa la volatilita' e alza il rischio sopportabile.
Ogni famiglia, a livello 1x, ha il rischio che le dava volatilita' 15% sui dati passati: le famiglie si sommano.

Uso: python scripts/combinazioni.py <cartella_dati> <cartella_repo>
"""
import itertools, os, sys
from multiprocessing import Pool
import numpy as np
import pandas as pd

sys.path.insert(0, os.path.dirname(__file__))
import anti_martingala as A  # noqa: E402
import ottimizza as O  # noqa: E402

FAMIGLIE = ["RSI2", "ORB", "TREND", "MOM"]
NOMI = {"RSI2": "RSI(2)", "ORB": "ORB", "TREND": "Trend", "MOM": "Momentum"}
LIVELLI = (1, 2, 3, 4, 5, 6)
COMBINAZIONI = [c for n in range(1, 5) for c in itertools.combinations(FAMIGLIE, n)]
G = {}


def nome(c):
    return " + ".join(NOMI[f] for f in c)


def gira(job):
    c, m = job
    D, it = G["D"], G["intenti"][c]
    eq, conto = A.esegui(D, it, m, None)
    mm = O.misura(eq)
    cagr, dds, cf = [], [], 0
    for p in O.PARTENZE:
        e2, c2 = A.esegui(D, it, m, None, inizio=p)
        m2 = O.misura(e2)
        cagr.append(m2["rend_annuo_pct"]); dds.append(m2["max_dd_pct"]); cf += c2.stat["chiusure_forzate"] > 0
    ult, _ = A.esegui(D, it, m, None, inizio=pd.Timestamp("2025-12-11"))
    return {"combinazione": nome(c), "n_famiglie": len(c), "livello": m, **mm, "trade": conto.stat["eseguiti"],
            "chiusure_forzate": conto.stat["chiusure_forzate"],
            "rischio_effettivo_medio": round(float(np.mean(conto.rischio_eff)) * m, 2) if conto.rischio_eff else 0.0,
            "partenze_rend_annuo_mediano": float(np.median(cagr)), "partenze_rend_annuo_peggiore": min(cagr),
            "partenze_in_perdita": int(sum(x < 0 for x in cagr)), "partenze_dd_peggiore": min(dds),
            "partenze_con_chiusura_forzata": int(cf), "ultimo_anno_rend_pct": round((ult.iloc[-1] / 50 - 1) * 100, 1)}


def main(data, repo):
    D, Dd, L = O.libreria(data)
    confini = O.PERIODI + [O.FINE + pd.Timedelta(days=1)]
    sel = [(confini[i], confini[i + 1], O.seleziona(L, confini[i], fissi=True)) for i in range(len(O.PERIODI))]
    G["D"] = D
    G["intenti"] = {c: O.intenti_da_selezioni(Dd, sel, list(c)) for c in COMBINAZIONI}

    # motore percentuale: rendimenti giornalieri della combinazione a livello 1x
    perc = []
    for c in COMBINAZIONI:
        s2 = [(a, b, {f: i for f, i in s.items() if f in c}) for a, b, s in sel]
        r = O.curva_percentuale(s2)
        r = r[(r.index >= O.INIZIO) & (r.index <= O.FINE)]
        vol, mu = float(r.std() * np.sqrt(252)), float(r.mean() * 252)
        perc.append({"combinazione": nome(c), "n_famiglie": len(c), "vol_annua_1x_pct": round(vol * 100, 1),
                     "rend_medio_annuo_1x_pct": round(mu * 100, 1), "sharpe": round(O.sharpe(r), 2),
                     "leva_kelly": round(mu / vol ** 2, 1) if vol > 0 else 0.0,
                     "cagr_teorico_a_kelly_pct": round((np.exp(mu ** 2 / vol ** 2 / 2) - 1) * 100, 1) if vol > 0 else 0.0,
                     "semestri_attivi": int(sum(1 for _, _, s in s2 if s))})
    P = pd.DataFrame(perc)
    P.to_csv(f"{repo}/risultati/combinazioni_percentuale.csv", index=False)
    print(P.to_string(index=False), flush=True)

    jobs = [(c, m) for c in COMBINAZIONI for m in LIVELLI]
    righe = []
    with Pool(4) as pool:
        for r in pool.imap_unordered(gira, jobs):
            righe.append(r)
            print("ok", r["combinazione"], r["livello"], r["capitale_finale"], r["partenze_rend_annuo_mediano"],
                  r["partenze_rend_annuo_peggiore"], r["partenze_con_chiusura_forzata"], flush=True)
    R = pd.DataFrame(righe)
    ordine = {nome(c): i for i, c in enumerate(COMBINAZIONI)}
    R = R.sort_values(["combinazione", "livello"], key=lambda s: s.map(ordine) if s.name == "combinazione" else s)
    R.to_csv(f"{repo}/risultati/combinazioni.csv", index=False)
    pd.set_option("display.width", 300, "display.max_rows", 200)
    print(R.to_string(index=False))
    print("FINE_COMBINAZIONI", flush=True)


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2])
