"""Martingala e ordine dei trade: Monte Carlo sui trade reali dell'ORB Nasdaq 30 minuti (costi inclusi).

Il backtest mostra UNA sola sequenza di trade. La martingala dipende moltissimo dall'ordine (le serie di perdite),
quindi qui i trade reali dell'11/12/2023-10/12/2026 vengono rimescolati 5.000 volte: stessi trade, stesso
guadagno medio, ordine casuale. Per ogni regola si guarda quanto spesso il conto subisce cali gravi.
Rischio in % del conto per trade (come nel conto da 50 EUR al livello indicato), con il limite di leva ESMA 1:20:
la posizione non puo' superare 20 volte il conto, quindi il rischio massimo di un trade e' 20 * distanza stop / prezzo.

Uso: python scripts/martingala_montecarlo.py <cartella_dati> <cartella_repo>
"""
import json, os, sys
import numpy as np
import pandas as pd

sys.path.insert(0, os.path.dirname(__file__))
import backtest as B  # noqa: E402
from costs import costo_lato  # noqa: E402

N_SIM = 5000
RISCHIO = {"prudente": 0.008, "medio": 0.016, "aggressivo": 0.032}  # = RISCHIO_BASE S2 x 1/2/4
REGOLE = {
    "standard": dict(tipo="fisso"),
    "classica": dict(tipo="molt", f=2.0, max=8.0),
    "illimitata": dict(tipo="molt", f=2.0, max=1e9),
    "morbida": dict(tipo="molt", f=1.5, max=3.0),
    "dalembert": dict(tipo="add", passo=0.5, max=3.0),
}


def trade_orb(data):
    d1 = B.carica_daily(data, "NAS100")
    m5 = B.carica_5m(data, "NAS100", "America/New_York")
    tl = B.trades_orb(m5, d1, "09:30", 30, "16:00")
    ini, fine = pd.Timestamp(B.PERIODO[0]), pd.Timestamp(B.PERIODO[1])
    R, cap = [], []
    for g, dirn, ent, stop_hit, uscita, _, dist, _ in tl:
        if not (ini <= g <= fine) or dist <= 0:
            continue
        k = costo_lato("NAS100", ent) * (1.5 + (1.5 if stop_hit else 1.0))
        R.append((dirn * (uscita - ent) - k) / dist)   # risultato in multipli del rischio (R)
        cap.append(20 * dist / ent)                      # rischio massimo con leva 1:20
    return np.array(R), np.array(cap)


def simula(R, cap, rischio, regola):
    eq, picco, dd, m = 1.0, 1.0, 0.0, 1.0
    for r, c in zip(R, cap):
        f = min(rischio * m, c)
        eq *= max(1 + f * r, 0.0)
        picco = max(picco, eq)
        dd = min(dd, eq / picco - 1)
        if eq <= 0:
            return 0.0, -1.0
        vinto = r > 0
        if regola["tipo"] == "molt":
            m = 1.0 if vinto else min(m * regola["f"], regola["max"])
        elif regola["tipo"] == "add":
            m = max(1.0, m - regola["passo"]) if vinto else min(m + regola["passo"], regola["max"])
    return eq, dd


def serie_perdite(R):
    mx = cur = 0
    for r in R:
        cur = cur + 1 if r <= 0 else 0
        mx = max(mx, cur)
    return mx


def main(data, repo):
    R, cap = trade_orb(data)
    rng = np.random.default_rng(42)
    perm = [rng.permutation(len(R)) for _ in range(N_SIM)]
    out = {"trade": int(len(R)), "win_rate_pct": round(float((R > 0).mean() * 100), 1),
           "R_medio": round(float(R.mean()), 3), "serie_perdite_max_reale": serie_perdite(R),
           "serie_perdite_max_mediana_rimescolati": float(np.median([serie_perdite(R[p]) for p in perm[:1000]])),
           "risultati": []}
    for liv, rs in RISCHIO.items():
        for nome, reg in REGOLE.items():
            eq0, dd0 = simula(R, cap, rs, reg)
            sims = np.array([simula(R[p], cap[p], rs, reg) for p in perm])
            eq, dd = sims[:, 0], sims[:, 1]
            out["risultati"].append({
                "rischio": liv, "regola": nome,
                "reale_multiplo_finale": round(float(eq0), 2), "reale_calo_max_pct": round(float(dd0 * 100), 1),
                "mc_multiplo_mediano": round(float(np.median(eq)), 2),
                "mc_multiplo_5pct": round(float(np.percentile(eq, 5)), 2),
                "mc_prob_in_perdita_pct": round(float((eq < 1).mean() * 100), 1),
                "mc_calo_mediano_pct": round(float(np.median(dd) * 100), 1),
                "mc_prob_calo_oltre_50_pct": round(float((dd < -0.5).mean() * 100), 1),
                "mc_prob_calo_oltre_80_pct": round(float((dd < -0.8).mean() * 100), 1),
                "percentile_reale_fra_rimescolati": round(float((eq < eq0).mean() * 100), 1)})
            print(out["risultati"][-1], flush=True)
    json.dump(out, open(f"{repo}/risultati/martingala_montecarlo.json", "w"), indent=1, ensure_ascii=False)
    print({k: v for k, v in out.items() if k != "risultati"})


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2])
