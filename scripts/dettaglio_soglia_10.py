"""Test dettagliato: conto da 50 EUR con la regola normale (RSI(2) + ORB, livello 4x); quando il conto arriva a 100 EUR
si passa a un "capitale di rischio" del 10%, in tre letture:
  - 10% del conto: ogni trade rischia il 10% del conto del momento (stop per l'ORB, 1 ATR per RSI(2))
  - 10 EUR fissi: ogni trade rischia il 10% dei 100 EUR della soglia, cioe' sempre la stessa cifra in euro
  - 10% di margine: ogni posizione impegna come margine il 10% del conto del momento
Per ogni lettura: curva del conto dall'11/12/2023, eventi di chiusura forzata, e il dettaglio di ognuna delle 13 date
di partenza e dell'ultimo anno.

Uso: python scripts/dettaglio_soglia_10.py <cartella_dati> <cartella_repo>
"""
import os, sys
from multiprocessing import Pool
import numpy as np
import pandas as pd

sys.path.insert(0, os.path.dirname(__file__))
import anti_martingala as A  # noqa: E402
import ottimizza as O  # noqa: E402

CAP, MULT, SOGLIA = 50.0, 4, 2
VARIANTI = {"Normale 4x (nessun cambio)": None,
            "10% del conto da 100 €": {"tipo": "soglia", "soglia": SOGLIA, "pct": 0.10, "modo": "conto"},
            "10 € fissi a trade da 100 €": {"tipo": "soglia", "soglia": SOGLIA, "pct": 0.10, "modo": "fisso"},
            "10% del conto come margine da 100 €": {"tipo": "soglia", "soglia": SOGLIA, "pct": 0.10, "modo": "margine"},
            # sensibilita': altre percentuali di margine e margine fin dall'inizio
            "5% del conto come margine da 100 €": {"tipo": "soglia", "soglia": SOGLIA, "pct": 0.05, "modo": "margine"},
            "15% del conto come margine da 100 €": {"tipo": "soglia", "soglia": SOGLIA, "pct": 0.15, "modo": "margine"},
            "20% del conto come margine da 100 €": {"tipo": "soglia", "soglia": SOGLIA, "pct": 0.20, "modo": "margine"},
            "10% del conto come margine fin dall'inizio": {"tipo": "soglia", "soglia": 0, "pct": 0.10, "modo": "margine"}}
PARTENZE = O.PARTENZE + [pd.Timestamp("2025-12-11")]
G = {}


def gira(job):
    nome, inizio = job
    eq, c = A.esegui(G["D"], G["intenti"], MULT, VARIANTI[nome], inizio=inizio)
    tr = pd.DataFrame(c.trades)
    fz = sorted(tr[tr.motivo == "chiusura forzata ESMA"].uscita.unique()) if len(tr) else []
    eventi = []
    for g in fz:
        i = eq.index.get_loc(g)
        prima = eq.iloc[i - 1] if i > 0 else CAP
        eventi.append({"variante": nome, "data": pd.Timestamp(g).date().isoformat(), "conto_prima": round(float(prima), 2),
                       "conto_dopo": round(float(eq.iloc[i]), 2), "perdita_pct": round(float((eq.iloc[i] / prima - 1) * 100), 1)})
    ds = c.data_soglia
    dopo = eq[eq.index >= ds] if ds is not None else eq.iloc[0:0]
    rp = pd.DataFrame(c.rischio_pct, columns=["g", "strat", "pct"])
    rp_d = rp[rp.g >= ds] if ds is not None else rp.iloc[0:0]
    tr_d = tr[tr.entrata >= ds] if (ds is not None and len(tr)) else tr.iloc[0:0]
    anni = max((eq.index[-1] - eq.index[0]).days / 365.25, 1e-9)
    riga = {"variante": nome, "partenza": inizio.date().isoformat(),
            "soglia_raggiunta_il": ds.date().isoformat() if ds is not None else "",
            "giorni_per_arrivare_a_100": (ds - eq.index[0]).days if ds is not None else None,
            "massimo": round(float(eq.max()), 2), "massimo_il": eq.idxmax().date().isoformat(),
            "minimo_dopo_soglia": round(float(dopo.min()), 2) if len(dopo) else None,
            "finale": round(float(eq.iloc[-1]), 2),
            "cagr_pct": round(((eq.iloc[-1] / CAP) ** (1 / anni) - 1) * 100, 1) if eq.iloc[-1] > 0 else -100.0,
            "calo_max_pct": round(float((eq / eq.cummax() - 1).min() * 100), 1),
            "chiusure_forzate": len(fz), "prima_chiusura_forzata": eventi[0]["data"] if eventi else "",
            "giorni_da_soglia_a_chiusura_forzata": (pd.Timestamp(eventi[0]["data"]) - ds).days if (eventi and ds is not None) else None,
            "trade_dopo_soglia": len(tr_d), "vincenti_dopo_soglia_pct": round(float((tr_d.pnl > 0).mean() * 100), 1) if len(tr_d) else None,
            "rischio_rsi2_dopo_pct": round(float(rp_d[rp_d.strat == "RSI2"].pct.mean() * 100), 2) if (rp_d.strat == "RSI2").any() else None,
            "rischio_orb_dopo_pct": round(float(rp_d[rp_d.strat == "ORB"].pct.mean() * 100), 2) if (rp_d.strat == "ORB").any() else None,
            "rischio_max_dopo_pct": round(float(rp_d.pct.max() * 100), 1) if len(rp_d) else None,
            "trade_jp225": int((tr.sym == "JP225").sum()) if len(tr) else 0,
            "pnl_jp225": round(float(tr[tr.sym == "JP225"].pnl.sum()), 2) if len(tr) else 0.0,
            "saltati_per_margine": c.stat["saltati_margine"], "saltati_per_lotto_minimo": c.stat["saltati_minimo"]}
    return riga, eventi, (eq if inizio == O.INIZIO else None)


def main(data, repo):
    D, Dd, L = O.libreria(data)
    confini = O.PERIODI + [O.FINE + pd.Timedelta(days=1)]
    sel = [(confini[i], confini[i + 1], O.seleziona(L, confini[i], fissi=True)) for i in range(len(O.PERIODI))]
    G["D"], G["intenti"] = D, O.intenti_da_selezioni(Dd, sel, ["RSI2", "ORB"])
    jobs = [(n, p) for n in VARIANTI for p in PARTENZE]
    righe, eventi, curve = [], [], {}
    with Pool(4) as pool:
        for (riga, ev, eq), (n, p) in zip(pool.imap(gira, jobs), jobs):
            righe.append(riga)
            if eq is not None:
                eventi += ev
                curve[n] = eq
            print("ok", n, p.date(), riga["soglia_raggiunta_il"], riga["massimo"], riga["finale"], riga["chiusure_forzate"], flush=True)
    pd.DataFrame(righe).to_csv(f"{repo}/risultati/dettaglio_soglia_10_partenze.csv", index=False)
    pd.DataFrame(eventi).to_csv(f"{repo}/risultati/dettaglio_soglia_10_chiusure_forzate.csv", index=False)
    pd.DataFrame(curve).round(2).to_csv(f"{repo}/risultati/dettaglio_soglia_10_curve.csv")
    print("FINE_DETTAGLIO", flush=True)


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2])
