"""Un solo conto da 50 EUR per tutti i CFD su cui RSI(2) e' in guadagno, a vari livelli di rischio per trade (su 1 ATR).

Gruppi:
  * "11 in guadagno": in guadagno nell'ultimo anno, dalla lista di rsi2_ultimo_anno.csv. Scelta con il senno di poi
  * "scelti a dicembre 2025": in guadagno nei 3 anni fino al 10/12/2025, cioe' quello che si poteva sapere all'inizio
  * "tutti i 26": nessuna scelta
Periodi: ultimo anno, 3 anni, e conti di un anno aperti ogni 3 mesi dal 2005 al dicembre 2022 (prima del periodo di scelta).

Uso: python scripts/conto_unico.py <cartella_dati> <cartella_repo>      (circa mezzo minuto)"""
import os, sys
from multiprocessing import Pool
import numpy as np
import pandas as pd

sys.path.insert(0, os.path.dirname(__file__))
import backtest as B  # noqa: E402
import conto_50euro as C  # noqa: E402
import costs as K  # noqa: E402
import metriche as M  # noqa: E402
import ottimizza as O  # noqa: E402
import rsi2_tutti as R  # noqa: E402
import rsi2_ultimo_anno as U  # noqa: E402  (registra il contratto in yen del Nikkei)
import verifica_storica as V  # noqa: E402

CAP, FINE, ANNO, TRE = 50.0, O.FINE, pd.Timestamp("2025-12-11"), pd.Timestamp("2023-12-11")
RISCHI = (0.005, 0.01, 0.02, 0.03, 0.05)
G = V.G


def conto(a, anti=None):
    gruppo, rischio, da, al, dettagli = a
    V.costi("pct")
    C.INIZIO, C.FINE = da, al
    ss = set(G["gruppi"][gruppo])
    it = [{**i, "rischio": rischio} for i in G["intenti"] if i["sym"] in ss and da <= i["d_in"] <= al]
    # bastano i prezzi del periodo (piu' un margine per i cambi): il conto si prepara molto piu' in fretta
    D = {s: G["D"][s][da - pd.Timedelta(days=30):al + pd.Timedelta(days=30)] for s in ss | set(R.CAMBI)}
    c = R.Conto({s: d for s, d in D.items() if len(d)}, "micro", 1, CAP)
    c.anti = anti
    eq = c.esegui(it)
    eq = pd.concat([pd.Series({da - pd.Timedelta(days=1): CAP}), eq])
    T = pd.DataFrame(c.trades)
    m = {"gruppo": gruppo, "rischio": rischio, "da": da, **M.metriche_conto(eq, CAP), **M.metriche_trade(T),
         "Saltati per lotto minimo": c.stat["saltati_minimo"], "Saltati per margine": c.stat["saltati_margine"], "Chiusure forzate ESMA": c.stat["chiusure_forzate"],
         "Rischio medio a trade": float(np.mean([x[2] for x in c.rischio_pct])) if c.rischio_pct else np.nan}
    if len(T):
        # posizioni aperte insieme: conteggio dei trade aperti giorno per giorno
        gg = eq.index[1:].values
        aperti = np.searchsorted(np.sort(T.entrata.values), gg, "right") - np.searchsorted(np.sort(T.uscita.values), gg, "right")
        m["Massimo di posizioni insieme"] = int(aperti.max())
    return (m, T, eq) if dettagli else m


def report(W, H, det, n11, nsc, undici, scelti, repo):
    f = lambda v, d=1: f"{100 * v + 0.0:+.{d}f}%".replace(".", ",").replace("-", "−")
    pc = lambda v, d=1: f(v, d).lstrip("+")
    e = lambda v: f"{v + 0.0:.2f} €".replace(".", ",").replace("-", "−")
    n = lambda v: "∞" if np.isinf(v) else f"{v + 0.0:.2f}".replace(".", ",").replace("-", "−")
    nomi = lambda ss: ", ".join(R.NOMI[s] for s in ss)
    w = lambda g, x, d=ANNO: W[(W.gruppo == g) & (W.rischio == x) & (W.da == d)].iloc[0]
    CF, FZ = "Capitale finale (€)", "Chiusure forzate ESMA"
    h = lambda x: H[(H.gruppo == n11) & (H.rischio == x)].iloc[0]
    # le frasi del testo valgono solo se restano vere queste condizioni
    assert w(n11, .03)[CF] == W[(W.gruppo == n11) & (W.da == ANNO)][CF].max() and w(nsc, .03)[CF] < CAP and w(nsc, .03)[FZ] == 1 and w("Tutti i 26 CFD", .03)[CF] < CAP
    assert h(.01).forzate_pct == 0 and h(.01).mediano < 60
    o = ["# Un solo conto da 50 € per tutti i CFD in guadagno", "",
         "**Strategia:** RSI(2), stesse regole ovunque. **Periodo:** dall'11/12/2025 al 10/12/2026. **Costi:** spread, slippage e swap inclusi, con lotti minimi, margine ESMA e chiusura forzata.", "",
         "> Non è una consulenza finanziaria: sono risultati passati di un backtest.", "",
         f"**Gli {len(undici)} strumenti:** {nomi(undici)}.", "", "## Ultimo anno, per livello di rischio", "",
         "| Rischio a trade | Capitale finale | Rendimento | Calo max | Sharpe | Trade | Vincenti | Profit factor | Trade saltati | Chiusure forzate |", "|" + "---|" * 10]
    for x in RISCHI:
        m = w(n11, x)
        o.append(f"| {pc(x)} | **{e(m[CF])}** | {f(m['Rendimento totale'])} | {pc(m['Max drawdown'])} | {n(m['Sharpe'])} | {m['Trade']} | {pc(m['Win rate'], 0)} | {n(m['Profit factor'])} | {m['Saltati per lotto minimo'] + m['Saltati per margine']} | {m[FZ]} |")
    o += ["", "Il 3% è il rischio usato nei conti separati di [RSI2_ULTIMO_ANNO.md](RSI2_ULTIMO_ANNO.md). Al 5% il margine finisce, scatta una chiusura forzata e il risultato peggiora.", "",
          "## Perché questi numeri sono troppo belli", "", "Gli 11 strumenti sono scelti **sapendo già** che avrebbero guadagnato in quest'anno. A dicembre 2025 si potevano conoscere solo i risultati passati. Stesso conto, stesso anno:", "",
          "| Rischio a trade | Gli 11 scelti con il senno di poi | " + nsc + " | Tutti i 26 CFD |", "|---|---|---|---|"]
    for x in RISCHI:
        o.append(f"| {pc(x)} | {e(w(n11, x)[CF])} | **{e(w(nsc, x)[CF])}**{' (chiusura forzata)' if w(nsc, x)[FZ] else ''} | {e(w('Tutti i 26 CFD', x)[CF])}{' (chiusura forzata)' if w('Tutti i 26 CFD', x)[FZ] else ''} |")
    o += ["", f"La colonna in grassetto usa gli strumenti in guadagno nei 3 anni fino al 10/12/2025: {nomi(scelti)}.", "",
          "## Gli stessi 11 strumenti negli anni passati", "", f"{h(.01).conti:.0f} conti da 50 € di un anno, uno ogni 3 mesi dal 2005 al 2022.", "",
          "| Rischio a trade | Capitale mediano dopo 1 anno | Peggiore | Migliore | Conti in perdita | Con chiusura forzata |", "|" + "---|" * 6]
    for x in RISCHI:
        y = h(x)
        o.append(f"| {pc(x)} | **{e(y.mediano)}** | {e(y.peggiore)} | {e(y.migliore)} | {pc(y.perdita_pct / 100, 0)} | {pc(y.forzate_pct / 100, 0)} |")
    o += ["", "Non tutti gli 11 strumenti esistevano nei primi anni: entrano quando ci sono i dati.", "", "## Ultimi 3 anni", "", "Conto aperto l'11/12/2023 con gli stessi 11 strumenti.", "",
          "| Rischio a trade | Capitale finale | Rend. annuo | Calo max | Trade | Chiusure forzate |", "|" + "---|" * 6]
    for x in RISCHI:
        m = w(n11, x, TRE)
        o.append(f"| {pc(x)} | **{e(m[CF])}** | {f(m['Rendimento annuo composto (CAGR)'])} | {pc(m['Max drawdown'])} | {m['Trade']} | {m[FZ]} |")
    (a, Ta, ea), (b, Tb, eb) = det[.01], det[.03]
    o += ["", "## Metriche complete dell'ultimo anno", "", "| Metrica | Rischio 1% | Rischio 3% |", "|---|---|---|"]
    fuori = ("gruppo", "rischio", "da", "Costi / guadagno lordo", "Giorni con posizioni aperte", "Durata max drawdown (giorni)")
    for k in a:
        if k not in fuori:
            o.append(f"| {k} | " + " | ".join(str(int(m[k])) if k.startswith(("Saltati", "Massimo di")) else M.fmt(k, m[k]).replace("-", "−") for m in (a, b)) + " |")
    o += ["", "## Mese per mese", "", "| Mese | Rischio 1% | Conto | Rischio 3% | Conto |", "|---|---|---|---|---|"]
    ma, mb = ea.resample("ME").last(), eb.resample("ME").last()
    ra, rb = (z / z.shift().fillna(CAP) - 1 for z in (ma, mb))
    for g in ma.index:
        o.append(f"| {g:%m/%Y} | {f(ra[g])} | {e(ma[g])} | {f(rb[g])} | {e(mb[g])} |")
    o += ["", "Dicembre 2025 e dicembre 2026 sono parziali.", "", "## Quanto ha portato ogni strumento", "", "| Strumento | Trade (1%) | Guadagno (1%) | Trade (3%) | Guadagno (3%) |", "|---|---|---|---|---|"]
    ga, gb = (T.groupby("sym").pnl.agg(["size", "sum"]) for T in (Ta, Tb))
    for s in gb.sort_values("sum", ascending=False).index:
        x = ga.loc[s] if s in ga.index else pd.Series({"size": 0, "sum": 0.0})
        o.append(f"| {R.NOMI[s]} | {x['size']:.0f} | {e(x['sum'])} | {gb.loc[s, 'size']:.0f} | {e(gb.loc[s, 'sum'])} |")
    o += ["", "## Limiti", "", "- **Strumenti legati fra loro:** gli indici scendono insieme, quindi più posizioni aperte vogliono dire più rischio totale, non più sicurezza.",
          "- **Risultato instabile:** con 50 € i lotti minimi decidono quali trade si aprono, quindi piccoli cambi di rischio spostano molto il risultato.",
          "- **Nessuno stop** e spread in parte stimati, come in [RSI2_TUTTI_CFD.md](RSI2_TUTTI_CFD.md). Il Nikkei usa il contratto in yen.", "",
          "Per riprodurre: `python scripts/conto_unico.py dati/ .`"]
    open(f"{repo}/CONTO_UNICO.md", "w").write("\n".join(o) + "\n")


def prepara(data, X):
    """Carica i prezzi e prepara gruppi e segnali in G. X = risultati/rsi2_ultimo_anno.csv."""
    N = [s for s in R.NOMI if s != U.YEN]
    undici = [s for s in N if s in X.index and X.loc[s, "Guadagno netto (€)"] > 0]
    G["data"], G["D"] = data, {s: B.carica_daily(data, s)[:FINE] for s in list(R.NOMI) + R.CAMBI}
    G["pct"] = {s: K.COSTO_LATO[s] / G["D"][s].close[V.T_SCELTA:V.T1].mean() if s in K.COSTO_LATO else K.COSTO_LATO_PCT[s] for s in R.NOMI}
    tot = {s: (1 + R._uno((s, 1.0))[2]["2022-12-11":"2025-12-10"]).prod() - 1 for s in N}
    scelti = [s for s in N if tot[s] > 0]
    yen = lambda ss: [U.YEN if s == "JP225" else s for s in ss]
    n11, nsc = f"Gli {len(undici)} in guadagno nell'ultimo anno", f"I {len(scelti)} in guadagno fino a dicembre 2025"
    G["gruppi"] = {n11: yen(undici), nsc: yen(scelti), "Tutti i 26 CFD": yen(N)}
    G["intenti"] = sorted((i for s in yen(N) for i in O.intenti_periodo("RSI2", s, G["D"][s], B.sig_rsi2(G["D"][s]), 1.0, pd.Timestamp("2005-01-01"), FINE + pd.Timedelta(days=1))),
                          key=lambda i: i["d_in"])
    return n11, nsc, undici, scelti


def main(data, repo):
    n11, nsc, undici, scelti = prepara(data, pd.read_csv(f"{repo}/risultati/rsi2_ultimo_anno.csv", index_col=0))
    storia = pd.date_range("2005-01-01", "2022-12-01", freq="QS")
    lav = [(g, r, ANNO, FINE, False) for g in G["gruppi"] for r in RISCHI] + [(g, r, TRE, FINE, False) for g in G["gruppi"] for r in RISCHI]
    lav += [(g, r, a, a + pd.DateOffset(years=1) - pd.Timedelta(days=1), False) for g in (n11, "Tutti i 26 CFD") for r in RISCHI for a in storia]
    with Pool(4) as p:
        W = pd.DataFrame(p.map(conto, lav, 4))
    W.to_csv(f"{repo}/risultati/conto_unico.csv", index=False)
    det = {x: conto((n11, x, ANNO, FINE, True)) for x in (0.01, 0.03)}
    pd.concat([T.assign(rischio=x) for x, (_, T, _) in det.items()]).to_csv(f"{repo}/risultati/conto_unico_trade.csv", index=False)
    pd.set_option("display.width", 250, "display.max_columns", 40, "display.max_colwidth", 45)
    col = ["gruppo", "rischio", "Capitale finale (€)", "Max drawdown", "Sharpe", "Trade", "Win rate", "Profit factor", "Saltati per lotto minimo", "Saltati per margine", "Chiusure forzate ESMA", "Rischio medio a trade", "Massimo di posizioni insieme"]
    print(nsc, scelti)
    for d in (ANNO, TRE):
        print(d.date()); print(W[W.da == d][col].round(3).to_string(index=False))
    H = W[W.da < TRE].groupby(["gruppo", "rischio"], sort=False).apply(lambda g: pd.Series({"conti": len(g), "mediano": g["Capitale finale (€)"].median(), "peggiore": g["Capitale finale (€)"].min(), "migliore": g["Capitale finale (€)"].max(),
        "perdita_pct": 100 * (g["Capitale finale (€)"] < CAP).mean(), "forzate_pct": 100 * (g["Chiusure forzate ESMA"] > 0).mean(), "dd_peggiore": 100 * g["Max drawdown"].min()}), include_groups=False).round(1).reset_index()
    H.to_csv(f"{repo}/risultati/conto_unico_storia.csv", index=False)
    print(H.to_string(index=False))
    report(W, H, det, n11, nsc, undici, scelti, repo)


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2])
