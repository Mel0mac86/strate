"""Test dell'anti-martingala sul conto da 50 EUR (broker con micro-lotti).

Anti-martingala = aumentare la posizione dopo le vincite e ridurla dopo le perdite.
Si confrontano 7 regole di dimensionamento su due configurazioni:
  * consigliata: RSI(2) + ORB, parametri fissi, strumenti e rischio scelti ogni 6 mesi col walk-forward (ottimizza.py)
  * precedente: RSI(2) + ORB + Trend oro/argento, rischi sommati (conto_50euro.py)
ognuna ai livelli prudente/medio/aggressivo, partendo l'11/12/2023, da 13 date di partenza e nell'ultimo anno.
Si misura anche se le vincite tendono a seguire altre vincite (l'unico caso in cui l'anti-martingala puo' aiutare).

Uso: python scripts/anti_martingala.py <cartella_dati> <cartella_repo>
"""
import json, math, os, sys
import numpy as np
import pandas as pd

sys.path.insert(0, os.path.dirname(__file__))
import conto_50euro as C  # noqa: E402
import ottimizza as O  # noqa: E402

VARIANTI = {
    "standard": ("Standard: rischio fisso in % del conto", None),
    "fisso": ("Rischio fisso in € sul capitale iniziale (nessun reinvestimento)", {"tipo": "fisso"}),
    "semestrale": ("Rischio fisso in €, ricalcolato sul conto ogni 6 mesi (alle date di revisione del walk-forward)",
                   {"tipo": "periodico", "date": [pd.Timestamp(x) for x in
                                                  ("2024-06-11", "2024-12-11", "2025-06-11", "2025-12-11", "2026-06-11")]}),
    "paroli": ("Paroli: raddoppia dopo ogni vincita, torna a 1x dopo 3 vincite di fila o dopo una perdita",
               {"tipo": "paroli", "passi": 3}),
    "progressiva": ("Progressiva: ×1,5 dopo ogni vincita (max 3x), torna a 1x dopo una perdita",
                    {"tipo": "streak", "su": 1.5, "giu": None, "max": 3.0, "min": 1.0}),
    "difensiva": ("Difensiva: dimezza dopo ogni perdita (min 0,25x), torna a 1x dopo una vincita",
                  {"tipo": "streak", "su": None, "giu": 0.5, "max": 1.0, "min": 0.25}),
    "completa": ("Completa: ×1,5 dopo una vincita, ×0,5 dopo una perdita (fra 0,25x e 3x)",
                 {"tipo": "streak", "su": 1.5, "giu": 0.5, "max": 3.0, "min": 0.25}),
    "curva": ("Curva del conto: 1,5x se il conto è sopra la sua media di 20 giorni, 0,5x se è sotto",
              {"tipo": "equity", "n": 20, "sopra": 1.5, "sotto": 0.5}),
}
CONFIG = {"consigliata": "RSI(2) + ORB, walk-forward parametri fissi",
          "precedente": "RSI(2) + ORB + Trend, configurazione precedente"}


def esegui(D, intenti, mult, anti, inizio=O.INIZIO):
    C.INIZIO = inizio
    conto = C.Conto(D, "micro", mult)
    if anti and anti["tipo"] == "freno":  # moltiplicatore legato al calo dal massimo del conto
        conto.freno = anti["freno"]
    else:
        conto.anti = anti
    eq = conto.esegui([dict(x) for x in intenti])
    C.INIZIO = O.INIZIO
    return eq, conto


def serie(trades):
    """Dipendenza fra il risultato di un trade e quello dell'ultimo trade della stessa strategia GIA' CHIUSO quando
    il trade viene aperto (e' l'informazione che una regola anti-martingala puo' usare davvero). I trade intraday
    dello stesso giorno non si vedono a vicenda; un'uscita giornaliera all'apertura e' nota prima degli ingressi."""
    out = {}
    T = pd.DataFrame(trades)
    T = T[T.motivo != "aperta a fine test"].reset_index(drop=True)
    for strat, t in T.groupby("strat", sort=False):
        t = t.reset_index(drop=True)
        vince = (t.pnl > 0).values
        r = (t.pnl / t.capitale_entrata).values
        prec_w, succ_w, prec_r, succ_r = [], [], [], []
        for i in range(len(t)):
            for j in range(i - 1, -1, -1):
                noto = t.uscita[j] < t.entrata[i] or (t.uscita[j] == t.entrata[i] and t.giorni[j] > 0)
                if noto:
                    prec_w.append(vince[j]); succ_w.append(vince[i]); prec_r.append(r[j]); succ_r.append(r[i])
                    break
        if len(succ_w) < 10:
            continue
        prec, succ = np.array(prec_w, int), np.array(succ_w, int)
        rp, rs = np.array(prec_r), np.array(succ_r)
        n1, n0 = int(prec.sum()), int((1 - prec).sum())
        p1 = succ[prec == 1].mean() if n1 else float("nan")
        p0 = succ[prec == 0].mean() if n0 else float("nan")
        p = succ.mean()
        se = math.sqrt(p * (1 - p) * (1 / max(n1, 1) + 1 / max(n0, 1)))
        out[strat] = {"trade": len(t), "coppie": len(succ), "win_rate": round(vince.mean() * 100, 1),
                      "p_vince_dopo_vincita": round(p1 * 100, 1), "p_vince_dopo_perdita": round(p0 * 100, 1),
                      "z": round((p1 - p0) / se, 2) if se > 0 else 0.0,
                      "rend_medio_dopo_vincita_pct": round(rs[prec == 1].mean() * 100, 3),
                      "rend_medio_dopo_perdita_pct": round(rs[prec == 0].mean() * 100, 3),
                      "autocorrelazione_rend": round(float(np.corrcoef(rp, rs)[0, 1]), 3)}
    return out


def main(data, repo, varianti=None, prefisso="anti_martingala"):
    varianti = varianti or VARIANTI
    # configurazione consigliata (walk-forward, parametri fissi)
    D, Dd, L = O.libreria(data)
    confini = O.PERIODI + [O.FINE + pd.Timedelta(days=1)]
    sel = [(confini[i], confini[i + 1], O.seleziona(L, confini[i], fissi=True)) for i in range(len(O.PERIODI))]
    intenti = {"consigliata": O.intenti_da_selezioni(Dd, sel, ["RSI2", "ORB"])}
    # configurazione precedente
    _, V = C.costruisci(data)
    base = {s: next(iter(v.values())) for s, v in V.items()}
    intenti["precedente"] = [x for s in ("S1", "S2", "S3") for x in base[s](C.RISCHIO_BASE[s])]
    nomi_strat = {"RSI2": "RSI(2)", "ORB": "ORB", "S1": "RSI(2)", "S2": "ORB Nasdaq", "S3": "Trend oro/argento"}

    righe, curve, dip = [], {}, {}
    for cfg, it in intenti.items():
        for liv, m in O.LIV.items():
            for v, (nome, anti) in varianti.items():
                eq, conto = esegui(D, it, m, anti)
                mm = O.misura(eq)
                r = {"configurazione": cfg, "rischio": liv, "variante": v, **mm,
                     "calmar": round(mm["rend_annuo_pct"] / abs(mm["max_dd_pct"]), 2) if mm["max_dd_pct"] < 0 else None,
                     "trade": conto.stat["eseguiti"], "saltati_minimo": conto.stat["saltati_minimo"],
                     "chiusure_forzate": conto.stat["chiusure_forzate"],
                     "moltiplicatore_medio": round(float(np.mean(conto.molt_usati)), 2) if conto.molt_usati else 1.0,
                     "moltiplicatore_max": round(float(np.max(conto.molt_usati)), 2) if conto.molt_usati else 1.0,
                     "rischio_effettivo_medio": round(float(np.mean(conto.rischio_eff)), 2) if conto.rischio_eff else 0.0}
                if v == "standard" and liv == "medio":
                    dip[cfg] = {nomi_strat[k]: x for k, x in serie(conto.trades).items()}
                cagr, dds, cf = [], [], 0
                for p in O.PARTENZE:
                    e2, c2 = esegui(D, it, m, anti, inizio=p)
                    m2 = O.misura(e2)
                    cagr.append(m2["rend_annuo_pct"]); dds.append(m2["max_dd_pct"]); cf += c2.stat["chiusure_forzate"] > 0
                ult, _ = esegui(D, it, m, anti, inizio=pd.Timestamp("2025-12-11"))
                r.update({"partenze_rend_annuo_mediano": float(np.median(cagr)), "partenze_rend_annuo_peggiore": min(cagr),
                          "partenze_in_perdita": int(sum(c < 0 for c in cagr)), "partenze_dd_peggiore": min(dds),
                          "partenze_con_chiusura_forzata": int(cf),
                          "ultimo_anno_capitale_finale": round(ult.iloc[-1], 2),
                          "ultimo_anno_rend_pct": round((ult.iloc[-1] / 50 - 1) * 100, 1)})
                righe.append(r)
                curve[f"{cfg} | {liv} | {v}"] = eq
                print("ok", cfg, liv, v, mm["capitale_finale"], r["partenze_rend_annuo_mediano"], r["partenze_dd_peggiore"], r["moltiplicatore_medio"], r["rischio_effettivo_medio"], flush=True)
    R = pd.DataFrame(righe)
    R.to_csv(f"{repo}/risultati/{prefisso}.csv", index=False)
    pd.DataFrame(curve).to_csv(f"{repo}/risultati/{prefisso}_curve.csv.gz")
    json.dump(dip, open(f"{repo}/risultati/{prefisso}_dipendenza_trade.json", "w"), indent=1, ensure_ascii=False)
    pd.set_option("display.width", 320, "display.max_rows", 300)
    print(json.dumps(dip, indent=1, ensure_ascii=False))
    print(R.to_string(index=False))


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2])
