"""Variante: regola normale (RSI(2) + ORB, livello 4x) finche' il conto non arriva a una soglia del capitale iniziale;
da li' in poi ogni trade rischia una percentuale fissa (10%, per confronto anche 5% e 2%).
  - "del conto": la percentuale e' calcolata sul conto del momento (continua a comporre)
  - "in euro": la percentuale e' calcolata sul conto al momento della soglia e poi resta fissa in euro
Il rischio di un trade e' la perdita se il prezzo va allo stop (ORB) o si muove di 1 ATR contro (RSI(2)).
Il margine ESMA limita comunque la dimensione delle posizioni. La soglia, una volta raggiunta, resta valida.
Ognuna: percorso dall'11/12/2023, 13 date di partenza (ognuna da 50 EUR), ultimo anno.

Uso: python scripts/soglia_rischio_fisso.py <cartella_dati> <cartella_repo>
"""
import os, sys
from multiprocessing import Pool
import numpy as np
import pandas as pd

sys.path.insert(0, os.path.dirname(__file__))
import anti_martingala as A  # noqa: E402
import ottimizza as O  # noqa: E402

CAP, MULT = 50.0, 4
# (gruppo, soglia in multipli del capitale iniziale o None, percentuale, modo)
VARIANTI = [("Riferimento", None, None, None),
            ("A. 10% del conto dopo la soglia", 0, 0.10, "conto")] + \
    [("A. 10% del conto dopo la soglia", s, 0.10, "conto") for s in (2, 3, 5, 10)] + \
    [("B. 10% in euro fisso dopo la soglia", s, 0.10, "fisso") for s in (2, 3, 5, 10)] + \
    [("C. Percentuali più basse (confronto)", s, p, "conto") for p in (0.05, 0.02) for s in (2, 5)]
G = {}


def nome(s, p, modo):
    if s is None:
        return "Standard 4x (nessuna soglia)"
    q = f"{int(round(p * 100))}%"
    if s == 0:
        return f"{q} del conto fin dall'inizio"
    if modo == "conto":
        return f"4x, poi {q} del conto da {int(s * CAP)} €"
    return f"4x, poi {q} di {int(s * CAP)} € = {num_eur(p * s * CAP)} fissi a trade"


def num_eur(x):
    return f"{x:.2f}".replace(".", ",") + " €"


def anti_di(s, p, modo):
    return None if s is None else {"tipo": "soglia", "soglia": s, "pct": p, "modo": modo}


def gira(v):
    gruppo, s, p, modo = v
    anti = anti_di(s, p, modo)
    D, it = G["D"], G["intenti"]
    eq, conto = A.esegui(D, it, MULT, anti)
    mm = O.misura(eq)
    cagr, dds, cf, sogl = [], [], 0, 0
    for st in O.PARTENZE:
        e2, c2 = A.esegui(D, it, MULT, anti, inizio=st)
        m2 = O.misura(e2)
        cagr.append(m2["rend_annuo_pct"]); dds.append(m2["max_dd_pct"]); cf += c2.stat["chiusure_forzate"] > 0
        sogl += c2.data_soglia is not None
    ult, cu = A.esegui(D, it, MULT, anti, inizio=pd.Timestamp("2025-12-11"))
    rp = pd.DataFrame(conto.rischio_pct, columns=["g", "strat", "pct"])
    dopo = rp[rp.g >= conto.data_soglia] if conto.data_soglia is not None else rp.iloc[0:0]
    prima = rp[rp.g < conto.data_soglia] if conto.data_soglia is not None else rp
    eq_dopo = eq[eq.index >= conto.data_soglia] if conto.data_soglia is not None else eq.iloc[0:0]
    med = lambda x, st: round(float(x[x.strat == st].pct.mean() * 100), 2) if (x.strat == st).any() else None
    return {"gruppo": gruppo, "variante": nome(s, p, modo), **mm, "trade": conto.stat["eseguiti"],
            "chiusure_forzate": conto.stat["chiusure_forzate"], "saltati_margine": conto.stat["saltati_margine"],
            "data_soglia": conto.data_soglia.date().isoformat() if conto.data_soglia is not None else "",
            "conto_alla_soglia": round(float(conto._soglia), 2) if conto._soglia is not None else None,
            "calo_max_dopo_soglia_pct": round(float((eq_dopo / eq_dopo.cummax() - 1).min() * 100), 1) if len(eq_dopo) else None,
            "rischio_rsi2_prima_pct": med(prima, "RSI2"), "rischio_orb_prima_pct": med(prima, "ORB"),
            "rischio_rsi2_dopo_pct": med(dopo, "RSI2"), "rischio_orb_dopo_pct": med(dopo, "ORB"),
            "partenze_rend_annuo_mediano": float(np.median(cagr)), "partenze_rend_annuo_peggiore": min(cagr),
            "partenze_in_perdita": int(sum(x < 0 for x in cagr)), "partenze_dd_peggiore": min(dds),
            "partenze_con_chiusura_forzata": int(cf), "partenze_che_raggiungono_la_soglia": int(sogl),
            "ultimo_anno_rend_pct": round((ult.iloc[-1] / CAP - 1) * 100, 1),
            "ultimo_anno_soglia_raggiunta": cu.data_soglia is not None}


def main(data, repo):
    D, Dd, L = O.libreria(data)
    confini = O.PERIODI + [O.FINE + pd.Timedelta(days=1)]
    sel = [(confini[i], confini[i + 1], O.seleziona(L, confini[i], fissi=True)) for i in range(len(O.PERIODI))]
    G["D"], G["intenti"] = D, O.intenti_da_selezioni(Dd, sel, ["RSI2", "ORB"])
    righe = []
    with Pool(4) as pool:
        for r in pool.imap(gira, VARIANTI):
            righe.append(r)
            print("ok", r["variante"], r["capitale_finale"], r["rend_annuo_pct"], r["data_soglia"], r["partenze_rend_annuo_mediano"],
                  r["partenze_rend_annuo_peggiore"], r["partenze_dd_peggiore"], r["partenze_con_chiusura_forzata"],
                  r["rischio_rsi2_dopo_pct"], r["rischio_orb_dopo_pct"], flush=True)
    R = pd.DataFrame(righe)
    R.to_csv(f"{repo}/risultati/soglia_rischio_fisso.csv", index=False)
    pd.set_option("display.width", 300, "display.max_rows", 100)
    print(R.to_string(index=False))
    print("FINE_SOGLIA", flush=True)


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2])
