"""Numeri finali delle 4 strategie scelte: lordo vs netto costi, anno per anno, leva, su un conto da 10.000 EUR.
Uso: python scripts/report_finale.py <cartella_dati> <cartella_output>"""
import json, os, sys
import numpy as np
import pandas as pd
sys.path.insert(0, os.path.dirname(__file__))
import backtest as B
import costs as C

VOL = 0.15
CAPITALE = 10_000
SCELTE = {
    "1. RSI(2) mean reversion su indici": ("daily", B.INDICI, B.sig_rsi2),
    "2. Opening Range Breakout 30m Nasdaq 100": ("orb", ["NAS100"], None),
    "3. Trend following Donchian 55/20 su oro e argento": ("daily", ["XAUUSD", "XAGUSD"], lambda d: B.sig_donchian(d, 55, 20, True)),
    "4. Momentum 12 mesi multi-asset (solo long)": ("daily", B.TUTTI, lambda d: B.sig_tsmom(d, 252, True)),
}

def esegui(D, m5, tipo, univ, fn):
    rs, tr, esp = {}, [], {}
    for s in univ:
        d = D[s][D[s].index >= "2020-01-01"]
        if tipo == "daily":
            d3 = d[d.index >= pd.Timestamp(B.PERIODO[0]) - pd.Timedelta(days=1)]
            sig = fn(d).reindex(d3.index)
            r, t, _, _ = B.simula_daily(d3, s, sig)
            esp[s] = sig.shift().abs() * B.RISK * d3.close / d3.atr.shift()
        else:
            tl = [x for x in B.trades_orb(m5[s], D[s], "09:30", 30, "16:00") if x[0] >= pd.Timestamp(B.PERIODO[0])]
            r, t, _, _ = B.simula_intraday(tl, D[s], s)
            r = r.reindex(D[s].index).fillna(0)
            esp[s] = pd.Series({x[0]: B.RISK / x[6] * x[2] for x in tl})
        rs[s] = r[(r.index >= B.PERIODO[0]) & (r.index <= B.PERIODO[1])]
        tr += t
    p = pd.concat(rs, axis=1, sort=True).fillna(0).mean(axis=1)
    e = pd.concat(esp, axis=1, sort=True).fillna(0).sum(axis=1) / len(univ)
    return p, tr, e, rs

def main(data, outdir):
    D = {s: B.carica_daily(data, s) for s in B.TUTTI}
    m5 = {"NAS100": B.carica_5m(data, "NAS100", "America/New_York")}
    out = {}
    for nome, (tipo, univ, fn) in SCELTE.items():
        netto, tr, esp, per_strum = esegui(D, m5, tipo, univ, fn)
        # stesso test a costi zero (spread, slippage e swap azzerati)
        sv = (C.COSTO_LATO.copy(), C.COSTO_LATO_PCT.copy(), B.finanziamento_annuo, B.costo_lato)
        B.costo_lato = lambda s, p: 0.0
        B.finanziamento_annuo = lambda s, idx: (pd.Series(0.0, idx), pd.Series(0.0, idx))
        lordo, _, _, _ = esegui(D, m5, tipo, univ, fn)
        B.finanziamento_annuo, B.costo_lato = sv[2], sv[3]
        k = VOL / (netto.std() * np.sqrt(252))
        rn, rl = netto * k, lordo * k
        eq = CAPITALE * (1 + rn).cumprod()
        anni = {str(y): float((1 + rn[rn.index.year == y]).prod() - 1) for y in sorted(set(rn.index.year))}
        t = np.array(tr)
        out[nome] = {
            "strumenti": univ,
            "capitale_finale_eur": float(eq.iloc[-1]),
            "guadagno_netto_eur": float(eq.iloc[-1] - CAPITALE),
            "guadagno_lordo_costi_eur": float(CAPITALE * ((1 + rl).prod() - 1)),
            "rend_annuo_composto": float((eq.iloc[-1] / CAPITALE) ** (365.25 / (rn.index[-1] - rn.index[0]).days) - 1),
            "max_drawdown": float((eq / eq.cummax() - 1).min()),
            "sharpe": float(netto.mean() / netto.std() * np.sqrt(252)),
            "rend_per_anno": anni,
            "n_trade": int(len(t)), "win_rate": float((t > 0).mean()),
            "profit_factor": float(t[t > 0].sum() / -t[t < 0].sum()),
            "fattore_scala": float(k),
            "rischio_equivalente": (f"{B.RISK * k * 100 / len(univ):.2f}% del capitale per 1 ATR(20) per strumento" if tipo == "daily"
                                    else f"{B.RISK * k * 100:.2f}% del capitale fra entrata e stop"),
            "leva_media": float((esp * k)[esp > 0].mean()), "leva_max": float((esp * k).max()),
            "contributo_strumenti_eur": {s: float(CAPITALE * ((1 + r * k / len(univ)).prod() - 1)) for s, r in per_strum.items()},
        }
        eq.rename(nome).to_csv(f"{outdir}/equity_{nome.split('.')[0]}.csv")
    json.dump(out, open(f"{outdir}/strategie_finali.json", "w"), indent=2, ensure_ascii=False)
    for n, v in out.items():
        print(n); print(json.dumps({a: b for a, b in v.items()}, indent=1, ensure_ascii=False, default=str)[:1500])

if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2])
