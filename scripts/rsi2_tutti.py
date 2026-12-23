"""RSI(2) mean reversion, con le stesse regole e gli stessi parametri, su tutti i CFD di OANDA su indici, metalli e crypto.

  1. ogni strumento da solo, con lo stesso rischio (3% del conto su 1 ATR a 20 giorni): prima dell'11/12/2023, ultimi 3 anni
     e ultimo anno; anche a costi doppi
  2. portafogli per categoria, a parti uguali, al 15% di volatilita' annua misurata prima dell'11/12/2023
  3. "selezionati": solo gli strumenti che prima dell'11/12/2023 avevano Sharpe > 0,3 e guadagnavano in tutti i sotto-periodi
     tranne al massimo uno (almeno 3 sotto-periodi). La stessa regola di strategie_robuste.py
  4. conto vero da 50 e da 10.000 EUR: lotti minimi, margine ESMA, chiusura forzata

Uso: python scripts/rsi2_tutti.py <cartella_dati> <cartella_repo>      (meno di 1 minuto)"""
import os, sys
from multiprocessing import Pool
import numpy as np
import pandas as pd

sys.path.insert(0, os.path.dirname(__file__))
import backtest as B  # noqa: E402
import conto_50euro as C  # noqa: E402
import costs as K  # noqa: E402
import ottimizza as O  # noqa: E402
import verifica_storica as V  # noqa: E402

INDICI = {"SPX500": "S&P 500", "NAS100": "Nasdaq 100", "US30": "Dow Jones", "US2000": "Russell 2000", "DE30": "DAX", "FR40": "CAC 40",
          "EU50": "Euro Stoxx 50", "ES35": "IBEX 35", "NL25": "AEX (Olanda)", "CH20": "SMI (Svizzera)", "UK100": "FTSE 100",
          "JP225": "Nikkei 225", "AU200": "Australia 200", "HK33": "Hong Kong 33", "CHINAH": "China H-Shares", "CN50": "China A50",
          "SG30": "Singapore 30"}
METALLI = {"XAUUSD": "Oro", "XAGUSD": "Argento", "XPTUSD": "Platino", "XPDUSD": "Palladio", "XCUUSD": "Rame"}
CRYPTO = {"BTCUSD": "Bitcoin", "ETHUSD": "Ethereum", "LTCUSD": "Litecoin", "BCHUSD": "Bitcoin Cash"}
NOMI = {**INDICI, **METALLI, **CRYPTO}
CAMBI = ["EURUSD", "GBPUSD", "USDJPY", "EURAUD", "EURCHF", "EURHKD", "EURSGD"]
RISCHIO = 0.03
PRE, POST, ULTIMO = slice("2004-01-02", "2023-12-10"), slice("2023-12-11", "2026-12-10"), slice("2025-12-11", "2026-12-10")
SOTTO = [("2004-01-02", "2007-12-31"), ("2008-01-01", "2009-12-31"), ("2010-01-01", "2014-12-31"),
         ("2015-01-01", "2019-12-31"), ("2020-01-01", "2023-12-10")]
G = V.G

# margine ESMA: 5% indici principali e oro, 10% altri indici e metalli, 50% crypto
C.MARGINE.update({"FR40": .05, "EU50": .05, "AU200": .05, **{s: .10 for s in ("US2000", "ES35", "NL25", "CH20", "HK33", "CHINAH", "CN50", "SG30", "XPTUSD", "XPDUSD", "XCUUSD")},
                  **{s: .50 for s in CRYPTO}})
C.BROKER["micro"]["min"].update({**{s: 0.01 for s in INDICI}, "XPTUSD": 0.01, "XPDUSD": 0.01, "XCUUSD": 1, "ETHUSD": 0.001, "LTCUSD": 0.01, "BCHUSD": 0.01})
C.QUOTA.update({s: K.VALUTA[s] if K.VALUTA[s] != "CRYPTO" else "USD" for s in NOMI})


class Conto(C.Conto):
    """Conto in euro con i cambi di tutte le valute degli indici."""
    def __init__(self, D, *a):
        super().__init__({s: d for s, d in D.items() if s not in CAMBI[3:]}, *a)
        idx = sorted(set().union(*[d.index for d in D.values()]))
        for s in CAMBI[3:]:
            self.fx[s[3:]] = (1 / D[s].close.reindex(idx).ffill().bfill()).to_dict()


def _uno(a):
    sym, fattore = a
    V.costi("pct", fattore)
    d = G["D"][sym]
    r, _, costi, swap = B.simula_daily(d, sym, B.sig_rsi2(d))
    # i primi 200 giorni servono alla media: non contano nel periodo prima del 2023
    return sym, fattore, r[(r.index >= "2004-01-02") & (np.arange(len(r)) >= 200)] * RISCHIO / B.RISK


def _trade(sym):
    """Trade chiusi nell'ultimo triennio: numero, % vincenti e guadagno medio in ATR, costi inclusi."""
    V.costi("pct")
    d = G["D"][sym]
    out = {}
    for n, a, b in (("pre", "2004-01-02", "2023-12-11"), ("post", "2023-12-11", "2026-12-11")):
        a, b = pd.Timestamp(a), pd.Timestamp(b)
        fin = K.finanziamento_annuo(sym, d.index)[0]
        x = []
        for i in O.intenti_periodo("RSI2", sym, d, B.sig_rsi2(d), 1.0, a, b):
            notti = (i["d_out"].normalize() - i["d_in"]).days
            x.append((i["px_out"] - i["px_in"] - B.costo_lato(sym, i["px_in"]) - B.costo_lato(sym, i["px_out"])
                      - i["px_in"] * fin.asof(i["d_in"]) / 36500 * notti) / i["base"])
        out[n] = x
    return sym, out


def _conto(a):
    nome, livello, inizio, fine, periodo, capitale = a
    V.costi("pct")
    C.INIZIO, C.FINE = inizio, fine
    conto = Conto(G["D"], "micro", livello, capitale)
    eq = conto.esegui([dict(x) for x in G["intenti"][nome] if inizio <= x["d_in"] <= fine])
    chiusi = [t["pnl"] for t in conto.trades]
    return {"portafoglio": nome, "livello": livello, "capitale": capitale, "periodo": periodo, "inizio": inizio, **O.misura(eq, capitale),
            "trade": len(chiusi), "vincenti_pct": round(100 * float(np.mean([x > 0 for x in chiusi])), 1) if chiusi else None,
            "costi": round(sum(t["costi"] + t["swap"] for t in conto.trades), 2),
            "saltati": conto.stat["saltati_minimo"] + conto.stat["saltati_margine"], "forzate": conto.stat["chiusure_forzate"]}


def main(data, repo):
    # stessa data finale per tutti: i file nuovi arrivano oltre il 10/12/2026
    G["data"], G["D"] = data, {s: B.carica_daily(data, s)[:O.FINE] for s in list(NOMI) + CAMBI}
    G["pct"] = {s: K.COSTO_LATO[s] / G["D"][s].close[V.T_SCELTA:V.T1].mean() if s in K.COSTO_LATO else K.COSTO_LATO_PCT[s] for s in NOMI}
    with Pool(4) as p:
        a = p.map_async(_uno, [(s, f) for s in NOMI for f in (1.0, 2.0)], 2)
        TR = dict(p.map(_trade, NOMI, 2))
        R = {(s, f): r for s, f, r in a.get()}
    tot = lambda r: round(float(((1 + r).prod() - 1) * 100), 1)
    righe = []
    for s in NOMI:
        r, q = R[(s, 1.0)], R[(s, 2.0)]
        pre, post = r[PRE], r[POST]
        sp = [O.sharpe(r[a:b]) for a, b in SOTTO if (r[a:b] != 0).sum() > 20]
        x, y = V.stat(pre), V.stat(post)
        t = {k: np.array(v) for k, v in TR[s].items()}
        c = G["D"][s].close[POST]
        righe.append({"simbolo": s, "nome": NOMI[s], "tipo": "indici" if s in INDICI else "metalli" if s in METALLI else "crypto",
                      "dal": pre.index[0].year, "costo_giro_pct": round(200 * G["pct"][s], 3), "trade_pre": len(t["pre"]), "sharpe_pre": x["sharpe"], "cagr_pre": x["cagr_pct"], "dd_pre": x["max_dd_pct"],
                      "sotto_positivi": sum(v > 0 for v in sp), "sotto": len(sp), "trade_3y": len(t["post"]), "vincenti_3y": round(100 * float((t["post"] > 0).mean())),
                      "tot_3y": tot(post), "cagr_3y": y["cagr_pct"], "sharpe_3y": y["sharpe"], "dd_3y": y["max_dd_pct"], "ultimo_anno": tot(r[ULTIMO]),
                      "tot_3y_costi_doppi": tot(q[POST]), "cagr_pre_costi_doppi": V.stat(q[PRE])["cagr_pct"],
                      "atr_medio_pre": round(float(t["pre"].mean()), 3), "t_pre": round(float(t["pre"].mean() / t["pre"].std(ddof=1) * len(t["pre"]) ** .5), 2),
                      "prezzo_3y": round(float((c.iloc[-1] / G["D"][s].close[:"2023-12-10"].iloc[-1] - 1) * 100), 1)})
    T = pd.DataFrame(righe)
    T["selezionato"] = (T.sharpe_pre > .3) & (T.sotto >= 3) & (T.sotto_positivi >= T.sotto - 1)
    T.to_csv(f"{repo}/risultati/rsi2_tutti.csv", index=False)
    pd.set_option("display.width", 320, "display.max_columns", 40)
    print(T.drop(columns=["nome"]).to_string(index=False))
    print("in guadagno: 3 anni", (T.tot_3y > 0).sum(), "| prima", (T.cagr_pre > 0).sum(), "| entrambi", ((T.tot_3y > 0) & (T.cagr_pre > 0)).sum(), "su", len(T),
          "| correlazione Sharpe prima/dopo", round(T.sharpe_pre.corr(T.sharpe_3y), 2), "di rango", round(T.sharpe_pre.rank().corr(T.sharpe_3y.rank()), 2))

    sel = list(T[T.selezionato].simbolo)
    gruppi = {"3 indici USA (di prima)": ["SPX500", "NAS100", "US30"], "Selezionati sui dati fino al 2023": sel, "Tutti i 17 indici": list(INDICI), "Tutti i 5 metalli": list(METALLI),
              "Tutte le 4 crypto": list(CRYPTO), "Indici + metalli": list(INDICI) + list(METALLI), "Tutto (26 CFD)": list(NOMI)}
    fin3 = [(a, a + pd.DateOffset(years=3) - pd.Timedelta(days=1)) for a in pd.date_range("2004-03-01", "2020-12-01", freq="QS-MAR")]
    pr, G["intenti"] = [], {}
    for n, ss in gruppi.items():
        W = {f: pd.concat([R[(s, f)] for s in ss], axis=1, sort=True).mean(axis=1) for f in (1.0, 2.0)}
        pre = W[1.0][PRE]
        k = 0.15 / (pre.std() * np.sqrt(252))
        r, q = k * W[1.0], k * W[2.0]
        x, y = V.stat(r[PRE]), V.stat(r[POST])
        w3 = [tot(r[a:b]) for a, b in fin3 if r.index[0] <= a]
        pr.append({"portafoglio": n, "strumenti": " ".join(ss), "rischio_trade_pct": round(100 * RISCHIO * k / len(ss), 2), "dal": pre.index[0].year, "cagr_pre": x["cagr_pct"], "sharpe_pre": x["sharpe"], "dd_pre": x["max_dd_pct"],
                   "tot_3y": tot(r[POST]), "cagr_3y": y["cagr_pct"], "sharpe_3y": y["sharpe"], "dd_3y": y["max_dd_pct"], "ultimo_anno": tot(r[ULTIMO]), "tot_3y_costi_doppi": tot(q[POST]),
                   "cagr_pre_costi_doppi": V.stat(q[PRE])["cagr_pct"], "finestre_3y": len(w3), "finestre_perdita_pct": round(100 * float(np.mean([v < 0 for v in w3]))) if len(w3) > 20 else None})
        G["intenti"][n] = [i for s in ss for i in O.intenti_periodo("RSI2", s, G["D"][s], B.sig_rsi2(G["D"][s]), RISCHIO * k / len(ss), V.T_SCELTA, O.FINE + pd.Timedelta(days=1))]
    P = pd.DataFrame(pr)
    P.to_csv(f"{repo}/risultati/rsi2_tutti_portafogli.csv", index=False)
    print(P.drop(columns="strumenti").to_string(index=False)); print("selezionati:", sel)

    lav = [(n, lv, p, O.FINE, "ultimo anno" if p == pd.Timestamp("2025-12-11") else "3 anni", cap) for n in gruppi for cap, lv in ((50.0, 1), (50.0, 2), (10000.0, 1))
           for p in O.PARTENZE + [pd.Timestamp("2025-12-11")]]
    with Pool(4) as p:
        W = pd.DataFrame(p.map(_conto, lav, 4))
    out = []
    for (cap, n, lv), g in W.groupby(["capitale", "portafoglio", "livello"], sort=False):
        a, u = g[g.periodo == "3 anni"], g[g.periodo == "ultimo anno"].iloc[0]
        b = a[a.inizio == O.INIZIO].iloc[0]
        out.append({"capitale": cap, "portafoglio": n, "livello": lv, "finale_3y": b.capitale_finale, "cagr_3y": b.rend_annuo_pct, "dd_3y": b.max_dd_pct, "trade": b.trade, "vincenti_pct": b.vincenti_pct,
                    "saltati": b.saltati, "costi": b.costi, "ultimo_anno": u.capitale_finale, "partenze_perdita": int((a.rend_annuo_pct < 0).sum()), "partenze": len(a), "partenze_forzate": int((a.forzate > 0).sum())})
    Z = pd.DataFrame(out)
    Z.to_csv(f"{repo}/risultati/rsi2_tutti_conto.csv", index=False)
    print(Z.to_string(index=False))


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2])
