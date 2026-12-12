"""Massimizzare il CAGR del conto da 50 EUR senza farlo saltare: altre varianti di dimensionamento.

Configurazione consigliata (RSI(2) + ORB, walk-forward parametri fissi). Varianti:
  A. scala del rischio standard (% fissa del conto) da 1x a 10x il livello prudente
  B. pesi diversi fra RSI(2) e ORB (a 4x)
  C. rischio fisso in euro "a gradini": ricalcolato solo quando il conto raddoppia o si dimezza
  D. volatilita' obiettivo: rischio scalato per (vol. obiettivo / vol. realizzata del conto negli ultimi 60 giorni)
  E. le martingale/anti-martingale migliori della tabella, per confronto
Ognuna: percorso dall'11/12/2023, 13 date di partenza, ultimo anno.
Poi un bootstrap a blocchi (5.000 scenari) dei rendimenti giornalieri del portafoglio (motore percentuale)
per stimare il CAGR atteso e il rischio di crollo a ogni livello di rischio costante.

Uso: python scripts/massimizza_cagr.py <cartella_dati> <cartella_repo>
"""
import json, os, sys
import numpy as np
import pandas as pd

sys.path.insert(0, os.path.dirname(__file__))
import anti_martingala as A  # noqa: E402
import martingala as M  # noqa: E402
import ottimizza as O  # noqa: E402

VARIANTI = []  # (gruppo, nome, moltiplicatore livello, regola, pesi per strategia)
for m in (1, 2, 3, 4, 5, 6, 8, 10):
    VARIANTI.append(("A. Scala del rischio standard", f"Standard {m}x", m, None, None))
for wr, wo in ((2, 1), (3, 1), (2, 0.5), (1, 0.5), (1, 1.5), (2, 1.5), (3, 1.5)):
    VARIANTI.append(("B. Pesi RSI(2) / ORB (a 4x)", f"RSI(2) {wr:g}x, ORB {wo:g}x", 4, None, {"RSI2": wr, "ORB": wo}))
for m in (2, 4, 6):
    VARIANTI.append(("C. Rischio fisso in € a gradini", f"Gradini {m}x (ricalcolo a ×2 / ×0,5)", m,
                     {"tipo": "gradini", "su": 2.0, "giu": 0.5}, None))
for ob, m in ((0.4, 2), (0.6, 4), (0.8, 4), (1.0, 4)):
    VARIANTI.append(("D. Volatilità obiettivo", f"Vol. obiettivo {int(ob * 100)}% (base {m}x, molt. 0,25–4)", m,
                     {"tipo": "volatilita", "obiettivo": ob, "n": 60, "min": 0.25, "max": 4.0}, None))
for k in ("morbida", "dalembert", "sul_conto"):
    VARIANTI.append(("E. Martingale (confronto)", f"{M.VARIANTI[k][0].split(':')[0]} 4x", 4, M.VARIANTI[k][1], None))

LEVE_BOOT = (1, 2, 3, 4, 5, 6, 8, 10, 12, 15)
N_BOOT, BLOCCO = 5000, 20


def con_pesi(intenti, pesi):
    if not pesi:
        return intenti
    return [{**x, "rischio": x["rischio"] * pesi.get(x["strat"], 1.0)} for x in intenti]


def bootstrap(r, rng):
    """Stationary block bootstrap: serie lunga quanto r, blocchi di lunghezza media BLOCCO."""
    n = len(r)
    idx = np.empty(n, dtype=int)
    i = rng.integers(n)
    for t in range(n):
        idx[t] = i
        i = rng.integers(n) if rng.random() < 1 / BLOCCO else (i + 1) % n
    return r[idx]


def main(data, repo):
    D, Dd, L = O.libreria(data)
    confini = O.PERIODI + [O.FINE + pd.Timedelta(days=1)]
    sel = [(confini[i], confini[i + 1], O.seleziona(L, confini[i], fissi=True)) for i in range(len(O.PERIODI))]
    base = O.intenti_da_selezioni(Dd, sel, ["RSI2", "ORB"])

    righe = []
    for gruppo, nome, m, anti, pesi in VARIANTI:
        it = con_pesi(base, pesi)
        eq, conto = A.esegui(D, it, m, anti)
        mm = O.misura(eq)
        cagr, dds, cf = [], [], 0
        for p in O.PARTENZE:
            e2, c2 = A.esegui(D, it, m, anti, inizio=p)
            m2 = O.misura(e2)
            cagr.append(m2["rend_annuo_pct"]); dds.append(m2["max_dd_pct"]); cf += c2.stat["chiusure_forzate"] > 0
        ult, _ = A.esegui(D, it, m, anti, inizio=pd.Timestamp("2025-12-11"))
        r = {"gruppo": gruppo, "variante": nome, **mm, "trade": conto.stat["eseguiti"],
             "saltati_minimo": conto.stat["saltati_minimo"], "saltati_margine": conto.stat["saltati_margine"],
             "chiusure_forzate": conto.stat["chiusure_forzate"],
             "rischio_effettivo_medio": round(float(np.mean(conto.rischio_eff)) * m, 2) if conto.rischio_eff else 0.0,
             "partenze_rend_annuo_mediano": float(np.median(cagr)), "partenze_rend_annuo_peggiore": min(cagr),
             "partenze_in_perdita": int(sum(c < 0 for c in cagr)), "partenze_dd_peggiore": min(dds),
             "partenze_con_chiusura_forzata": int(cf), "ultimo_anno_rend_pct": round((ult.iloc[-1] / 50 - 1) * 100, 1)}
        righe.append(r)
        print("ok", nome, r["capitale_finale"], r["rend_annuo_pct"], r["partenze_rend_annuo_mediano"],
              r["partenze_rend_annuo_peggiore"], r["partenze_dd_peggiore"], r["partenze_con_chiusura_forzata"], flush=True)
    R = pd.DataFrame(righe)
    R.to_csv(f"{repo}/risultati/massimizza_cagr.csv", index=False)

    # bootstrap del motore percentuale (RSI(2) + ORB, stesse scelte walk-forward), leva costante
    sel2 = [(a, b, {f: i for f, i in s.items() if f in ("RSI2", "ORB")}) for a, b, s in sel]
    rp = O.curva_percentuale(sel2)
    rp = rp[(rp.index >= O.INIZIO) & (rp.index <= O.FINE)].values
    rng = np.random.default_rng(7)
    campioni = [bootstrap(rp, rng) for _ in range(N_BOOT)]
    anni = len(rp) / 252
    boot = []
    for lv in LEVE_BOOT:
        cg, dd = [], []
        for c in campioni:
            eq = np.cumprod(np.maximum(1 + lv * c, 0.0))
            cg.append(eq[-1] ** (1 / anni) - 1 if eq[-1] > 0 else -1.0)
            dd.append((eq / np.maximum.accumulate(eq) - 1).min())
        cg, dd = np.array(cg), np.array(dd)
        boot.append({"leva_x_prudente": lv, "cagr_reale_pct": round(float((np.prod(1 + lv * rp) ** (1 / anni) - 1) * 100), 1),
                     "cagr_mediano_pct": round(float(np.median(cg) * 100), 1),
                     "cagr_medio_pct": round(float(np.mean(cg) * 100), 1),
                     "cagr_5pct_peggiore_pct": round(float(np.percentile(cg, 5) * 100), 1),
                     "prob_perdita_pct": round(float((cg < 0).mean() * 100), 1),
                     "prob_calo_oltre_50_pct": round(float((dd < -0.5).mean() * 100), 1),
                     "prob_calo_oltre_80_pct": round(float((dd < -0.8).mean() * 100), 1)})
        print(boot[-1], flush=True)
    vol = float(np.std(rp) * np.sqrt(252)); mu = float(np.mean(rp) * 252)
    info = {"vol_annua_1x_pct": round(vol * 100, 1), "rend_medio_annuo_1x_pct": round(mu * 100, 1),
            "leva_kelly_teorica": round(mu / vol ** 2, 1), "bootstrap": boot}
    json.dump(info, open(f"{repo}/risultati/massimizza_cagr_bootstrap.json", "w"), indent=1, ensure_ascii=False)
    pd.set_option("display.width", 300, "display.max_rows", 100)
    print(R.to_string(index=False))
    print({k: v for k, v in info.items() if k != "bootstrap"})


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2])
