"""RSI(2) solo su indici e metalli in guadagno netto negli ultimi 3 anni (risultati/rsi2_tutti.csv), con metriche complete.

  1. ogni strumento da solo: conto da 50 e da 1.000 EUR, 2% di rischio a trade, 3 anni e ultimo anno
  2. tutti insieme su un conto: gruppi, rischi 0,5-3%, 50 / 1.000 / 10.000 EUR; 3 anni, ultimo anno, 23 anni
  3. partenze ogni 3 mesi dal 2004 (conti da 1 e 3 anni) e costi tripli
  4. le altre strategie giornaliere sugli stessi strumenti, a parita' di volatilita'
Il gruppo "Scelti a fine 2023" usa solo gli strumenti in guadagno PRIMA del periodo di prova: e' il confronto senza senno di poi.

Uso: python scripts/indici_metalli.py <cartella_dati> <cartella_repo>   (circa 1 minuto)"""
import os, sys
from multiprocessing import Pool
import numpy as np
import pandas as pd

sys.path.insert(0, os.path.dirname(__file__))
import backtest as B  # noqa: E402
import conto_unico as Q  # noqa: E402
import costs as K  # noqa: E402
import ottimizza as O  # noqa: E402
import rsi2_tutti as R  # noqa: E402
import rsi2_ultimo_anno as U  # noqa: E402
import strategie_robuste as S  # noqa: E402
import verifica_storica as V  # noqa: E402

G, FINE = V.G, O.FINE
DA, TRE, ANNO = pd.Timestamp("2003-12-11"), pd.Timestamp("2023-12-11"), pd.Timestamp("2025-12-11")
STRAT = [n for n in S.DAILY if not n.startswith("Compra e tieni")]   # quel segnale parte prima dell'ATR e in simula_daily non apre mai
yen = lambda ss: [U.YEN if s == "JP225" else s for s in ss]


def _gira(a):
    prova, gruppo, rischio, da, al, cap, fattore = a
    Q.CAP = cap
    vero = V.costi
    V.costi = lambda modo, f=1.0: vero(modo, fattore)
    try:
        m, T, eq = Q.conto((gruppo, rischio, da, al, True))
    finally:
        V.costi = vero
    m.update(prova=prova, capitale=cap, al=al, costi=fattore)
    tieni = prova == "gruppo"
    return m, (T if tieni else None), (eq if tieni else None)


def _strategia(a):
    n, s = a
    V.costi("pct")
    d = G["D"][s]
    r = B.simula_daily(d, s, S.DAILY[n](d))[0]
    return n, s, r[(r.index >= "2004-01-02") & (np.arange(len(r)) >= 200)]


def main(data, repo):
    P = pd.read_csv(f"{repo}/risultati/rsi2_tutti.csv").set_index("simbolo")
    P = P[P.tipo.isin(["indici", "metalli"])]
    prof = list(P[P.tot_3y > 0].index)
    gruppi = {"Profittevoli": prof, "Solo indici": [s for s in prof if s in R.INDICI], "Solo metalli": [s for s in prof if s in R.METALLI],
              "Profittevoli anche prima": [s for s in prof if P.cagr_pre[s] > 0], "Scelti a fine 2023": list(P[P.cagr_pre > 0].index), "3 indici USA": ["SPX500", "NAS100", "US30"]}
    usati = sorted({s for ss in gruppi.values() for s in ss})
    G["D"] = {s: B.carica_daily(data, s)[:FINE] for s in set(usati) | set(yen(usati)) | set(R.CAMBI)}
    G["pct"] = {s: K.COSTO_LATO[s] / G["D"][s].close[V.T_SCELTA:V.T1].mean() if s in K.COSTO_LATO else K.COSTO_LATO_PCT[s] for s in G["D"] if s in R.NOMI}
    G["gruppi"] = {**{n: yen(ss) for n, ss in gruppi.items()}, **{s: yen([s]) for s in prof}}
    G["intenti"] = sorted((i for s in yen(usati) for i in O.intenti_periodo("RSI2", s, G["D"][s], B.sig_rsi2(G["D"][s]), 1.0, DA, FINE + pd.Timedelta(days=1))), key=lambda i: i["d_in"])

    lav = [("gruppo", g, r, da, FINE, c, 1.0) for g in gruppi for r in (.005, .01, .02, .03) for da in (TRE, ANNO) for c in (50.0, 1000.0, 10000.0)]
    lav += [("gruppo", g, r, DA, FINE, c, 1.0) for g in ("Profittevoli", "3 indici USA") for r in (.005, .01, .02) for c in (50.0, 10000.0)]
    lav += [("costi", "Profittevoli", r, TRE, FINE, c, 3.0) for r in (.005, .01, .02) for c in (50.0, 1000.0, 10000.0)]
    lav += [("singolo", s, .02, da, FINE, c, 1.0) for s in prof for da in (TRE, ANNO) for c in (50.0, 1000.0, 10000.0)]
    for anni in (1, 3):
        for a in pd.date_range(DA, TRE, freq=pd.DateOffset(months=3)):
            al = a + pd.DateOffset(years=anni) - pd.Timedelta(days=1)
            if al < TRE:
                lav += [(f"partenze {anni}", "Profittevoli", r, a, al, 10000.0, 1.0) for r in (.005, .01, .02)]
    lav.sort(key=lambda x: -(x[4] - x[3]).days * len(G["gruppi"][x[1]]))
    with Pool(4) as p:
        a = p.map_async(_gira, lav, 1)
        b = p.map_async(_strategia, [(n, s) for n in STRAT for s in prof], 4)
        ris, st = a.get(), b.get()
    W = pd.DataFrame([x[0] for x in ris])
    W.to_csv(f"{repo}/risultati/indici_metalli.csv", index=False)
    # controllo: la somma dei trade e' il guadagno del conto
    for m, T, eq in ris:
        if T is not None and len(T):
            assert abs(T.pnl.sum() - m["Guadagno netto (€)"]) < 1e-6 * m["capitale"], m
    pd.concat([T.assign(gruppo=m["gruppo"], rischio=m["rischio"], da=m["da"], capitale=m["capitale"]) for m, T, _ in ris if T is not None and m["gruppo"] == "Profittevoli" and m["da"] != DA]).to_csv(f"{repo}/risultati/indici_metalli_trade.csv", index=False)
    eq = {(m["rischio"], m["capitale"], m["da"].year): e for m, _, e in ris if e is not None and m["gruppo"] == "Profittevoli"}
    anni = pd.DataFrame({f"{100 * r:g}%|{c:g}": (lambda y: y / y.shift().fillna(c) - 1)(e[DA:].resample("YE").last()) for (r, c, a), e in eq.items() if a == 2003})
    anni.index = anni.index.year.rename("anno")
    anni.to_csv(f"{repo}/risultati/indici_metalli_anni.csv")

    # altre strategie: media a parti uguali, 15% di volatilita' annua misurata prima dell'11/12/2023
    righe = []
    for n in STRAT:
        for g in ("Profittevoli", "Solo indici", "Solo metalli"):
            r = pd.concat([x for m, s, x in st if m == n and s in gruppi[g]], axis=1, sort=True).mean(axis=1)
            r = r * .15 / (r[S.PRE].std() * np.sqrt(252))
            x, y, z = V.stat(r[S.PRE]), V.stat(r[S.POST]), r[ANNO:FINE]
            righe.append({"strategia": n, "gruppo": g, "tot_3y": float((1 + r[S.POST]).prod() - 1), "cagr_3y": y["cagr_pct"] / 100, "sharpe_3y": y["sharpe"], "dd_3y": y["max_dd_pct"] / 100, "ultimo_anno": float((1 + z).prod() - 1),
                          "cagr_pre": x["cagr_pct"] / 100, "sharpe_pre": x["sharpe"], "dd_pre": x["max_dd_pct"] / 100})
    Z = pd.DataFrame(righe)
    Z.to_csv(f"{repo}/risultati/indici_metalli_strategie.csv", index=False)

    pd.set_option("display.width", 260, "display.max_columns", 40, "display.max_rows", 400)
    c = ["gruppo", "rischio", "capitale", "da", "Capitale finale (€)", "Rendimento annuo composto (CAGR)", "Max drawdown", "Sharpe", "Trade", "Win rate", "Profit factor", "Saltati per lotto minimo", "Saltati per margine", "Chiusure forzate ESMA", "Massimo di posizioni insieme", "Rischio medio a trade"]
    for n, ss in gruppi.items():
        print(n, len(ss), [R.NOMI[s] for s in ss])
    for k in ("gruppo", "costi", "singolo"):
        print(k); print(W[W.prova == k].sort_values(["capitale", "da", "gruppo", "rischio"])[c].round(3).to_string(index=False))
    h = W[W.prova.str.startswith("partenze")]
    print(h.groupby(["prova", "rischio"]).agg(n=("rischio", "size"), med=(c[5], "median"), mi=(c[5], "min"), ma=(c[5], "max"), perd=(c[5], lambda v: (v < 0).mean()), dd=(c[6], "min"), forz=(c[13], lambda v: (v > 0).mean())).round(3))
    print(anni.round(3).to_string()); print(Z.round(3).to_string(index=False))


if __name__ == "__main__":
    main(*sys.argv[1:3])
