"""Prepara la prova di mql4/RSI2_TREND.mq4 nell'emulatore: EA tradotto e dati dei 13 strumenti, dal dicembre 2023.
Scrive simboli.csv (lotti minimi da micro-conto, come nel backtest) e simboli_std.csv (lotti minimi tipici di un broker MT4).
Uso: python test_ea/prepara_trend.py <cartella_dati> <cartella_repo> <cartella_lavoro>"""
import os, sys
from multiprocessing import Pool
import pandas as pd
data, repo, out = sys.argv[1:4]
sys.path.insert(0, f"{repo}/scripts"); sys.path.insert(0, f"{repo}/test_ea")
import backtest as B, conto_50euro as C, costs as K, rsi2_ultimo_anno as U  # noqa: E401  (U registra margini e Nikkei in yen)
from traduci import traduci
STRUMENTI = ["SPX500", "NAS100", "US30", "US2000", "DE30", "EU50", "ES35", "NL25", "JP225Y", "HK33", "CHINAH", "XAUUSD", "XCUUSD"]
DIGITS = {"XAUUSD": 2, "XCUUSD": 4, "NL25": 2, "US2000": 2}
EPOCH = pd.Timestamp("1970-01-01")
sec = lambda i: (pd.DatetimeIndex(i) - EPOCH) // pd.Timedelta(seconds=1)


def uno(sym):
    d = B.carica_daily(data, sym)["2020-01-01":"2026-12-10"]
    pd.DataFrame({"t": sec(d.index), "o": d.open.values, "h": d.high.values, "l": d.low.values, "c": d.close.values}).to_csv(f"{out}/{sym}_D.csv", index=False, header=False)
    m = B.carica_5m(data, sym, "America/New_York")
    m = m.assign(t=m.index.tz_localize(None) + pd.Timedelta(hours=7))   # server = New York + 7
    m = m[(m.t >= "2023-12-08") & (m.t < "2026-12-11")]
    pd.DataFrame({"t": sec(m.t), "o": m.open.values, "h": m.high.values, "l": m.low.values, "c": m.close.values}).to_csv(f"{out}/{sym}_5.csv", index=False, header=False)
    fl, fs = K.finanziamento_annuo(sym, d.index)
    n = d.index.to_series().shift(-1).sub(d.index.to_series()).dt.days.fillna(1).values
    pd.DataFrame({"t": sec(d.index), "l": fl.values / 36500 * n, "s": fs.values / 36500 * n}).to_csv(f"{out}/{sym}_swap.csv", index=False, header=False)
    # contratto = quantita' di 1 lotto; il lotto minimo dell'emulatore e' 0,01
    minimo = C.BROKER["micro"]["min"][sym]
    std = {"XAUUSD": 1, "XCUUSD": 100}.get(sym, 0.1)
    r = lambda q: f"{sym},{K.COSTO_LATO[sym]},{DIGITS.get(sym, 1)},{C.MARGINE[sym]},{q * 100:g},{C.QUOTA[sym]}"
    giorni = d["2023-12-11":].index
    return r(minimo), r(std), f"{sym}: {len(m)} candele M5, giorni senza M5: {len(giorni.difference(m.t.dt.normalize().unique()))} su {len(giorni)}"


if __name__ == "__main__":
    os.makedirs(out, exist_ok=True)
    open(f"{out}/ea.inc", "w").write(traduci(f"{repo}/mql4/RSI2_TREND.mq4"))
    if not os.path.exists(f"{out}/simboli.csv"):
        with Pool(4) as p:
            r = p.map(uno, STRUMENTI, 1)
        e, j = (B.carica_daily(data, s).close["2019-01-01":] for s in ("EURUSD", "USDJPY"))
        h = B.carica_daily(data, "EURHKD").close["2019-01-01":]
        pd.DataFrame({"t": sec(e.index), "c": e.values}).to_csv(f"{out}/eurusd.csv", index=False, header=False)
        cambi = {"JPY": (e * j).dropna(), "HKD": h}
        pd.concat([pd.DataFrame({"v": v, "t": sec(x.index), "c": x.values}) for v, x in cambi.items()]).to_csv(f"{out}/cambi.csv", index=False, header=False)
        open(f"{out}/simboli_std.csv", "w").write("\n".join(x[1] for x in r) + "\n")
        open(f"{out}/simboli.csv", "w").write("\n".join(x[0] for x in r) + "\n")
        print("\n".join(x[2] for x in r))
