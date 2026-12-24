"""Anti-martingala (piu' rischio dopo le vincite, meno dopo le perdite) sul conto unico da 50 EUR di conto_unico.py.

Le regole sono quelle di anti_martingala.py. La serie di vincite e perdite e' una sola per tutto il conto e conta i trade
gia' chiusi quando se ne apre uno nuovo. Si confrontano:
  * ultimo anno e 3 anni con gli 11 CFD in guadagno (scelti con il senno di poi) e ultimo anno con i 14 scelti a dicembre 2025
  * 72 conti di un anno, dal 2005 al 2022
  * ogni regola con la regola standard portata allo STESSO rischio medio: solo cosi' si vede se la regola aggiunge qualcosa

Uso: python scripts/conto_unico_anti.py <cartella_dati> <cartella_repo>      (circa 1 minuto; dopo conto_unico.py)"""
import os, sys
from multiprocessing import Pool
import numpy as np
import pandas as pd

sys.path.insert(0, os.path.dirname(__file__))
import anti_martingala as A  # noqa: E402
import backtest as B  # noqa: E402
import conto_unico as Q  # noqa: E402
import costs as K  # noqa: E402
import report_conto_unico_anti  # noqa: E402
import rsi2_tutti as R  # noqa: E402
import verifica_storica as V  # noqa: E402

G, CAP, CF, FZ = V.G, Q.CAP, "Capitale finale (€)", "Chiusure forzate ESMA"
REGOLE = {"Standard": None, "Paroli": A.VARIANTI["paroli"][1], "Progressiva": A.VARIANTI["progressiva"][1], "Completa": A.VARIANTI["completa"][1],
          "Difensiva": A.VARIANTI["difensiva"][1], "Curva del conto": A.VARIANTI["curva"][1]}
BASI = (0.01, 0.03)
STORIA = pd.date_range("2005-01-01", "2022-12-01", freq="QS")


def _gira(a):
    regola, base, gruppo, rischio, da, al, periodo = a
    m = Q.conto((gruppo, rischio, da, al, False), REGOLE[regola.split(" pari a ")[0]])
    return {"regola": regola, "base": base, "gruppo_breve": "14 scelti prima" if gruppo == G["n14"] else "11", "periodo": periodo, **m}


def riassumi(W):
    out = []
    for (r, b), g in W.groupby(["regola", "base"], sort=False):
        h = g[g.periodo == "storia"]
        d = {"regola": r, "base": b}
        for n, x in (("anno_11", g[(g.periodo == "anno") & (g.gruppo_breve == "11")]), ("anno_14", g[(g.periodo == "anno") & (g.gruppo_breve != "11")]), ("tre_11", g[g.periodo == "tre"])):
            x = x.iloc[0]
            d.update({n: x[CF], f"{n}_dd": x["Max drawdown"], f"{n}_forz": x[FZ], f"{n}_pf": x["Profit factor"], f"{n}_sharpe": x["Sharpe"], f"{n}_trade": x["Trade"], f"{n}_rischio": x["Rischio medio a trade"]})
        d.update(storia_n=len(h), storia_mediano=h[CF].median(), storia_medio=h[CF].mean(), storia_peggiore=h[CF].min(), storia_migliore=h[CF].max(), storia_perdita=(h[CF] < CAP).mean(),
                 storia_forzate=(h[FZ] > 0).mean(), storia_dd_mediano=h["Max drawdown"].median(), storia_rischio=h["Rischio medio a trade"].mean())
        out.append(d)
    return pd.DataFrame(out)


def dipendenza(simboli):
    """Le vincite seguono le vincite? Trade in multipli di ATR, costi inclusi, prima dell'11/12/2023 e dopo."""
    T = []
    for s in simboli:
        fin = K.finanziamento_annuo(s, G["D"][s].index)[0]
        for i in (x for x in G["intenti"] if x["sym"] == s):
            notti = (i["d_out"].normalize() - i["d_in"]).days
            net = (i["px_out"] - i["px_in"] - B.costo_lato(s, i["px_in"]) - B.costo_lato(s, i["px_out"]) - i["px_in"] * fin.asof(i["d_in"]) / 36500 * notti) / i["base"]
            T.append(dict(strat="RSI2", entrata=i["d_in"], uscita=i["d_out"].normalize(), giorni=notti, pnl=net, capitale_entrata=1.0, motivo="segnale"))
    T = pd.DataFrame(T).sort_values(["uscita", "entrata"], kind="stable")
    return {n: A.serie(t.to_dict("records")) for n, t in (("2005-2023", T[T.entrata < Q.TRE]), ("ultimi 3 anni", T[T.entrata >= Q.TRE]))}


def main(data, repo):
    X = pd.read_csv(f"{repo}/risultati/rsi2_ultimo_anno.csv", index_col=0)
    n11, n14 = Q.prepara(data, X)[:2]
    G["n14"] = n14
    def lavori(regola, base, rischio):
        return ([(regola, base, g, rischio, Q.ANNO, Q.FINE, "anno") for g in (n11, n14)] + [(regola, base, n11, rischio, Q.TRE, Q.FINE, "tre")]
                + [(regola, base, n11, rischio, a, a + pd.DateOffset(years=1) - pd.Timedelta(days=1), "storia") for a in STORIA])
    with Pool(4) as p:
        W = pd.DataFrame(p.map(_gira, [x for b in BASI for r in REGOLE for x in lavori(r, b, b)], 4))
        S = riassumi(W)
        # standard con lo stesso rischio medio che ogni regola ha usato davvero nei 72 conti (corretto per l'effetto del lotto minimo)
        lav = []
        for x in S[S.regola != "Standard"].itertuples():
            rif = S[(S.regola == "Standard") & (S.base == x.base)].iloc[0]
            lav += lavori(f"Standard pari a {x.regola}", x.base, round(x.base * x.storia_rischio / rif.storia_rischio, 5))
        W = pd.concat([W, pd.DataFrame(p.map(_gira, lav, 4))])
    S = riassumi(W)
    W.to_csv(f"{repo}/risultati/conto_unico_anti_conti.csv", index=False)
    S.to_csv(f"{repo}/risultati/conto_unico_anti.csv", index=False)
    pd.set_option("display.width", 300, "display.max_columns", 60)
    c = ["regola", "base", "anno_11", "anno_11_dd", "anno_11_forz", "anno_14", "anno_14_dd", "anno_14_forz", "tre_11", "tre_11_dd", "tre_11_forz", "storia_mediano", "storia_medio", "storia_peggiore", "storia_migliore", "storia_perdita", "storia_forzate", "storia_dd_mediano", "storia_rischio"]
    print(S[c].round(3).to_string(index=False))
    V.costi("pct")
    dip = dipendenza(G["gruppi"][n11])
    print(dip)
    report_conto_unico_anti.scrivi(S, dip, repo)


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2])
