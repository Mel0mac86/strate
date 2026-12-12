"""Metriche complete (conto, trade, mese per mese) delle configurazioni principali sul conto da 50 EUR.
Scrive METRICHE.md e risultati/metriche*.csv. Uso: python scripts/metriche.py <cartella_dati> <cartella_repo> [data_inizio AAAA-MM-GG]
Con data_inizio scrive METRICHE_DAL_<data>.md e risultati/metriche_dal_<data>*.csv (conto nuovo da 50 EUR da quella data)."""
import json, os, sys
import numpy as np
import pandas as pd

sys.path.insert(0, os.path.dirname(__file__))
import conto_50euro as C  # noqa: E402

LIV = {"Prudente": 1, "Medio": 2, "Aggressivo": 4}


def metriche_conto(eq, cap):
    r = eq.pct_change().fillna(0)
    anni = (eq.index[-1] - eq.index[0]).days / 365.25
    cagr = (eq.iloc[-1] / cap) ** (1 / anni) - 1 if eq.iloc[-1] > 0 else -1
    dd = eq / eq.cummax() - 1
    sotto = dd < 0
    durata, cur, inizio = 0, 0, None
    for g, s in sotto.items():
        if s:
            inizio = inizio or g
            durata = max(durata, (g - inizio).days)
        else:
            inizio = None
    mesi = eq.resample("ME").last().pct_change()
    mesi.iloc[0] = eq.resample("ME").last().iloc[0] / cap - 1
    neg = r[r < 0]
    return {
        "Capitale finale (€)": eq.iloc[-1], "Guadagno netto (€)": eq.iloc[-1] - cap,
        "Rendimento totale": eq.iloc[-1] / cap - 1, "Rendimento annuo composto (CAGR)": cagr,
        "Volatilità annua": r.std() * np.sqrt(252),
        "Sharpe": r.mean() / r.std() * np.sqrt(252) if r.std() > 0 else 0,
        # Sortino standard: deviazione al ribasso calcolata su tutti i giorni (rendimenti positivi contati come 0)
        "Sortino": r.mean() / np.sqrt((np.minimum(r, 0) ** 2).mean()) * np.sqrt(252) if len(neg) > 1 else 0,
        "Max drawdown": dd.min(), "Max drawdown (€)": (eq - eq.cummax()).min(),
        "Calmar (CAGR / max DD)": cagr / -dd.min() if dd.min() < 0 else np.inf,
        "Durata max drawdown (giorni)": durata, "Mesi positivi": (mesi > 0).mean(),
        "Mese migliore": mesi.max(), "Mese peggiore": mesi.min(),
        "Giorni con posizioni aperte": (r != 0).mean(),
    }


def metriche_trade(T):
    if len(T) == 0:
        return {"Trade": 0}
    p = T.pnl.values
    w, l = p[p > 0], p[p <= 0]
    seq, mx = 0, 0
    for x in p:
        seq = seq + 1 if x <= 0 else 0
        mx = max(mx, seq)
    lordo = p.sum() + T.costi.sum() + T.swap.sum()
    mesi = max((T.uscita.max() - T.entrata.min()).days / 30.44, 1)
    return {
        "Trade": len(p), "Trade al mese": len(p) / mesi, "Win rate": len(w) / len(p),
        "Profit factor": w.sum() / -l.sum() if l.sum() < 0 else np.inf,
        "Vincita media (€)": w.mean() if len(w) else 0, "Perdita media (€)": l.mean() if len(l) else 0,
        "Rapporto vincita/perdita": (w.mean() / -l.mean()) if len(w) and len(l) and l.mean() < 0 else np.inf,
        "Expectancy per trade (€)": p.mean(),
        "Expectancy per trade (% conto)": (T.pnl / T.capitale_entrata.replace(0, np.nan)).mean(),
        "Trade migliore (€)": p.max(), "Trade peggiore (€)": p.min(),
        "Max perdite consecutive": mx, "Durata media (giorni)": T.giorni.mean(),
        "Spread+slippage pagati (€)": T.costi.sum(), "Swap pagati (€)": T.swap.sum(),
        "Costi / guadagno lordo": (T.costi.sum() + T.swap.sum()) / lordo if lordo > 0 else np.nan,
    }


def fmt(k, v):
    if isinstance(v, (int, np.integer)) or k in ("Trade", "Max perdite consecutive", "Durata max drawdown (giorni)",
                                                 "Trade saltati", "Chiusure forzate ESMA"):
        return f"{int(v)}"
    if v is None or (isinstance(v, float) and np.isnan(v)):
        return "–"
    if np.isinf(v):
        return "∞"
    if "(€)" in k:
        return f"{v:,.2f} €".replace(",", "X").replace(".", ",").replace("X", ".")
    if k in ("Sharpe", "Sortino", "Profit factor", "Rapporto vincita/perdita", "Calmar (CAGR / max DD)",
             "Trade al mese", "Durata media (giorni)"):
        return f"{v:.2f}".replace(".", ",")
    return f"{v * 100:.1f}%".replace(".", ",")


def tabella(cols, righe):
    out = ["| Metrica | " + " | ".join(cols) + " |", "|---|" + "---|" * len(cols)]
    for k in righe[cols[0]]:
        out.append(f"| {k} | " + " | ".join(fmt(k, righe[c].get(k, np.nan)) for c in cols) + " |")
    return "\n".join(out)


def main(data, repo, inizio=None):
    D, V = C.costruisci(data)
    base = {s: next(iter(v.values())) for s, v in V.items()}
    R = C.RISCHIO_BASE
    tar = json.load(open(f"{repo}/risultati/conto_50euro_taratura_combinazioni.json"))
    combo = lambda ss, f=1.0: (lambda: [x for s in ss for x in base[s](R[s] * f)])
    tutte = ["S1", "S2", "S3", "S4"]
    GRUPPI = {
        "RSI(2) mean reversion su indici": combo(["S1"]),
        "Opening Range Breakout 30 min Nasdaq": combo(["S2"]),
        "ORB 30 min Nasdaq + take profit 1R (variante migliore)": lambda: V["S2"]["ORB 30 min + take profit 1R"](R["S2"]),
        "Trend following Donchian 55/20 oro e argento": combo(["S3"]),
        "Momentum 12 mesi multi-asset": combo(["S4"]),
        "Unite: RSI(2) + ORB + Trend, rischi sommati (consigliata)": combo(["S1", "S2", "S3"]),
        "Unite: tutte e 4, rischi sommati": combo(tutte),
        "Unite: tutte e 4, rischio totale uguale": combo(tutte, tar[" + ".join(C.NOMI[s] for s in tutte)]),
    }
    C.INIZIO = pd.Timestamp(inizio or C.B.PERIODO[0])
    suff = f"_dal_{C.INIZIO.date()}" if inizio else ""
    periodo = f"Periodo dal {C.INIZIO:%d/%m/%Y} al {C.FINE:%d/%m/%Y}, conto nuovo da 50 € aperto il primo giorno."
    md = ["# Metriche complete: conto da 50 €, broker con micro-lotti",
          "",
          periodo + " Prezzi OANDA, spread, slippage, swap, lotti minimi e margine ESMA reali,",
          "come in [CONTO_50_EURO.md](CONTO_50_EURO.md). Ogni profitto o perdita è **netto** di tutti i costi.",
          "Sharpe e Sortino sono calcolati sui rendimenti giornalieri, senza sottrarre il tasso privo di rischio.",
          "Un trade ancora aperto alla fine del test è valutato al prezzo di chiusura del 10/12/2026.",
          "",
          "> Non è una consulenza finanziaria: sono risultati passati di un backtest.",
          ""]
    tutte_righe, curve_cons, trade_cons = [], None, None
    for nome, fn in GRUPPI.items():
        cols = {}
        for liv, mult in LIV.items():
            conto = C.Conto(D, "micro", mult)
            eq = conto.esegui(fn())
            T = pd.DataFrame(conto.trades)
            m = {**metriche_conto(eq, C.CAPITALE), **metriche_trade(T),
                 "Trade saltati": conto.stat["saltati_minimo"] + conto.stat["saltati_margine"],
                 "Chiusure forzate ESMA": conto.stat["chiusure_forzate"]}
            cols[liv] = m
            tutte_righe.append({"configurazione": nome, "rischio": liv, **m})
            if nome.startswith("Unite: RSI(2) + ORB + Trend") and liv == "Medio":
                curve_cons, trade_cons = eq, T
        md += [f"## {nome}", "", tabella(list(LIV), cols), ""]
        print("ok", nome, flush=True)

    # dettaglio della configurazione consigliata
    md += ["## Configurazione consigliata (RSI(2) + ORB + Trend, rischio medio): il dettaglio", "",
           "### Contributo di ogni strategia", "",
           "| Strategia | Trade | Win rate | Profit factor | Vincita media | Perdita media | P&L netto | Swap pagati |",
           "|---|---|---|---|---|---|---|---|"]
    for s, g in trade_cons.groupby("strat"):
        mt = metriche_trade(g)
        md.append(f"| {C.NOMI[s]} | {mt['Trade']} | {fmt('Win rate', mt['Win rate'])} | "
                  f"{fmt('Profit factor', mt['Profit factor'])} | {fmt('(€)', mt['Vincita media (€)'])} | "
                  f"{fmt('(€)', mt['Perdita media (€)'])} | {fmt('(€)', g.pnl.sum())} | {fmt('(€)', g.swap.sum())} |")
    md += ["", "### Strumenti", "", "| Strumento | Trade | Win rate | P&L netto |", "|---|---|---|---|"]
    for s, g in trade_cons.groupby("sym"):
        md.append(f"| {s} | {len(g)} | {fmt('Win rate', (g.pnl > 0).mean())} | {fmt('(€)', g.pnl.sum())} |")
    mesi = curve_cons.resample("ME").last()
    rm = mesi.pct_change(); rm.iloc[0] = mesi.iloc[0] / C.CAPITALE - 1
    nomi_mesi = ["Gen", "Feb", "Mar", "Apr", "Mag", "Giu", "Lug", "Ago", "Set", "Ott", "Nov", "Dic"]
    md += ["", "### Rendimento mese per mese", "", "| Anno | " + " | ".join(nomi_mesi) + " | Anno | Saldo a fine anno |",
           "|---|" + "---|" * 14]
    for y in sorted(set(rm.index.year)):
        ry = rm[rm.index.year == y]
        celle = []
        for m in range(1, 13):
            v = ry[ry.index.month == m]
            celle.append(f"{v.iloc[0] * 100:+.1f}%".replace(".", ",") if len(v) else "")
        anno = (1 + ry).prod() - 1
        md.append(f"| {y} | " + " | ".join(celle) + f" | **{anno * 100:+.1f}%** | {fmt('(€)', mesi[mesi.index.year == y].iloc[-1])} |".replace(".", ",", 1))
    md += ["", "### Glossario", "",
           "- **CAGR**: rendimento annuo composto.",
           "- **Volatilità**: quanto oscilla il conto in un anno.",
           "- **Sharpe**: rendimento diviso per volatilità; sopra 1 è buono.",
           "- **Sortino**: come lo Sharpe, ma conta solo le oscillazioni al ribasso.",
           "- **Max drawdown**: la perdita massima da un picco del conto.",
           "- **Calmar**: CAGR diviso per il max drawdown.",
           "- **Profit factor**: somma dei guadagni divisa per la somma delle perdite; sopra 1 si guadagna.",
           "- **Expectancy**: guadagno medio per trade.",
           "- **Rapporto vincita/perdita**: vincita media divisa per perdita media.",
           "- **Trade saltati**: trade non eseguiti perché sotto il lotto minimo o senza margine sufficiente.", ""]
    open(f"{repo}/METRICHE{suff.upper()}.md", "w").write("\n".join(md))
    pd.DataFrame(tutte_righe).to_csv(f"{repo}/risultati/metriche{suff}.csv", index=False)
    trade_cons.to_csv(f"{repo}/risultati/metriche{suff}_trade_configurazione_consigliata.csv", index=False)


if __name__ == "__main__":
    main(*sys.argv[1:4])
