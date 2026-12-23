"""Metriche dell'ultimo anno di RSI(2), conto nuovo da 50 EUR, sui CFD in guadagno negli ultimi 3 anni (risultati/rsi2_tutti.csv).
Ogni strumento ha il suo conto; poi due portafogli. Il Nikkei usa il contratto in yen (JP225Y): stessi prezzi, ma con 50 EUR quello
in dollari e' troppo grande e non aprirebbe nessun trade. Definizioni delle metriche: metriche.py.
Scrive RSI2_ULTIMO_ANNO.md, risultati/rsi2_ultimo_anno.csv e risultati/rsi2_ultimo_anno_trade.csv.

Uso: python scripts/rsi2_ultimo_anno.py <cartella_dati> <cartella_repo>      (pochi secondi)"""
import os, sys
import numpy as np
import pandas as pd

sys.path.insert(0, os.path.dirname(__file__))
import backtest as B  # noqa: E402
import conto_50euro as C  # noqa: E402
import costs as K  # noqa: E402
import metriche as M  # noqa: E402
import ottimizza as O  # noqa: E402
import rsi2_tutti as R  # noqa: E402
import verifica_storica as V  # noqa: E402

CAP, DA = 50.0, pd.Timestamp("2025-12-11")
G = V.G
YEN = "JP225Y"
C.MARGINE[YEN], C.QUOTA[YEN], C.BROKER["micro"]["min"][YEN] = 0.05, "JPY", 0.01
R.NOMI[YEN] = "Nikkei 225"


def conto(simboli, rischio):
    """Un conto da 50 EUR che opera sui simboli indicati con `rischio` del conto a trade su 1 ATR."""
    C.INIZIO, C.FINE = DA, O.FINE
    it = [i for s in simboli for i in O.intenti_periodo("RSI2", s, G["D"][s], B.sig_rsi2(G["D"][s]), rischio, V.T_SCELTA, O.FINE + pd.Timedelta(days=1)) if i["d_in"] >= DA]
    c = R.Conto(G["D"], "micro", 1, CAP)
    eq = c.esegui(it)
    eq = pd.concat([pd.Series({DA - pd.Timedelta(days=1): CAP}), eq])  # il calo si misura anche dal capitale iniziale
    T = pd.DataFrame(c.trades)
    m = {**M.metriche_conto(eq, CAP), **M.metriche_trade(T), "Trade saltati": c.stat["saltati_minimo"] + c.stat["saltati_margine"],
         "Chiusure forzate ESMA": c.stat["chiusure_forzate"], "Rischio medio a trade": float(np.mean([x[2] for x in c.rischio_pct])) if c.rischio_pct else np.nan}
    assert abs(T.pnl.sum() - m["Guadagno netto (€)"]) < 1e-6 if len(T) else m["Guadagno netto (€)"] == 0
    return m, T, eq


def report(X, P3, pos, repo):
    f = lambda v, d=1: "–" if pd.isna(v) else f"{100 * v + 0.0:+.{d}f}%".replace(".", ",").replace("-", "−")
    pc = lambda v, d=1: f(v, d).lstrip("+")
    e = lambda v: "–" if pd.isna(v) else f"{v + 0.0:.2f} €".replace(".", ",").replace("-", "−")
    n = lambda v: "–" if pd.isna(v) else "∞" if np.isinf(v) else f"{v + 0.0:.2f}".replace(".", ",").replace("-", "−")
    I = X.loc[pos].sort_values("Capitale finale (€)", ascending=False)
    su, giu = I[I["Guadagno netto (€)"] > 0], I[I["Guadagno netto (€)"] <= 0]
    grossi = I[I["Rischio medio a trade"] > 0.045]
    fuori = P3[(P3.tot_3y <= 0) & (P3.ultimo_anno > 0)]
    o = ["# RSI(2), ultimo anno con 50 €: i CFD in guadagno negli ultimi 3 anni", "",
         "**Periodo:** dall'11/12/2025 al 10/12/2026. **Costi:** spread, slippage e swap inclusi. Lotti minimi, margine ESMA e chiusura forzata simulati.", "",
         "> Non è una consulenza finanziaria: sono risultati passati di un backtest.", "",
         f"Sono i {len(I)} strumenti in guadagno sui 3 anni in [RSI2_TUTTI_CFD.md](RSI2_TUTTI_CFD.md). Ognuno ha un conto suo da 50 €, con rischio previsto del 3% a trade su 1 ATR.", "",
         f"**{len(su)} hanno guadagnato anche nell'ultimo anno, {len(giu)} hanno perso:** {', '.join(giu.Nome)}.", "",
         "## Metriche del conto", "", "| Strumento | Capitale finale | Rendimento | Calo max | Sharpe | Sortino | Mesi positivi | Rischio medio a trade | Trade saltati |", "|" + "---|" * 9]
    for x in I.to_dict("records"):
        o.append(f"| {x['Nome']} | **{e(x['Capitale finale (€)'])}** | {f(x['Rendimento totale'])} | {pc(x['Max drawdown'])} | {n(x['Sharpe'])} | {n(x['Sortino'])} | {round(13 * x['Mesi positivi'])} su 13 | {pc(x['Rischio medio a trade'])} | {x['Trade saltati']:.0f} |")
    o += ["", f"**Attenzione al rischio:** su {', '.join(grossi.Nome)} il lotto minimo è troppo grande per 50 €, quindi ogni trade ha rischiato fra {pc(grossi['Rischio medio a trade'].min(), 0)} e {pc(grossi['Rischio medio a trade'].max(), 0)} invece del 3%. Guadagni e cali di questi strumenti sono gonfiati.", "",
          "## Metriche dei trade", "", "| Strumento | Trade | Vincenti | Profit factor | Vincita media | Perdita media | Media a trade | Migliore | Peggiore | Perdite di fila | Durata media | Costi totali |", "|" + "---|" * 12]
    for x in I.to_dict("records"):
        perd = e(x["Perdita media (€)"]) if x["Win rate"] < 1 else "–"
        vin = e(x["Vincita media (€)"]) if x["Win rate"] > 0 else "–"
        o.append(f"| {x['Nome']} | {x['Trade']:.0f} | {pc(x['Win rate'], 0)} | {n(x['Profit factor'])} | {vin} | {perd} | {e(x['Expectancy per trade (€)'])} | {e(x['Trade migliore (€)'])} | {e(x['Trade peggiore (€)'])} | {x['Max perdite consecutive']:.0f} | {str(round(x['Durata media (giorni)'], 1)).replace('.', ',')} giorni | {e(x['Spread+slippage pagati (€)'] + x['Swap pagati (€)'])} |")
    o += ["", "\"∞\" vuol dire che non c'è stato nessun trade in perdita.", "", "## Insieme sullo stesso conto da 50 €", "",
          "| Portafoglio | Capitale finale | Rendimento | Calo max | Sharpe | Trade | Vincenti | Profit factor | Trade saltati | Rischio a trade: previsto / reale |", "|" + "---|" * 10]
    for k, x in X.drop(index=pos).to_dict("index").items():
        o.append(f"| {k} | **{e(x['Capitale finale (€)'])}** | {f(x['Rendimento totale'])} | {pc(x['Max drawdown'])} | {n(x['Sharpe'])} | {x['Trade']:.0f} | {pc(x['Win rate'], 0)} | {n(x['Profit factor'])} | {x['Trade saltati']:.0f} | {pc(x['Rischio previsto a trade'], 2)} / {pc(x['Rischio medio a trade'], 2)} |")
    o += ["", "## Limiti", "",
          "- **Scelta a posteriori:** gli strumenti sono scelti perché hanno guadagnato in 3 anni che comprendono anche questo. Chi avesse iniziato a dicembre 2025 non poteva conoscere questa lista.",
          f"- **Pochi trade:** da {I['Trade'].min():.0f} a {I['Trade'].max():.0f} per strumento. Con numeri così piccoli win rate, Sharpe e profit factor dicono poco: basta un trade per cambiarli.",
          "- **Nikkei:** ho usato il contratto in yen. Con quello in dollari 50 € non bastano: nessun trade aperto.",
          f"- **Esclusi:** {', '.join(fuori.nome)} hanno guadagnato nell'ultimo anno ({', '.join(f(v / 100) for v in fuori.ultimo_anno)} senza il vincolo del lotto minimo) ma sono in perdita sui 3 anni.",
          "- **Mesi:** sono 13 perché dicembre 2025 e dicembre 2026 sono parziali. Sharpe e Sortino sono annualizzati dai rendimenti giornalieri.", "",
          "Per riprodurre: `python scripts/rsi2_ultimo_anno.py dati/ .` L'elenco dei trade è in `risultati/rsi2_ultimo_anno_trade.csv`."]
    open(f"{repo}/RSI2_ULTIMO_ANNO.md", "w").write("\n".join(o) + "\n")
    print("\n".join(o))


def main(data, repo):
    P3 = pd.read_csv(f"{repo}/risultati/rsi2_tutti.csv").set_index("simbolo")
    pos = list(P3[P3.tot_3y > 0].sort_values("tot_3y", ascending=False).index)
    G["data"], G["D"] = data, {s: B.carica_daily(data, s)[:O.FINE] for s in list(R.NOMI) + R.CAMBI}
    G["pct"] = {s: K.COSTO_LATO[s] / G["D"][s].close[V.T_SCELTA:V.T1].mean() if s in K.COSTO_LATO else K.COSTO_LATO_PCT[s] for s in R.NOMI}
    V.costi("pct")
    dollari, _, _ = conto(["JP225"], R.RISCHIO)
    assert dollari["Trade"] == 0  # citato nel report
    ris, trade = {}, []
    for s in pos:
        m, T, _ = conto([YEN if s == "JP225" else s], R.RISCHIO)
        ris[s] = m
        trade.append(T.assign(nome=R.NOMI[s]))
    # portafogli: 15% di volatilita' annua prima dell'11/12/2023, come in rsi2_tutti.py
    for n, ss in (("I 16 insieme", pos), ("S&P 500, Nasdaq, Dow", ["SPX500", "NAS100", "US30"])):
        rr = pd.concat([R._uno((s, 1.0))[2] for s in ss], axis=1, sort=True).mean(axis=1)[R.PRE]
        rischio = R.RISCHIO * 0.15 / (rr.std() * np.sqrt(252)) / len(ss)
        for lv in (1, 2):
            ris[f"{n}, {lv}x"], T, _ = conto([YEN if s == "JP225" else s for s in ss], rischio * lv)
            ris[f"{n}, {lv}x"]["Rischio previsto a trade"] = rischio * lv
    X = pd.DataFrame(ris).T
    X.insert(0, "Nome", [R.NOMI.get(i, i) for i in X.index])
    X.to_csv(f"{repo}/risultati/rsi2_ultimo_anno.csv")
    TT = pd.concat(trade)
    TT.to_csv(f"{repo}/risultati/rsi2_ultimo_anno_trade.csv", index=False)
    pd.set_option("display.width", 330, "display.max_columns", 50)
    print(X.drop(columns="Nome").astype(float).round(3).T.to_string())
    print(TT.motivo.value_counts().to_dict(), "| 3 anni:", P3.loc[pos, "ultimo_anno"].to_dict())
    report(X, P3, pos, repo)


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2])
