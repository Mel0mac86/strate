"""Scrive PROFIT_FACTOR.md dai risultati di cerca_pf.py e pf_conto.py. Uso: python scripts/report_pf.py <cartella_dati> <cartella_repo>"""
import os, sys
import pandas as pd

sys.path.insert(0, os.path.dirname(__file__))
import backtest as B  # noqa: E402
import cerca_pf as P  # noqa: E402
import metriche as M  # noqa: E402
from pf_conto import STRAT  # noqa: E402

data, repo = sys.argv[1:3]
W, X, N, Y = (pd.read_csv(f"{repo}/risultati/cerca_pf{s}.csv") for s in ("", "_conto", "_vicini", "_anni"))
n2 = lambda v: "infinito" if v == float("inf") else "–" if pd.isna(v) else f"{v:.2f}".replace(".", ",").replace("-", "−")
pc = lambda v, d=0: "–" if pd.isna(v) else f"{100 * v + 0.0:.{d}f}%".replace(".", ",").replace("-", "−")
e = lambda v: (f"{v:,.2f} €" if abs(v) < 1000 else f"{v:,.0f} €").replace(",", "X").replace(".", ",").replace("X", ".").replace("-", "−")
mg = lambda v: f"{v:,.0f}".replace(",", ".")
CF, CA, DD, FZ, PF = "Capitale finale (€)", "Rendimento annuo composto (CAGR)", "Max drawdown", "Chiusure forzate ESMA", "Profit factor"
T5, DA = "2021-12-11", "2004-12-11"
r = lambda k: W[(W.strategia == STRAT[k][0]) & (W.mercato == {"A": "Nasdaq 100", "B": "S&P 500 + Nasdaq", "C": "Tutti i 17 indici"}[k])].iloc[0]
g = lambda k, ri, da=T5, cap=50: X[(X.strategia == k) & (X.rischio == ri) & (X.da == da) & (X.capitale == cap)].iloc[0]
A, BB, CC = r("A"), r("B"), r("C")
buone = W[W.trade >= P.MIN].sort_values("pf", ascending=False)
S = W[~W.mercato.isin(P.GRUPPI) & (W.trade_10_5 >= 30) & (W.trade >= 20)].sort_values("pf_10_5", ascending=False)
vic = N[N.soglia.between(12, 20) & N.media.between(75, 150)].pf
# le frasi del testo valgono solo se restano vere queste condizioni
assert buone.iloc[0].equals(A) and W[W.trade >= 100].sort_values("pf", ascending=False).iloc[0].equals(BB)
assert g("A", .01).Trade == 0 and all(g("B", x, d)[FZ] == 0 for x in (.02, .04) for d in (T5, DA)) and g("C", .02, "2023-12-11")[FZ] == 1
px = B.carica_daily(data, "NAS100").close[:"2026-12-10"].iloc[-1]
o = ["# La strategia con il profit factor più alto negli ultimi 5 anni", "", "**Periodo:** 11/12/2021 – 10/12/2026. **Costi:** spread, slippage e swap inclusi.", "",
     "> Non è una consulenza finanziaria: sono risultati passati di un backtest.", "",
     "Il profit factor (PF) è la somma dei guadagni divisa per la somma delle perdite: sopra 1 la strategia guadagna.", "", "## In breve", "",
     f"- **PF più alto: {n2(A.pf)}.** È RSI(2) sul Nasdaq 100, solo acquisti: {A.trade} trade, {pc(A.vincenti)} vincenti, {A.anni_positivi} anni positivi su 5. Negli anni prima (2004–2021) il suo PF era {n2(A.pf_prima)}.",
     f"- **PF più alto con almeno 100 trade: {n2(BB.pf)}.** È quasi la stessa regola su Nasdaq 100 e S&P 500: {BB.trade} trade, {pc(BB.vincenti)} vincenti. Prima il PF era {n2(BB.pf_prima)}: è la più affidabile delle due.",
     f"- **PF alto non vuol dire più soldi:** su un conto da 50 € con rischio 2% la prima arriva a {e(g('A', .02)[CF])}, la seconda a {e(g('B', .02)[CF])}.", "",
     "## Le regole", "", "I segnali si leggono alla chiusura giornaliera (17:00 di New York) e si opera all'apertura dopo. Nessuno stop.", "",
     "| | Strategia A (PF più alto) | Strategia B (più trade) |", "|---|---|---|", "| Strumenti | Nasdaq 100 | Nasdaq 100 e S&P 500 |", "| Compra | RSI a 2 periodi sotto 15 e chiusura sopra la media a 100 giorni | uguale |",
     "| Vende | chiusura sopra il massimo del giorno prima | RSI a 2 periodi sopra 70 |", "",
     "## Come ho cercato", "", f"- {W.strategia.nunique()} varianti di strategie: RSI(2), IBS, Double 7, Bollinger, chiusure in calo, trend Donchian, medie mobili, momentum, fine mese, ORB e overnight.",
     f"- 31 CFD (17 indici, 5 metalli, petrolio, 4 valute, 4 crypto), da soli e in {len(P.GRUPPI)} gruppi: {mg(len(W))} combinazioni. ORB e overnight solo su Nasdaq e S&P 500.",
     f"- Almeno {P.MIN} trade in 5 anni: restano {len(buone)} combinazioni. Senza questo limite vincono strategie con 1–10 trade tutti positivi, con PF \"infinito\" che non dice niente.",
     "- In questa ricerca ogni trade rischia la stessa cifra (1 ATR a 20 giorni). Gli \"anni positivi\" vanno da dicembre a dicembre.", "", "## I PF più alti con almeno 50 trade", "", "| Strategia | Mercato | PF 5 anni | Trade | Vincenti | Anni positivi | PF prima del 2021 |", "|" + "---|" * 7]
for _, x in buone.head(15).iterrows():
    o.append(f"| {x.strategia} | {x.mercato} | {n2(x.pf)} | {x.trade} | {pc(x.vincenti)} | {x.anni_positivi} su 5 | {n2(x.pf_prima)} |")
o += ["", "## Conto da 50 €, ultimi 5 anni", "", "Con lotti minimi da micro-contratto (0,01), margine ESMA ed effetto composto.", "", "| Metrica | A, rischio 2% | A, rischio 4% | B, rischio 2% | B, rischio 4% |", "|" + "---|" * 5]
cc = [("A", .02), ("A", .04), ("B", .02), ("B", .04)]
for k in X.columns:
    if k not in ("strategia", "rischio", "da", "capitale", "Costi / guadagno lordo", "Giorni con posizioni aperte"):
        o.append(f"| {k} | " + " | ".join(str(int(m[k])) if k.startswith("Saltati") else M.fmt(k, m[k]).replace("-", "−") for m in (g(*c) for c in cc)) + " |")
o += ["", f"Il PF del conto è diverso da quello della ricerca ({n2(A.pf)} e {n2(BB.pf)}) perché il conto cresce e i trade più recenti pesano di più. All'1% con 50 € la strategia A non apre nessun trade: il lotto minimo è troppo grande. Per lo stesso motivo al 2% e al 4% fa quasi gli stessi risultati: apre quasi sempre il lotto minimo, e il rischio vero è più alto del 2%.", "",
      "Nel 2022 il conto è quasi fermo perché gli indici erano sotto la media a 100 giorni e la strategia non comprava.", "",
      "### Capitale a fine anno", "", "| Anno | A 2% | A 4% | B 2% | B 4% |", "|" + "---|" * 5]
y = lambda c, a: Y[(Y.strategia == c[0]) & (Y.rischio == c[1])].iloc[0][a]
for a in [c for c in Y.columns if c.isdigit()]:
    o.append(f"| {a}{' (dall 11/12)' if a == '2021' else ' (fino al 10/12)' if a == '2026' else ''} | ".replace("dall 11", "dall'11") + " | ".join(e(y(c, a)) for c in cc) + " |")
o += ["", "### Altri periodi e capitali", "", "| Strategia | Rischio | Ultimo anno (50 €) | 3 anni (50 €) | 5 anni (50 €) | 5 anni (100 €) | 22 anni (50 €) | Calo 22 anni | Chiusure forzate 22 anni |", "|" + "---|" * 9]
for k, ri in (("A", .02), ("A", .04), ("A", .06), ("B", .01), ("B", .02), ("B", .04), ("B", .06)):
    z = g(k, ri, DA)
    o.append(f"| {k} | {pc(ri)} | " + " | ".join(e(g(k, ri, d, c)[CF]) for d, c in (("2025-12-11", 50), ("2023-12-11", 50), (T5, 50), (T5, 100))) + f" | {e(z[CF])} | {pc(z[DD])} | {z[FZ]} |")
o += ["", "## Quanto fidarsi del PF", "", f"- **I parametri vicini reggono.** Con soglia RSI da 12 a 20 e media da 75 a 150 giorni il PF della strategia A resta fra {n2(vic.min())} e {n2(vic.max())}: non dipende da un solo numero fortunato.",
      f"- **Ma il PF più alto di ieri non resta il più alto.** Ho preso le 10 combinazioni migliori del 2016–2021: avevano un PF mediano di {n2(S.pf_10_5.head(10).median())}. Nei 5 anni dopo è sceso a {n2(S.pf.head(10).median())}, e {(S.pf.head(10) < 1).sum()} su 10 hanno perso.",
      f"- **Aspettati quindi un PF più vicino a quello lungo** ({n2(A.pf_prima)} per A, {n2(BB.pf_prima)} per B) che a {n2(A.pf)}.",
      f"- **Pochi trade:** A ne fa circa {A.trade / 5:.0f} l'anno, quindi basta qualche perdita per cambiare il PF. Il suo trade peggiore, a febbraio 2025, è costato 5 volte il rischio previsto.",
      f"- **Bollinger su 17 indici è una trappola:** ha PF {n2(CC.pf)}, ma le posizioni si aprono tutte insieme nei crolli. Con 50 € e rischio 2% negli ultimi 3 anni subiva una chiusura forzata e finiva a {e(g('C', .02, '2023-12-11')[CF])}.",
      f"- **Lotti:** servono micro-contratti. Con il minimo di molti broker MT4 (0,1 contratti) il Nasdaq a {mg(px)} punti chiede circa {mg(.1 * px * .05)} $ di margine: con 50 € non si apre.", "",
      "Il profit factor della strategia A è stato ricalcolato con un secondo programma scritto da zero: stesso numero di trade e stesso PF.", "",
      "Per riprodurre: `python scripts/cerca_pf.py dati/ .`, `python scripts/pf_conto.py dati/ .` e `python scripts/report_pf.py dati/ .`"]
open(f"{repo}/PROFIT_FACTOR.md", "w").write("\n".join(o) + "\n")
print("\n".join(o))
