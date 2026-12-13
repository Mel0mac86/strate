"""La percentuale di rischio deve salire (o scendere) quando il conto cresce?

Configurazione CAGR massimo: RSI(2) + ORB, walk-forward con parametri fissi. Il livello di rischio (in multipli del
livello prudente) cambia a scalini quando il conto supera 2x, 4x o 8x il capitale iniziale (100, 200, 400 EUR) e
torna indietro se il conto scende sotto la soglia.
  - crescente: si parte da un livello e si sale quando il conto cresce
  - decrescente: si parte alti quando il conto e' piccolo e si scende quando cresce
  - riferimento: livello costante 3x, 4x, 5x, 6x
Ognuna: percorso dall'11/12/2023, 13 date di partenza (ognuna da 50 EUR), ultimo anno; poi un bootstrap a blocchi
(5.000 scenari) del motore percentuale con la stessa regola applicata al conto simulato.

Uso: python scripts/rischio_crescente.py <cartella_dati> <cartella_repo>
"""
import json, os, sys
from multiprocessing import Pool
import numpy as np
import pandas as pd

sys.path.insert(0, os.path.dirname(__file__))
import anti_martingala as A  # noqa: E402
import massimizza_cagr as MC  # noqa: E402
import ottimizza as O  # noqa: E402

# (gruppo, scalini [(multiplo del capitale iniziale, livello)])
VARIANTI = [("Riferimento: livello costante", [(0, m)]) for m in (3, 4, 5, 6)] + [
    ("Rischio crescente", [(0, 4), (2, 5), (4, 6)]),
    ("Rischio crescente", [(0, 4), (2, 6), (4, 8)]),
    ("Rischio crescente", [(0, 3), (2, 4), (4, 5), (8, 6)]),
    ("Rischio crescente", [(0, 2), (2, 4), (4, 6)]),
    ("Rischio decrescente", [(0, 6), (2, 5), (4, 4)]),
    ("Rischio decrescente", [(0, 6), (2, 4), (4, 3)]),
    ("Rischio decrescente", [(0, 8), (2, 6), (4, 4)]),
    ("Rischio decrescente", [(0, 5), (2, 4), (4, 3), (8, 2)]),
]
CAP = 50.0
G = {}


def nome(scalini):
    if len(scalini) == 1:
        return f"Costante {scalini[0][1]}x"
    return " → ".join(f"{l}x" if s == 0 else f"{l}x da {int(s * CAP)} €" for s, l in scalini)


def regola(scalini):
    m = scalini[0][1]
    anti = None if len(scalini) == 1 else {"tipo": "conto", "scalini": [(s, l / m) for s, l in scalini]}
    return m, anti


def gira(v):
    gruppo, sc = v
    m, anti = regola(sc)
    D, it = G["D"], G["intenti"]
    eq, conto = A.esegui(D, it, m, anti)
    mm = O.misura(eq)
    cagr, dds, cf = [], [], 0
    for p in O.PARTENZE:
        e2, c2 = A.esegui(D, it, m, anti, inizio=p)
        m2 = O.misura(e2)
        cagr.append(m2["rend_annuo_pct"]); dds.append(m2["max_dd_pct"]); cf += c2.stat["chiusure_forzate"] > 0
    ult, _ = A.esegui(D, it, m, anti, inizio=pd.Timestamp("2025-12-11"))
    return {"gruppo": gruppo, "variante": nome(sc), **mm, "trade": conto.stat["eseguiti"],
            "chiusure_forzate": conto.stat["chiusure_forzate"],
            "rischio_effettivo_medio": round(float(np.mean(conto.rischio_eff)) * m, 2),
            "livello_medio_richiesto": round(float(np.mean(conto.molt_usati)) * m, 2),
            "partenze_rend_annuo_mediano": float(np.median(cagr)), "partenze_rend_annuo_peggiore": min(cagr),
            "partenze_in_perdita": int(sum(x < 0 for x in cagr)), "partenze_dd_peggiore": min(dds),
            "partenze_con_chiusura_forzata": int(cf), "ultimo_anno_rend_pct": round((ult.iloc[-1] / CAP - 1) * 100, 1)}


def bootstrap(rp, n_boot=MC.N_BOOT, seed=7):
    rng = np.random.default_rng(seed)
    X = np.array([MC.bootstrap(rp, rng) for _ in range(n_boot)])
    anni = X.shape[1] / 252
    out = []
    for gruppo, sc in VARIANTI:
        soglie = np.array([s for s, _ in sc]); livelli = np.array([l for _, l in sc], dtype=float)
        eq, picco, dd = np.ones(n_boot), np.ones(n_boot), np.zeros(n_boot)
        for t in range(X.shape[1]):
            lv = livelli[np.searchsorted(soglie, eq, side="right") - 1]
            eq = eq * np.maximum(1 + lv * X[:, t], 0.0)
            picco = np.maximum(picco, eq)
            dd = np.minimum(dd, eq / picco - 1)
        cg = np.where(eq > 0, eq ** (1 / anni) - 1, -1.0)
        out.append({"variante": nome(sc), "cagr_mediano_pct": round(float(np.median(cg) * 100), 1),
                    "cagr_5pct_peggiore_pct": round(float(np.percentile(cg, 5) * 100), 1),
                    "prob_perdita_pct": round(float((cg < 0).mean() * 100), 1),
                    "prob_calo_oltre_50_pct": round(float((dd < -0.5).mean() * 100), 1),
                    "prob_calo_oltre_80_pct": round(float((dd < -0.8).mean() * 100), 1)})
        print(out[-1], flush=True)
    return out


def main(data, repo):
    D, Dd, L = O.libreria(data)
    confini = O.PERIODI + [O.FINE + pd.Timedelta(days=1)]
    sel = [(confini[i], confini[i + 1], O.seleziona(L, confini[i], fissi=True)) for i in range(len(O.PERIODI))]
    G["D"], G["intenti"] = D, O.intenti_da_selezioni(Dd, sel, ["RSI2", "ORB"])

    righe = []
    with Pool(4) as pool:
        for r in pool.imap(gira, VARIANTI):
            righe.append(r)
            print("ok", r["variante"], r["capitale_finale"], r["rend_annuo_pct"], r["partenze_rend_annuo_mediano"],
                  r["partenze_rend_annuo_peggiore"], r["partenze_dd_peggiore"], r["partenze_con_chiusura_forzata"], flush=True)
    R = pd.DataFrame(righe)
    R.to_csv(f"{repo}/risultati/rischio_crescente.csv", index=False)

    sel2 = [(a, b, {f: i for f, i in s.items() if f in ("RSI2", "ORB")}) for a, b, s in sel]
    rp = O.curva_percentuale(sel2)
    rp = rp[(rp.index >= O.INIZIO) & (rp.index <= O.FINE)].values
    json.dump(bootstrap(rp), open(f"{repo}/risultati/rischio_crescente_bootstrap.json", "w"), indent=1, ensure_ascii=False)
    pd.set_option("display.width", 300, "display.max_rows", 100)
    print(R.to_string(index=False))
    print("FINE_CRESCENTE", flush=True)


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2])
