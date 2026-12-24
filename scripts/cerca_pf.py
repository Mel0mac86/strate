"""Cerca la strategia con il profit factor (PF) piu' alto negli ultimi 5 anni (11/12/2021 - 10/12/2026), costi inclusi.

PF = somma dei guadagni / somma delle perdite, con ogni trade misurato in R = risultato netto / ATR a 20 giorni all'ingresso
(stesso rischio per tutti i trade). Servono almeno 50 trade: con pochi trade un PF altissimo e' quasi sempre fortuna.
  * giornaliere: 31 CFD (indici, metalli, petrolio, valute, crypto), ingresso e uscita all'apertura dopo il segnale
  * intraday (ORB e overnight): solo Nasdaq e S&P 500, gli unici con le candele a 5 minuti per tutto il periodo
  * gruppi: gli stessi trade messi insieme su piu' strumenti
Controllo: le migliori per PF nei 5 anni prima (2016-2021), che PF hanno avuto nei 5 anni dopo?

Uso: python scripts/cerca_pf.py <cartella_dati> <cartella_repo>   (circa 1 minuto)"""
import os, sys
from multiprocessing import Pool
import numpy as np
import pandas as pd

sys.path.insert(0, os.path.dirname(__file__))
import backtest as B  # noqa: E402
import costs as K  # noqa: E402
import ottimizza as O  # noqa: E402
import rsi2_tutti as R  # noqa: E402
import verifica_storica as V  # noqa: E402

G, FINE = V.G, O.FINE
T5, T10 = pd.Timestamp("2021-12-11"), pd.Timestamp("2016-12-11")
NOMI = {**{k: v for k, v in R.NOMI.items() if k != "JP225Y"}, "WTICO": "Petrolio WTI", "EURUSD": "EUR/USD", "GBPUSD": "GBP/USD", "USDJPY": "USD/JPY", "AUDUSD": "AUD/USD"}
GRUPPI = {"S&P 500 + Nasdaq": ["SPX500", "NAS100"], "3 indici USA": ["SPX500", "NAS100", "US30"], "4 indici USA": ["SPX500", "NAS100", "US30", "US2000"], "Tutti i 17 indici": list(R.INDICI),
          "Tutti i 5 metalli": list(R.METALLI), "4 valute": B.FOREX, "4 crypto": list(R.CRYPTO), "Tutti i 31 CFD": list(NOMI)}
MIN = 50


def stato(entra, esce):
    """1 dalla chiusura in cui scatta `entra` a quella in cui scatta `esce`."""
    s, pos = np.zeros(len(entra), int), 0
    for i, (a, b) in enumerate(zip(entra, esce)):
        if pos and b:
            pos = 0
        elif not pos and a:
            pos = 1
        s[i] = pos
    return s


def segnali(d):
    c, h, l = d.close, d.high, d.low
    sma = {n: c.rolling(n).mean() for n in (5, 10, 20, 100, 200)}
    r2, ibs = B.rsi(c, 2), (c - l) / (h - l).replace(0, np.nan)
    su200, sopra_max = c > sma[200], c > h.shift()
    uscite = {"chiusura > SMA5": c > sma[5], "chiusura > SMA10": c > sma[10], "chiusura > massimo di ieri": sopra_max, "RSI > 70": r2 > 70}
    S = {}
    for so in (5, 10, 15, 20):
        for n in (100, 200):
            for u, x in uscite.items():
                S[f"RSI(2) < {so}, sopra SMA{n}, esce {u}"] = stato((r2 < so) & (c > sma[n]), x)
    for so in (35, 50):
        S[f"RSI(2) cumulato 2 giorni < {so}, sopra SMA200, esce RSI > 65"] = stato((r2 + r2.shift() < so) & su200, r2 > 65)
    for so in (.1, .2):
        S[f"IBS < {so}, sopra SMA200, esce IBS > 0.8"] = stato((ibs < so) & su200, ibs > .8)
        S[f"IBS < {so}, sopra SMA200, esce chiusura > massimo di ieri"] = stato((ibs < so) & su200, sopra_max)
    for n in (5, 7, 10):
        S[f"Double {n}: minimo di {n} giorni sopra SMA200, esce al massimo di {n}"] = stato((c <= c.rolling(n).min()) & su200, c >= c.rolling(n).max())
    giu = c < c.shift()
    for n in (3, 4):
        S[f"{n} chiusure in calo, sopra SMA200, esce chiusura > SMA5"] = stato((giu.rolling(n).sum() == n) & su200, c > sma[5])
    sd = c.rolling(20).std()
    for k in (1.5, 2, 2.5):
        S[f"Sotto la banda di Bollinger 20/{k}, sopra SMA200, esce alla media"] = stato((c < sma[20] - k * sd) & su200, c > sma[20])
    S["RSI(2) long sotto 10 e short sopra 90"] = stato((r2 < 10) & su200, c > sma[5]) - stato((r2 > 90) & (c < sma[200]), c < sma[5])
    S["Bollinger 20/2 long e short"] = B.sig_bollinger(d).values
    for a, b in ((20, 10), (55, 20), (100, 50)):
        for lo in (True, False):
            S[f"Trend Donchian {a}/{b} {'solo long' if lo else 'long e short'}"] = B.sig_donchian(d, a, b, lo).values
    for a, b in ((20, 100), (50, 200)):
        for lo in (True, False):
            S[f"Incrocio medie {a}/{b} {'solo long' if lo else 'long e short'}"] = B.sig_ma_cross(d, a, b, lo).values
    S["Sopra SMA200, solo long"] = B.sig_sma_filtro(d).values
    for n in (126, 252):
        for lo in (True, False):
            S[f"Momentum {n} giorni {'solo long' if lo else 'long e short'}"] = B.sig_tsmom(d, n, lo).values
    # fine mese: dentro dall'apertura dell'ultimo giorno lavorativo all'apertura del quarto del mese dopo (il calendario e' noto prima)
    g = d.index + pd.offsets.BDay(1)
    ultimo = (g + pd.offsets.BDay(1)).month != g.month
    n_mese = np.array([np.busday_count(x.replace(day=1).date(), x.date()) + 1 for x in g])
    S["Fine mese: dall'ultimo giorno al terzo del mese dopo"] = (ultimo | (n_mese <= 3)).astype(int)
    return S


def _giornaliere(sym):
    V.costi("pct")
    d = G["D"][sym]
    o, atr = d.open.values, d.atr.values
    fl, fs = K.finanziamento_annuo(sym, d.index)
    notti = np.diff(d.index.values).astype("timedelta64[D]").astype(int)
    cum = {k: np.concatenate([[0], np.cumsum(f.values[:-1] / 36500 * d.close.values[:-1] * notti)]) for k, f in ((1, fl), (-1, fs))}
    out = []
    for nome, s in segnali(d).items():
        s = np.asarray(s, int).copy()
        s[:200] = 0                                     # riscaldamento degli indicatori
        cambi = np.flatnonzero(np.diff(s)) + 1          # segnale nuovo alla chiusura t: si opera all'apertura t + 1
        for a, b in zip(cambi, list(cambi[1:]) + [None]):
            if s[a] == 0 or a + 1 >= len(d) or not atr[a] > 0:
                continue
            i, j = a + 1, (b + 1 if b is not None and b + 1 < len(d) else None)
            px = o[j] if j else d.close.values[-1]
            j = j or len(d) - 1
            r = (s[a] * (px - o[i]) - B.costo_lato(sym, o[i]) - B.costo_lato(sym, px) - (cum[s[a]][j] - cum[s[a]][i])) / atr[a]
            out.append((nome, sym, d.index[i], d.index[j], r))
    return out


def _intraday(sym):
    V.costi("pct")
    d, m5 = G["D"][sym], B.carica_5m(G["data"], sym, "America/New_York", dal="2003")
    prove = {f"ORB {m} minuti{', obiettivo 1R' if t else ''}": B.trades_orb(m5, d, "09:30", m, "16:00", t) for m in (15, 30, 60) for t in (None, 1.0)}
    prove["Overnight: compra alle 16:00, vende alle 9:30"] = B.trades_overnight(m5, d)
    out = []
    for n, tl in prove.items():
        _, tr, _, _ = B.simula_intraday(tl, d, sym)
        out += [(n, sym, pd.Timestamp(x[0]), pd.Timestamp(x[0]), r / B.RISK) for x, r in zip(tl, tr)]
    return out


def stat(r):
    p, q = r[r > 0].sum(), -r[r <= 0].sum()
    return {"trade": len(r), "pf": p / q if q > 0 else np.inf, "vincenti": float((r > 0).mean()) if len(r) else np.nan, "media_R": r.mean() if len(r) else np.nan,
            "t": r.mean() / r.std(ddof=1) * len(r) ** .5 if len(r) > 2 and r.std(ddof=1) > 0 else np.nan}


def main(data, repo):
    G["data"], G["D"] = data, {s: B.carica_daily(data, s)["2003":FINE] for s in NOMI}   # i tassi per lo swap partono dal 2003
    G["pct"] = {s: K.COSTO_LATO[s] / G["D"][s].close[V.T_SCELTA:V.T1].mean() if s in K.COSTO_LATO else K.COSTO_LATO_PCT[s] for s in NOMI}
    with Pool(4) as p:
        b, a = p.map_async(_intraday, ["NAS100", "SPX500"], 1), p.map_async(_giornaliere, list(NOMI), 1)
        T = pd.DataFrame([x for y in a.get() + b.get() for x in y], columns=["strategia", "sym", "entrata", "uscita", "r"])
    assert T.r.notna().all() and np.isfinite(T.r).all()
    intra = T.strategia.str.startswith(("ORB", "Overnight"))
    righe = []
    def aggiungi(strat, merc, g):
        x = {"strategia": strat, "mercato": merc}
        for k, (da, al) in {"": (T5, FINE), "_10_5": (T10, T5), "_prima": (pd.Timestamp("2003-01-01"), T5)}.items():
            x.update({f"{n}{k}": v for n, v in stat(g[(g.entrata >= da) & (g.entrata < al + pd.Timedelta(days=int(k == "")))].r).items()})
        h = g[g.entrata >= T5]
        an = h.groupby(((h.entrata - T5).dt.days // 365.25).astype(int)).r.sum()
        x["anni_positivi"] = int((an > 0).sum())
        righe.append(x)
    for (s, y), g in T.groupby(["strategia", "sym"]):
        aggiungi(s, NOMI[y], g)
    for s, g in T[~intra].groupby("strategia"):
        for n, ss in GRUPPI.items():
            aggiungi(s, n, g[g.sym.isin(ss)])
    W = pd.DataFrame(righe).sort_values("pf", ascending=False)
    W.to_csv(f"{repo}/risultati/cerca_pf.csv", index=False)
    pd.set_option("display.width", 260, "display.max_columns", 40, "display.max_rows", 200, "display.max_colwidth", 70)
    c = ["strategia", "mercato", "trade", "pf", "vincenti", "media_R", "t", "anni_positivi", "trade_prima", "pf_prima", "pf_10_5"]
    print("combinazioni", len(W), "| strategie", W.strategia.nunique(), "| con almeno", MIN, "trade:", (W.trade >= MIN).sum())
    print("PF piu' alto senza limite di trade"); print(W[c].head(8).round(2).to_string(index=False))
    X = W[W.trade >= MIN]
    print("\nalmeno 50 trade"); print(X[c].head(40).round(2).to_string(index=False))
    print("\nanche PF prima > 1.3"); print(X[(X.pf_prima > 1.3) & (X.trade_prima >= MIN)][c].head(25).round(2).to_string(index=False))
    sing = X[~X.mercato.isin(GRUPPI)]
    P = W[(W.trade_10_5 >= 30) & (W.trade >= 20) & ~W.mercato.isin(GRUPPI)].sort_values("pf_10_5", ascending=False)
    for k in (10, 20, 50):
        print(f"migliori {k} nel 2016-2021: PF mediano {P.pf_10_5.head(k).median():.2f} -> dopo {P.pf.head(k).median():.2f}, sotto 1: {(P.pf.head(k) < 1).mean():.0%}")
    print("tutte:", len(P), round(P.pf_10_5.median(), 2), round(P.pf.median(), 2), "| correlazione di rango", round(P.pf_10_5.rank().corr(P.pf.rank()), 2), "| singole >=50:", len(sing))


if __name__ == "__main__":
    main(*sys.argv[1:3])
