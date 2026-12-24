"""Quale configurazione del conto unico da 50 EUR (RSI(2)) guadagna di piu' in un anno, e cosa fa negli altri anni?

  1. griglia: gruppo di CFD x regola di rischio x rischio a trade, sull'ultimo anno (11/12/2025 - 10/12/2026)
  2. le stesse configurazioni su 21 anni separati (dall'11 dicembre di ogni anno, 2005-2025), sempre ripartendo da 50 EUR.
     "crescita media" = media geometrica: il rendimento annuo che si avrebbe reinvestendo di anno in anno
  3. la vincitrice dell'ultimo anno: partenze spostate, costi doppi, un solo strumento in meno
  4. scelta onesta: ogni anno la configurazione migliore negli anni PRECEDENTI, applicata all'anno dopo

Uso: python scripts/massimo_annuo.py <cartella_dati> <cartella_repo>      (circa 1 minuto)"""
import os, sys
from multiprocessing import Pool
import numpy as np
import pandas as pd

sys.path.insert(0, os.path.dirname(__file__))
import conto_unico as Q  # noqa: E402
import rsi2_tutti as R  # noqa: E402
import verifica_storica as V  # noqa: E402
from conto_unico_anti import REGOLE  # noqa: E402

G, CAP, CF, FZ, DD = V.G, Q.CAP, "Capitale finale (€)", "Chiusure forzate ESMA", "Max drawdown"
GRIGLIA = (0.005, 0.01, 0.015, 0.02, 0.025, 0.03, 0.035, 0.04, 0.05)
ANNI = [pd.Timestamp(f"{a}-12-11") for a in range(2005, 2026)]
UN_ANNO = lambda a: a + pd.DateOffset(years=1) - pd.Timedelta(days=1)


def _gira(a):
    gruppo, regola, rischio, da, al, prova, fattore = a
    pct = G["pct"]
    G["pct"] = {s: v * fattore for s, v in pct.items()}
    try:
        m = Q.conto((gruppo, rischio, da, al, False), REGOLE[regola])
    finally:
        G["pct"] = pct
    return {"gruppo": gruppo, "regola": regola, "rischio": rischio, "da": da, "prova": prova, **{k: m.get(k) for k in (CF, DD, FZ, "Trade", "Win rate", "Profit factor", "Sharpe")}}


def main(data, repo):
    X = pd.read_csv(f"{repo}/risultati/rsi2_ultimo_anno.csv", index_col=0)
    n11, n14 = Q.prepara(data, X)[:2]
    G["gruppi"]["S&P 500, Nasdaq, Dow"] = ["SPX500", "NAS100", "US30"]
    G["gruppi"]["S&P 500 e Nikkei"] = ["SPX500", "JP225Y"]
    conf = [(n11, r, x) for r in REGOLE for x in GRIGLIA] + [(g, "Standard", x) for g in ("S&P 500, Nasdaq, Dow", "S&P 500 e Nikkei", "Tutti i 26 CFD") for x in GRIGLIA]
    with Pool(4) as p:
        W = pd.DataFrame(p.map(_gira, [(*c, a, UN_ANNO(a), "anni", 1.0) for c in conf for a in ANNI], 8))
        T = W.pivot_table(index=["gruppo", "regola", "rischio"], columns="da", values=CF, sort=False)
        F = W.pivot_table(index=["gruppo", "regola", "rischio"], columns="da", values=FZ, sort=False)
        S = pd.DataFrame({"ultimo_anno": T[Q.ANNO], "ultimo_dd": W[W.da == Q.ANNO].set_index(["gruppo", "regola", "rischio"])[DD], "crescita_media": np.exp(np.log(T.clip(lower=.01) / CAP).mean(axis=1)) - 1,
                          "mediano": T.median(axis=1), "medio": T.mean(axis=1), "peggiore": T.min(axis=1), "migliore": T.max(axis=1), "anni_perdita": (T < CAP).sum(axis=1), "anni_forzata": (F > 0).sum(axis=1),
                          "crescita_senza_ultimi3": np.exp(np.log(T[[a for a in ANNI if a < Q.TRE]].clip(lower=.01) / CAP).mean(axis=1)) - 1})
        vinc = S.ultimo_anno.idxmax()
        g, r, x = vinc
        # partenza spostata di 1-20 giorni di borsa, stessa fine; costi doppi; senza uno strumento alla volta; 14 CFD scelti prima
        giorni = [d for d in G["D"]["SPX500"][Q.ANNO:].index[1:21]]
        lav = [(g, r, x, d, Q.FINE, "partenza spostata", 1.0) for d in giorni] + [(g, r, x, Q.ANNO, Q.FINE, "costi doppi", 2.0), (n14, r, x, Q.ANNO, Q.FINE, "14 scelti a dicembre 2025", 1.0), (g, r, x, Q.TRE, Q.FINE, "3 anni di fila", 1.0)]
        for y in (x - .0025, x + .0025):
            lav.append((g, r, round(y, 4), Q.ANNO, Q.FINE, f"rischio {100 * y:.2f}%", 1.0))
        for s in G["gruppi"][g]:
            G["gruppi"][f"senza {R.NOMI[s]}"] = [z for z in G["gruppi"][g] if z != s]
            lav.append((f"senza {R.NOMI[s]}", r, x, Q.ANNO, Q.FINE, f"senza {R.NOMI[s]}", 1.0))
    with Pool(4) as p:
        E = pd.DataFrame(p.map(_gira, lav, 2))
    # scelta onesta: dal 2010, configurazione con la crescita media piu' alta negli anni gia' finiti
    L, righe = np.log(T.clip(lower=.01) / CAP), []
    for i in range(5, len(ANNI)):
        c = L[ANNI[:i]].mean(axis=1).idxmax()
        righe.append({"da": ANNI[i], "gruppo": c[0], "regola": c[1], "rischio": c[2], "finale": T.loc[c, ANNI[i]]})
    H = pd.DataFrame(righe)
    S.reset_index().to_csv(f"{repo}/risultati/massimo_annuo.csv", index=False)
    W.to_csv(f"{repo}/risultati/massimo_annuo_anni.csv", index=False)
    E.to_csv(f"{repo}/risultati/massimo_annuo_prove.csv", index=False)
    H.to_csv(f"{repo}/risultati/massimo_annuo_scelta_onesta.csv", index=False)
    pd.set_option("display.width", 260, "display.max_columns", 40, "display.max_rows", 200)
    print(S.sort_values("ultimo_anno", ascending=False).head(12).round(3).to_string()); print(S.sort_values("crescita_media", ascending=False).head(12).round(3).to_string())
    print("vincitrice", vinc); print(W[(W.gruppo == g) & (W.regola == r) & (W.rischio == x)].drop(columns=["gruppo", "regola", "prova"]).round(3).to_string(index=False))
    print(E.drop(columns=["gruppo", "regola"]).round(3).to_string(index=False)); print(H.to_string(index=False)); print("scelta onesta, crescita media", np.exp(np.log(H.finale / CAP).mean()) - 1)
    return S, W, E, H, vinc


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2])
