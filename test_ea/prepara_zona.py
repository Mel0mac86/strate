"""Prepara la prova di mql4/B_ZONA_RUMORE.mq4 nell'emulatore: EA tradotto e dati di Nasdaq 100 e S&P 500 dalla fine del 2021.
<cartella_lavoro>/ue contiene gli stessi dati con un server che cambia l'ora con l'Europa invece che con gli USA.
Uso: python test_ea/prepara_zona.py <cartella_dati> <cartella_repo> <cartella_lavoro>"""
import os, sys
from multiprocessing import Pool
import pandas as pd
data, repo, out = sys.argv[1:4]
sys.path.insert(0, f"{repo}/scripts"); sys.path.insert(0, f"{repo}/test_ea")
import backtest as B, conto_50euro as C, costs as K  # noqa: E401
from traduci import traduci
EPOCH = pd.Timestamp("1970-01-01")
sec = lambda i: (pd.DatetimeIndex(i) - EPOCH) // pd.Timedelta(seconds=1)


def scrivi(d, f, t):
    pd.DataFrame({"t": sec(t), "o": d.open.values, "h": d.high.values, "l": d.low.values, "c": d.close.values}).to_csv(f, index=False, header=False)


def uno(sym):
    d = B.carica_daily(data, sym)["2019-01-01":"2026-12-10"]
    m = B.carica_5m(data, sym, "America/New_York", dal="2021")["2021-10-15":]
    us = m.index.tz_localize(None) + pd.Timedelta(hours=7)                                  # server = New York + 7
    ue = m.index.tz_convert("Europe/Helsinki").tz_localize(None)                            # GMT+2, GMT+3 con l'ora legale europea
    fl, fs = K.finanziamento_annuo(sym, d.index)
    n = d.index.to_series().shift(-1).sub(d.index.to_series()).dt.days.fillna(1).values
    for cart, t in ((out, us), (f"{out}/ue", ue)):
        q = t < pd.Timestamp("2026-12-11")
        scrivi(d, f"{cart}/{sym}_D.csv", d.index)
        scrivi(m[q], f"{cart}/{sym}_5.csv", t[q])
        pd.DataFrame({"t": sec(d.index), "l": fl.values / 36500 * n, "s": fs.values / 36500 * n}).to_csv(f"{cart}/{sym}_swap.csv", index=False, header=False)
    # contratto = quantita' di 1 lotto; il lotto minimo dell'emulatore e' 0,01
    return [f"{sym},{K.COSTO_LATO[sym]},1,{C.MARGINE[sym]},{q},USD" for q in (1, 10)]


if __name__ == "__main__":
    os.makedirs(f"{out}/ue", exist_ok=True)
    open(f"{out}/ea.inc", "w").write(traduci(f"{repo}/mql4/B_ZONA_RUMORE.mq4"))
    with Pool(2) as p:
        r = p.map(uno, ["NAS100", "SPX500"])
    e = B.carica_daily(data, "EURUSD").close["2019-01-01":]
    for cart in (out, f"{out}/ue"):
        pd.DataFrame({"t": sec(e.index), "c": e.values}).to_csv(f"{cart}/eurusd.csv", index=False, header=False)
        open(f"{cart}/cambi.csv", "w").close()
        for i, f in enumerate(("simboli", "simboli_std")):
            open(f"{cart}/{f}.csv", "w").write("\n".join(x[i] for x in r) + "\n")
