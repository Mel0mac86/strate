"""Robustezza: le strategie migliori restano profittevoli variando i parametri? (stesso motore e costi di backtest.py)
Uso: python scripts/robustezza.py <cartella_dati> <cartella_output>"""
import os, sys
import pandas as pd
sys.path.insert(0, os.path.dirname(__file__))
import backtest as B

def portafoglio(D, univ, fn):
    rs = {}
    for s in univ:
        d = D[s][D[s].index >= "2020-01-01"]
        rs[s] = B.simula_daily(d, s, fn(d))[0]
    return pd.concat(rs, axis=1, sort=True).fillna(0).mean(axis=1)

def riga(nome, p):
    out = {"variante": nome}
    for et, (a, b) in (("3y", B.PERIODO), ("pre", B.PERIODO_PRE)):
        pp = p[(p.index >= a) & (p.index <= b)]
        if len(pp) < 150: continue
        m = B.metriche(B.scala(pp)[0])
        out[f"sharpe_{et}"] = B.metriche(pp)["sharpe"]; out[f"rend15_{et}"] = m["rend_totale"]
    return out

def main(data, outdir):
    D = {s: B.carica_daily(data, s) for s in B.TUTTI}
    R = []
    for soglia in (5, 10, 15, 20, 25):
        for usc in (3, 5, 10):
            R.append(riga(f"RSI2 soglia<{soglia} uscita>SMA{usc}", portafoglio(D, B.INDICI + ["XAUUSD"], lambda d: B.sig_rsi2(d, soglia, 200, usc))))
    for n in (63, 126, 189, 252):
        R.append(riga(f"Momentum {n}g solo long", portafoglio(D, B.TUTTI, lambda d: B.sig_tsmom(d, n, True))))
    for a, b in ((20, 10), (40, 20), (55, 20), (100, 50)):
        R.append(riga(f"Donchian {a}/{b} solo long", portafoglio(D, B.TUTTI, lambda d: B.sig_donchian(d, a, b, True))))
        R.append(riga(f"Donchian {a}/{b} solo long, solo metalli", portafoglio(D, ["XAUUSD", "XAGUSD"], lambda d: B.sig_donchian(d, a, b, True))))
    NY = "America/New_York"
    m5 = {s: B.carica_5m(data, s, NY) for s in ("SPX500", "NAS100", "US30")}
    for minuti in (15, 20, 30, 45, 60):
        rs = {}
        for s in m5:
            r = B.simula_intraday(B.trades_orb(m5[s], D[s], "09:30", minuti, "16:00"), D[s], s)[0]
            rs[s] = r.reindex(D[s].index).fillna(0)
        p = pd.concat(rs, axis=1, sort=True).fillna(0)
        p = p[p.index >= "2023-01-03"]
        R.append(riga(f"ORB USA {minuti}m (SPX+NAS+US30)", p.mean(axis=1)))
        R.append(riga(f"ORB USA {minuti}m solo NAS100", p["NAS100"]))
    df = pd.DataFrame(R)
    df.to_csv(f"{outdir}/robustezza.csv", index=False)
    pd.set_option("display.width", 200, "display.max_rows", 200)
    print(df.round(3).to_string(index=False))

if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2])
