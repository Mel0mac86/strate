"""Metriche totali e anno per anno, dall'11/12/2003 al 10/12/2026, di due configurazioni di RSI(2) sul conto da 50 EUR:
la piu' redditizia dell'ultimo anno (11 CFD, 4% a trade) e la piu' solida (3 indici USA, 2% a trade). Vedi MASSIMO_ANNUO.md.
  A. conto unico: 50 EUR versati una volta sola, mai ricaricato
  B. conto nuovo da 50 EUR ogni 11 dicembre
Scrive TUTTI_GLI_ANNI.md e risultati/tutti_gli_anni_*.csv.   Uso: python scripts/tutti_gli_anni.py <dati> <repo>   (pochi secondi)"""
import os, sys
from multiprocessing import Pool
import numpy as np
import pandas as pd

sys.path.insert(0, os.path.dirname(__file__))
import backtest as B  # noqa: E402
import conto_unico as Q  # noqa: E402
import metriche as M  # noqa: E402
import ottimizza as O  # noqa: E402
import verifica_storica as V  # noqa: E402

G, CAP, FINE, DA = V.G, Q.CAP, Q.FINE, pd.Timestamp("2003-12-11")
CF, DD, FZ = "Capitale finale (€)", "Max drawdown", "Chiusure forzate ESMA"
ANNI = [pd.Timestamp(f"{a}-12-11") for a in range(2003, 2026)]
UN_ANNO = lambda a: a + pd.DateOffset(years=1) - pd.Timedelta(days=1)
CONF = {"Più redditizia (11 CFD, 4%)": 0.04, "Più solida (3 indici USA, 2%)": 0.02}


def _gira(a):
    nome, da, al = a
    return nome, da, al, Q.conto((nome, CONF[nome], da, al, True))


def per_anno(T, eq):
    """Metriche di ogni anno dentro il conto unico: rendimento sul capitale di inizio anno, trade contati alla chiusura."""
    out = []
    for a in ANNI:
        e = eq[(eq.index >= a - pd.Timedelta(days=6)) & (eq.index <= UN_ANNO(a))]
        i = e[e.index < a].iloc[-1] if (e.index < a).any() else CAP
        e = pd.concat([pd.Series({a - pd.Timedelta(days=1): i}), e[e.index >= a]])
        t = T[(T.uscita >= a) & (T.uscita < a + pd.DateOffset(years=1))]
        r = e.pct_change().fillna(0)
        w, l = t.pnl[t.pnl > 0].sum(), -t.pnl[t.pnl <= 0].sum()
        out.append({"da": a, "inizio": i, "fine": e.iloc[-1], "rendimento": e.iloc[-1] / i - 1, "calo_max": (e / e.cummax() - 1).min(), "sharpe": r.mean() / r.std() * 252 ** .5 if r.std() > 0 else 0,
                    "trade": len(t), "vincenti": (t.pnl > 0).mean() if len(t) else np.nan, "profit_factor": w / l if l > 0 else np.inf, "forzate": t[t.motivo.str.startswith("chiusura forzata")].uscita.nunique()})
    return pd.DataFrame(out)


def report(tot, anno, nuovi, repo):
    f = lambda v, d=1: "–" if pd.isna(v) else f"{100 * v + 0.0:+.{d}f}%".replace(".", ",").replace("-", "−")
    pc = lambda v, d=0: f(v, d).lstrip("+")
    e = lambda v: f"{v + 0.0:,.2f} €".replace(",", "X").replace(".", ",").replace("X", ".").replace("-", "−")
    n = lambda v: "∞" if np.isinf(v) else f"{v + 0.0:.2f}".replace(".", ",").replace("-", "−")
    n1, n2 = CONF
    (a, _, ea), (b, _, eb) = tot[n1], tot[n2]
    sp = G["D"]["SPX500"].close[:FINE]
    sp = sp[sp.index >= DA - pd.Timedelta(days=5)]
    sp = sp[sp.index >= sp.index[sp.index < DA][-1]]
    s50, anni = CAP * sp.iloc[-1] / sp.iloc[0], (sp.index[-1] - sp.index[0]).days / 365.25
    picco, fondo = ea.max(), ea[ea.idxmax():].min()
    x1, x2 = (nuovi[nuovi.configurazione == k].reset_index(drop=True) for k in CONF)
    versati = CAP * len(ANNI)
    # le frasi del testo valgono solo se restano vere queste condizioni
    assert a[CF] < CAP < b[CF] and a["Profit factor"] < 1 and b[FZ] == 0 and x1[CF].sum() > versati and b[CF] > s50
    o = ["# RSI(2) su tutti gli anni: metriche totali e anno per anno", "",
         f"**Periodo:** dall'11/12/2003 al 10/12/2026, {len(ANNI)} anni, cioè tutto lo storico utile (serve una media a 200 giorni). **Costi:** spread, slippage e swap inclusi, con lotti minimi, margine ESMA e chiusura forzata.", "",
         "> Non è una consulenza finanziaria: sono risultati passati di un backtest.", "",
         "- **Più redditizia:** la vincitrice dell'ultimo anno in [MASSIMO_ANNUO.md](MASSIMO_ANNUO.md), 11 CFD con il 4% del conto a trade.", "- **Più solida:** S&P 500, Nasdaq e Dow con il 2% a trade.", "",
         "## In breve", "",
         f"- **La più redditizia perde quasi tutto:** 50 € versati nel 2003 diventano **{e(a[CF])}**. Il conto era arrivato a {e(picco)}, poi è sceso fino a {e(fondo)}. Ha subito {a[FZ]} chiusure forzate.",
         f"- **La più solida cresce:** 50 € diventano **{e(b[CF])}**, {f(b['Rendimento annuo composto (CAGR)'])} l'anno, senza chiusure forzate, ma con un calo massimo del {pc(b[DD]).lstrip('−')}.",
         f"- **Per confronto,** l'S&P 500 comprato e tenuto, senza leva, costi e dividendi, porta 50 € a {e(s50)} ({f((s50 / CAP) ** (1 / anni) - 1)} l'anno) con un calo massimo del {pc((sp / sp.cummax() - 1).min()).lstrip('−')}.", "",
         "## Metriche totali", "", "Un solo conto: 50 € versati nel dicembre 2003, mai ricaricato.", "", f"| Metrica | {n1} | {n2} |", "|---|---|---|"]
    for k in a:
        if k not in ("gruppo", "rischio", "da", "Giorni con posizioni aperte", "Costi / guadagno lordo", "Expectancy per trade (% conto)"):
            o.append(f"| {k} | " + " | ".join(f"{int(m[k])}" if k.startswith(("Saltati", "Massimo di")) else M.fmt(k, m[k]).replace("-", "−") for m in (a, b)) + " |")
    o += ["", "## Anno per anno, conto unico", "", "Ogni anno va dall'11 dicembre al 10 dicembre. Il rendimento è sul capitale di inizio anno.", ""]
    for k in CONF:
        o += [f"### {k}", "", "| Anno | Capitale a fine anno | Rendimento | Calo max | Sharpe | Trade | Vincenti | Profit factor | Chiusure forzate |", "|" + "---|" * 9]
        for y in anno[k].itertuples():
            o.append(f"| {y.da.year}–{y.da.year + 1} | {e(y.fine)} | **{f(y.rendimento)}** | {pc(y.calo_max)} | {n(y.sharpe)} | {y.trade} | {pc(y.vincenti)} | {n(y.profit_factor)} | {y.forzate} |")
        g = anno[k]
        o += [f"| **Totale** | **{e(g.fine.iloc[-1])}** | **{f(tot[k][0]['Rendimento totale'])}** | {pc(tot[k][0][DD], 1)} | {n(tot[k][0]['Sharpe'])} | {g.trade.sum()} | {pc(tot[k][0]['Win rate'])} | {n(tot[k][0]['Profit factor'])} | {g.forzate.sum()} |", "",
              f"Anni in guadagno: {(g.rendimento > 0).sum()} su {len(g)}. Anno migliore {f(g.rendimento.max())}, peggiore {f(g.rendimento.min())}, mediano {f(g.rendimento.median())}.", ""]
    o += ["## Anno per anno, 50 € nuovi ogni anno", "", "Qui ogni 11 dicembre si riparte da 50 €, qualunque sia il risultato dell'anno prima.", "",
          f"| Anno | {n1} | Calo max | Trade | Vincenti | Profit factor | Chiusure forzate | {n2} | Calo max | Trade | Vincenti | Profit factor |", "|" + "---|" * 12]
    for y, z in zip(x1.to_dict("records"), x2.to_dict("records")):
        o.append(f"| {y['da'].year}–{y['da'].year + 1} | **{e(y[CF])}** | {pc(y[DD])} | {y['Trade']} | {pc(y['Win rate'])} | {n(y['Profit factor'])} | {y[FZ]} | **{e(z[CF])}** | {pc(z[DD])} | {z['Trade']} | {pc(z['Win rate'])} | {n(z['Profit factor'])} |")
    o += [f"| **Somma** | **{e(x1[CF].sum())}** | | {x1.Trade.sum()} | | | {x1[FZ].sum()} | **{e(x2[CF].sum())}** | | {x2.Trade.sum()} | | |", "",
          f"In tutto si versano {e(versati)}. La più redditizia ne restituisce {e(x1[CF].sum())}, ma {e(x1[CF].iloc[-1])} vengono dal solo ultimo anno, quello su cui è stata scelta: negli altri {len(ANNI) - 1} anni {e(versati - CAP)} diventano {e(x1[CF].iloc[:-1].sum())}. "
          f"Chiude in perdita {(x1[CF] < CAP).sum()} anni su {len(ANNI)}, la più solida {(x2[CF] < CAP).sum()}.", "", "## Limiti", "",
          "- **Scelte guardando questi stessi anni:** gli 11 CFD perché hanno guadagnato nel 2025–2026, i 3 indici USA al 2% perché sono i più stabili sul periodo. Dal vivo è prudente aspettarsi meno.",
          "- **Dati che partono dopo:** AEX dal 2008, IBEX dal 2017, Litecoin e H-Shares dal 2020–2021. Prima gli 11 CFD sono di meno.",
          "- **Costi del passato:** gli spread sono in percentuale come oggi. Vent'anni fa erano più alti e i micro-lotti da 0,01 non c'erano ovunque.", "- **Nessuno stop** nella strategia.", "",
          "Per riprodurre: `python scripts/tutti_gli_anni.py dati/ .`"]
    open(f"{repo}/TUTTI_GLI_ANNI.md", "w").write("\n".join(o) + "\n")


def main(data, repo):
    X = pd.read_csv(f"{repo}/risultati/rsi2_ultimo_anno.csv", index_col=0)
    n11 = Q.prepara(data, X)[0]
    n1, n2 = CONF
    G["gruppi"] = {n1: G["gruppi"][n11], n2: ["SPX500", "NAS100", "US30"]}
    V.costi("pct")
    G["intenti"] = sorted((i for s in G["gruppi"][n1] for i in O.intenti_periodo("RSI2", s, G["D"][s], B.sig_rsi2(G["D"][s]), 1.0, DA, FINE + pd.Timedelta(days=1))), key=lambda i: i["d_in"])
    with Pool(4) as p:
        R = p.map(_gira, [(n, DA, FINE) for n in CONF] + [(n, a, UN_ANNO(a)) for n in CONF for a in ANNI], 1)
    tot = {n: r for n, da, al, r in R if al == FINE and da == DA}
    anno = {n: per_anno(tot[n][1], tot[n][2]) for n in CONF}
    nuovi = pd.DataFrame([{"configurazione": n, "da": da, **r[0]} for n, da, al, r in R if not (al == FINE and da == DA)])
    for n in CONF:
        assert abs(anno[n].fine.iloc[-1] - tot[n][0][CF]) < 1e-9 and anno[n].trade.sum() == len(tot[n][1])
        assert abs((1 + anno[n].rendimento).prod() * CAP - tot[n][0][CF]) < 1e-6
    # gli stessi anni devono dare gli stessi numeri di massimo_annuo.py
    W = pd.read_csv(f"{repo}/risultati/massimo_annuo_anni.csv", parse_dates=["da"])
    for n, g in ((n1, n11), (n2, "S&P 500, Nasdaq, Dow")):
        v = W[(W.gruppo == g) & (W.regola == "Standard") & np.isclose(W.rischio, CONF[n])].set_index("da")[CF]
        d = (nuovi[nuovi.configurazione == n].set_index("da")[CF] - v).dropna().abs()
        print(n, "anni confrontati con massimo_annuo:", len(d), "differenza massima", round(d.max(), 4))
    pd.DataFrame({n: tot[n][0] for n in CONF}).to_csv(f"{repo}/risultati/tutti_gli_anni_totale.csv")
    pd.concat([anno[n].assign(configurazione=n) for n in CONF]).to_csv(f"{repo}/risultati/tutti_gli_anni_conto_unico.csv", index=False)
    nuovi.to_csv(f"{repo}/risultati/tutti_gli_anni_conti_nuovi.csv", index=False)
    pd.set_option("display.width", 250, "display.max_columns", 40)
    print(pd.DataFrame({n: tot[n][0] for n in CONF}).to_string())
    for n in CONF:
        print(n); print(anno[n].assign(da=anno[n].da.dt.year).round(3).to_string(index=False))
        x = nuovi[nuovi.configurazione == n]
        print(x[["da", CF, DD, FZ, "Trade", "Win rate", "Profit factor", "Sharpe"]].assign(da=x.da.dt.year).round(3).to_string(index=False))
    report(tot, anno, nuovi, repo)


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2])
