"""Traduce mql4/RSI2_ORB_4x.mq4 in un file includibile dal C++ (solo differenze di sintassi, nessuna di logica) e prepara i dati.
Uso: python test_ea/prepara.py <cartella_dati> <cartella_repo> <cartella_lavoro>"""
import os, re, sys
import pandas as pd
data, repo, out = sys.argv[1:4]
sys.path.insert(0, f"{repo}/scripts")
import backtest as B, costs as K
os.makedirs(out, exist_ok=True)
s = open(f"{repo}/mql4/RSI2_ORB_4x.mq4").read()
s = re.sub(r"^#property.*$", "", s, flags=re.M)
s = re.sub(r"^input ", "", s, flags=re.M)
s = re.sub(r"D'(\d+\.\d+\.\d+ \d+:\d+)'", r'StringToTime("\1")', s)
s = s.replace("string nome = Symbol(), pezzi[];", "string nome = Symbol(); std::vector<string> pezzi;")
s = re.sub(r"\bNULL\b", "nullptr", s)
open(f"{out}/ea.inc", "w").write(s)
EPOCH = pd.Timestamp("1970-01-01")
sec = lambda i: ((i - EPOCH) // pd.Timedelta(seconds=1))
if not os.path.exists(f"{out}/simboli.csv"):
    righe = []
    for sym in ("DE30", "JP225", "NAS100", "SPX500", "US30"):
        d = B.carica_daily(data, sym); d = d[d.index >= "2020-01-01"]
        pd.DataFrame({"t": sec(d.index), "o": d.open.values, "h": d.high.values, "l": d.low.values, "c": d.close.values}).to_csv(f"{out}/{sym}_D.csv", index=False, header=False)
        m = B.carica_5m(data, sym, "America/New_York")
        t = m.index.tz_localize(None) + pd.Timedelta(hours=7)   # server = New York + 7
        m = m.assign(t=t); m = m[(m.t >= "2023-12-08") & (m.t < "2026-12-11")]
        pd.DataFrame({"t": sec(pd.DatetimeIndex(m.t)), "o": m.open.values, "h": m.high.values, "l": m.low.values, "c": m.close.values}).to_csv(f"{out}/{sym}_5.csv", index=False, header=False)
        fl, fs = K.finanziamento_annuo(sym, d.index)
        n = d.index.to_series().shift(-1).sub(d.index.to_series()).dt.days.fillna(1).values
        pd.DataFrame({"t": sec(d.index), "l": fl.values / 100 / 365 * n, "s": fs.values / 100 / 365 * n}).to_csv(f"{out}/{sym}_swap.csv", index=False, header=False)
        righe.append(f"{sym},{K.COSTO_LATO[sym]},{1 if sym != 'JP225' else 1}")
    e = B.carica_daily(data, "EURUSD")
    pd.DataFrame({"t": sec(e.index), "c": e.close.values}).to_csv(f"{out}/eurusd.csv", index=False, header=False)
    open(f"{out}/simboli.csv", "w").write("\n".join(righe) + "\n")
