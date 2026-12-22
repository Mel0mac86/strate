"""Strategie CFD profittevoli negli ultimi 3 anni E nei 20 precedenti, al netto dei costi.

La selezione usa SOLO i dati fino al 10/12/2023; gli ultimi 3 anni servono da prova. Regola:
  Sharpe netto 2004-2023 > 0,3 e positivo in almeno 4 dei 5 sotto-periodi, con almeno 10 anni di dati.
(che RSI(2) sul Nasdaq fosse positivo nel 2004-2023 si sapeva gia' da verifica_storica.py: la prova non e' del tutto cieca)
Poi si dice quali delle selezionate hanno guadagnato anche dall'11/12/2023 al 10/12/2026.
Rischio: ogni strategia portata al 15% di volatilita' annua usando la volatilita' del 2004-2023 (niente dati futuri).
Costi: spread e slippage in % del prezzo come oggi, swap di ogni notte (costs.py).

Uso: python scripts/strategie_robuste.py <cartella_dati> <cartella_repo>     (circa 1 minuto)"""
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

SOTTO = [("2004-01-02", "2007-12-31"), ("2008-01-01", "2009-12-31"), ("2010-01-01", "2014-12-31"),
         ("2015-01-01", "2019-12-31"), ("2020-01-01", "2023-12-10")]
PRE, POST = slice("2004-01-02", "2023-12-10"), slice("2023-12-11", "2026-12-10")
DAILY = {
    "Trend Donchian 55/20 long+short": lambda d: B.sig_donchian(d, 55, 20),
    "Trend Donchian 55/20 solo long": lambda d: B.sig_donchian(d, 55, 20, True),
    "Trend Donchian 20/10 long+short": lambda d: B.sig_donchian(d, 20, 10),
    "Incrocio medie 50/200 long+short": lambda d: B.sig_ma_cross(d, 50, 200),
    "Filtro SMA200 solo long": B.sig_sma_filtro,
    "Momentum 12 mesi long+short": lambda d: B.sig_tsmom(d, 252),
    "Momentum 12 mesi solo long": lambda d: B.sig_tsmom(d, 252, True),
    "RSI(2) mean reversion": B.sig_rsi2,
    "Bollinger 20/2 mean reversion": B.sig_bollinger,
    "Compra e tieni (CFD con swap)": B.sig_buy_hold,
}
UNIVERSI = {"6 indici": B.INDICI, "3 indici USA": ["SPX500", "NAS100", "US30"], "metalli e petrolio": B.METALLI_ENERGIA,
            "4 valute": B.FOREX, "tutti i 14 CFD": B.TUTTI}
G = V.G


def _daily(sym):
    V.costi("pct")
    d = B.carica_daily(G["data"], sym)
    out = {}
    for n, f in DAILY.items():
        r, tr, _, _ = B.simula_daily(d, sym, f(d))
        out[(n, sym)] = r[r.index >= "2004-01-02"]
    return out


def _intra(sym):
    V.costi("pct")
    d = B.carica_daily(G["data"], sym)
    m5 = B.carica_5m(G["data"], sym, "America/New_York", dal="2003")
    out = {}
    for n, tl in (("ORB 15 minuti", B.trades_orb(m5, d, "09:30", 15, "16:00")), ("ORB 30 minuti", B.trades_orb(m5, d, "09:30", 30, "16:00")),
                  ("Overnight (16:00-9:30)", B.trades_overnight(m5, d))):
        r = B.simula_intraday(tl, d, sym)[0].reindex(d.index).fillna(0)
        out[(n, sym)] = r[r.index >= "2004-01-02"]
    return out


def _conto(a):
    """Conto da 50 EUR (micro-lotti, margine ESMA, chiusura forzata) dalla data `inizio` per la durata indicata."""
    nome, livello, inizio, fine, periodo, capitale = a
    V.costi("pct")
    C.INIZIO, C.FINE = inizio, fine
    conto = C.Conto(G["Dconto"], "micro", livello, capitale)
    it = []
    for x in G["intenti"][nome]:
        x = dict(x)
        if x["strat"].startswith("Momentum") and x["d_in"] < inizio < x["d_out"]:
            # il momentum tiene la posizione per mesi: chi parte a segnale attivo entra il primo giorno
            d = G["Dconto"][x["sym"]]
            i = d.index.searchsorted(inizio)
            x.update(d_in=d.index[i], px_in=float(d.open.iloc[i]), base=float(d.atr.iloc[i - 1]))
        if inizio <= x["d_in"] <= fine:
            it.append(x)
    eq = conto.esegui(it)
    chiusi = [t["pnl"] for t in conto.trades]
    return {"strategia": nome, "livello": livello, "periodo": periodo, "inizio": inizio, "capitale": capitale, **O.misura(eq, capitale), "costi": sum(t["costi"] + t["swap"] for t in conto.trades), "trade": len(chiusi),
            "vincenti_pct": round(100 * float(np.mean([x > 0 for x in chiusi])), 1) if chiusi else None,
            "saltati": conto.stat["saltati_minimo"] + conto.stat["saltati_margine"], "forzate": conto.stat["chiusure_forzate"]}


def conto50(T, repo):
    """Le selezionate con un solo tipo di strumento (indici USA) e la loro unione a meta' peso ciascuna."""
    USA = ["SPX500", "NAS100", "US30"]
    G["Dconto"] = {s: B.carica_daily(G["data"], s) for s in B.INDICI + ["EURUSD", "GBPUSD", "USDJPY"]}
    kk = T.set_index(["strategia", "mercato"]).k
    def it(n, ss, peso):
        out = []
        for s in ss:
            d = G["Dconto"][s]
            out += O.intenti_periodo(n, s, d, DAILY[n](d), B.RISK * kk[(n, "3 indici USA" if len(ss) == 3 else ss[0])] / len(ss) * peso,
                                     pd.Timestamp("2004-01-02"), O.FINE + pd.Timedelta(days=1))
        return out
    R2, MO = "RSI(2) mean reversion", "Momentum 12 mesi solo long"
    G["intenti"] = {"RSI(2) su S&P 500, Nasdaq, Dow": it(R2, USA, 1), "RSI(2) solo Nasdaq": it(R2, ["NAS100"], 1),
                    "Momentum 12 mesi Nasdaq": it(MO, ["NAS100"], 1),
                    "RSI(2) USA + Momentum Nasdaq": it(R2, USA, .5) + it(MO, ["NAS100"], .5)}
    lav = []
    for n in G["intenti"]:
        for cap, livelli in ((50.0, (1, 2)), (10000.0, (1,))):
            for lv in livelli:
                lav += [(n, lv, p, O.FINE, "2023-2026", cap) for p in O.PARTENZE] + [(n, lv, pd.Timestamp("2025-12-11"), O.FINE, "ultimo anno", cap)]
                lav += [(n, lv, p, p + pd.DateOffset(years=3) - pd.Timedelta(days=1), "2004-2023", cap)
                        for p in pd.date_range("2004-03-01", "2020-12-01", freq="6MS")]
    with Pool(4) as p:
        W = pd.DataFrame(p.map(_conto, lav, 4))
    out = []
    for (cap, n, lv), g in W.groupby(["capitale", "strategia", "livello"], sort=False):
        b = g[(g.periodo == "2023-2026") & (g.inizio == O.INIZIO)].iloc[0]
        a, h, u = g[g.periodo == "2023-2026"], g[g.periodo == "2004-2023"], g[g.periodo == "ultimo anno"].iloc[0]
        out.append({"capitale": cap, "strategia": n, "livello": lv, "costi_3y": round(b.costi, 2), "finale_3y": b.capitale_finale, "cagr_3y": b.rend_annuo_pct, "dd_3y": b.max_dd_pct, "trade": b.trade,
                    "vincenti_pct": b.vincenti_pct, "saltati": b.saltati, "ultimo_anno": u.capitale_finale, "partenze_mediana": a.rend_annuo_pct.median(),
                    "partenze_peggiore": a.rend_annuo_pct.min(), "partenze_perdita": int((a.rend_annuo_pct < 0).sum()), "partenze_forzate": int((a.forzate > 0).sum()),
                    "storico_n": len(h), "storico_mediana": round(h.rend_annuo_pct.median(), 1), "storico_peggiore": h.rend_annuo_pct.min(),
                    "storico_perdita_pct": round((h.rend_annuo_pct < 0).mean() * 100), "storico_forzate_pct": round((h.forzate > 0).mean() * 100), "storico_dd_peggiore": h.max_dd_pct.min()})
    out = pd.DataFrame(out)
    out.to_csv(f"{repo}/risultati/strategie_robuste_conto50.csv", index=False)
    print(out.T.to_string())


def main(data, repo):
    G["data"] = data
    prezzo = {s: B.carica_daily(data, s).close[V.T_SCELTA:V.T1].mean() for s in B.TUTTI}
    G["pct"] = {s: K.COSTO_LATO[s] / prezzo[s] if s in K.COSTO_LATO else K.COSTO_LATO_PCT[s] for s in B.TUTTI}
    R = {}
    with Pool(4) as p:
        a, b = p.map_async(_daily, B.TUTTI, 1), p.map_async(_intra, ["NAS100", "SPX500"], 1)
        for x in a.get() + b.get():
            R.update(x)
    serie = {(n, s): r for (n, s), r in R.items()}
    for n in DAILY:
        for u, ss in UNIVERSI.items():
            serie[(n, u)] = pd.concat([R[(n, s)] for s in ss], axis=1, sort=True).mean(axis=1)
    righe, curve = [], {}
    for (n, m), r in serie.items():
        r = r.dropna()
        pre, post = r[PRE], r[POST]
        attivi = pre[(pre != 0).cumsum() > 0]
        if len(attivi) < 2500 or pre.std() == 0:
            continue
        k = 0.15 / (attivi.std() * np.sqrt(252))
        sp = [O.sharpe(r[a:b]) for a, b in SOTTO if (r[a:b] != 0).sum() > 20]
        x, y = V.stat(k * attivi), V.stat(k * post)
        righe.append({"strategia": n, "mercato": m, "sharpe_2004_2023": x["sharpe"], "cagr_2004_2023": x["cagr_pct"], "dd_2004_2023": x["max_dd_pct"],
                      "sotto_periodi_positivi": sum(v > 0 for v in sp), "sotto_periodi": len(sp), "sharpe_3y": y["sharpe"], "cagr_3y": y["cagr_pct"],
                      "tot_3y_pct": round(float(((1 + k * post).prod() - 1) * 100), 1), "dd_3y": y["max_dd_pct"], "k": round(k, 2)})
        curve[(n, m)] = k * r
    T = pd.DataFrame(righe)
    T["selezionata"] = (T.sharpe_2004_2023 > 0.3) & (T.sotto_periodi_positivi >= T.sotto_periodi - 1) & (T.sotto_periodi >= 3)
    T = T.sort_values(["selezionata", "sharpe_2004_2023"], ascending=False)
    T.to_csv(f"{repo}/risultati/strategie_robuste.csv", index=False)
    pd.set_option("display.width", 260, "display.max_rows", 400)
    s = T[T.selezionata]
    print(s.to_string(index=False))
    print("provate", len(T), "| in guadagno negli ultimi 3 anni:", (T.tot_3y_pct > 0).sum(), "| selezionate", len(s), "| di queste in guadagno negli ultimi 3 anni", (s.tot_3y_pct > 0).sum())
    print("in guadagno negli ultimi 3 anni ma in perdita nel 2004-2023:", ((T.tot_3y_pct > 0) & (T.cagr_2004_2023 < 0)).sum())
    print("correlazione Sharpe pre/post", round(T.sharpe_2004_2023.corr(T.sharpe_3y), 2))
    print(T.sort_values("sharpe_3y", ascending=False).head(15).to_string(index=False))
    c = {n: curve[n] for n in (("RSI(2) mean reversion", "3 indici USA"), ("Momentum 12 mesi solo long", "NAS100"))}
    m = sum(c.values()) / 2
    print("unione 50/50:", V.stat(m[PRE]), V.stat(m[POST]), "correlazione", round(float(np.corrcoef(*[x[PRE] for x in c.values()])[0, 1]), 2))
    conto50(T, repo)


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2])
