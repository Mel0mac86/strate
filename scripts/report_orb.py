"""Scrive ORB_CONTRO_B.md dai risultati di orb_migliorata.py e orb_contro_b.py. Uso: python scripts/report_orb.py <cartella_repo>"""
import json, sys
import pandas as pd

repo = sys.argv[1]
X, A, F, W = (pd.read_csv(f"{repo}/risultati/{f}.csv") for f in ("orb_contro_b", "orb_contro_b_anni", "orb_contro_b_finestre", "orb_migliorata"))
J = json.load(open(f"{repo}/risultati/orb_contro_b.json"))
CF, DD, PF, FZ = "Capitale finale (€)", "Max drawdown", "Profit factor", "Chiusure forzate ESMA"
T5, T3, T1, L = "2021-12-11", "2023-12-11", "2025-12-11", "2004-12-11"
n2 = lambda v: f"{v:.2f}".replace(".", ",").replace("-", "−")
pc = lambda v, d=0: f"{100 * v + 0.0:.{d}f}%".replace(".", ",").replace("-", "−")
e = lambda v: (f"{v:,.2f} €" if abs(v) < 1000 else f"{v:,.0f} €").replace(",", "X").replace(".", ",").replace("X", ".").replace("-", "−")
x = lambda n, da=T5, c=50: X[(X.conto == n) & (X.da == da) & (X.capitale == c)].iloc[0]
S = {s["prova"]: s for s in J["stress"]}
b = {m: W[(W.par == "(30, 'lunghi e corti', 'ogni range', 'sempre', None, 1.0)") & (W.mercato == m)].iloc[0] for m in ("Nasdaq 100", "Nasdaq + S&P 500")}
pi = W[(W.nome == J["migliorata"]["nome"]) & (W.mercato == J["migliorata"]["mercato"])].iloc[0]
ru = W[(W.nome == "Zona di rumore ×1.5, lunghi e corti") & (W.mercato == "Nasdaq + S&P 500")].iloc[0]
U, CO = "Rumore 4%", "B 2% + Rumore 4%"
f = F.pivot(index="da", columns="conto", values=CF)
# le frasi del testo valgono solo se restano vere queste condizioni
assert b["Nasdaq 100"].pf_prima < 1 and pi.pf_prima > 1.1 and x("ORB migliorata 2%")[CF] < 50 and x("ORB base 4%", T1)[CF] < 50 and x("ORB base 4%", L)[CF] < 50
assert x(CO)[CF] > x("B 4%")[CF] and x(CO)[DD] > x("B 2%")[DD] and x(U)[CF] < x("B 2%")[CF] and (f[CO] > f["B 2%"]).all() and X[FZ].sum() == 0
assert S["Costi fissi in punti"]["pf_prima"] < 1 < S["Costi fissi in punti"]["pf_dopo"] and all(v[k] > 1 for v in J["vicini"] for k in ("prima", "dopo"))
C5 = ["ORB base 2%", "ORB base 4%", "ORB migliorata 2%", U, "Rumore 6%", "B 2%", "B 4%", CO, "B 4% + Rumore 4%"]
o = ["# ORB: test, miglioramento e confronto con la strategia B", "", "**Conto:** 50 €, costi inclusi, micro-contratti da 0,01, margine ESMA. Ultimi 5 anni = 11/12/2021 – 10/12/2026.", "", "> Non è una consulenza finanziaria: sono risultati passati di un backtest.", "", "## In breve", "",
     f"- **L'ORB classica non è affidabile.** Sul Nasdaq ha guadagnato negli ultimi 5 anni (profit factor {n2(b['Nasdaq 100'].pf_dopo)}), ma perdeva nei 18 prima ({n2(b['Nasdaq 100'].pf_prima)}) e nell'ultimo anno porta 50 € a {e(x('ORB base 4%', T1)[CF])} con rischio 4%.",
     f"- **Aggiungere filtri non l'ha migliorata.** La variante scelta sui dati fino al 2021 ha portato 50 € a {e(x('ORB migliorata 2%')[CF])} nei 5 anni dopo.",
     f"- **Una versione diversa, la \"zona di rumore\", ha tenuto:** profit factor {n2(ru.pf_prima)} prima del 2021 e {n2(ru.pf_dopo)} dopo.",
     f"- **Da sola, negli ultimi 5 anni, non batte B** a parità di calo, ma **insieme rendono di più:** B 2% + zona di rumore 4% porta 50 € a {e(x(CO)[CF])}, calo {pc(-x(CO)[DD])}. B da sola al 4% fa {e(x('B 4%')[CF])}, calo {pc(-x('B 4%')[DD])}.", "",
     "## Le regole", "", "**ORB classica** (Nasdaq 100): alle 10:00 di New York si segnano massimo e minimo dei primi 30 minuti. Si compra se il prezzo rompe il massimo, si vende se rompe il minimo. Stop dall'altro lato del range, uscita alle 16:00.", "",
     "**Zona di rumore** (Nasdaq 100 + S&P 500), da uno studio di Zarattini, Aziz e Barbon del 2024, qui senza il filtro VWAP perché mancano i volumi:", "",
     "1. Per ogni ora si calcola di quanto il prezzo si allontana di solito dall'apertura (media degli ultimi 14 giorni), moltiplicato per 1,5.", "2. Limite alto = il maggiore fra apertura di oggi e chiusura di ieri, più quel movimento. Limite basso = il minore dei due, meno quel movimento.",
     "3. Ogni 30 minuti, dalle 10:00 alle 15:30 di New York: compra se il prezzo è sopra il limite alto, vende allo scoperto se è sotto quello basso.", "4. Esce quando, a uno di questi controlli, il prezzo è rientrato nella zona, oppure alle 16:00. Nessuna posizione di notte, quindi niente swap. Non c'è uno stop fisso.", "",
     "**Strategia B:** RSI(2) sotto 15 e prezzo sopra la media a 100 giorni, esce con RSI sopra 70, solo acquisti, Nasdaq 100 + S&P 500.", "", "Il rischio è la perdita allo stop per l'ORB, un movimento medio giornaliero (ATR) per zona di rumore e B: le percentuali non sono quindi uguali fra loro, conta il calo massimo.", "",
     "## Come ho scelto", "", f"{W.nome.nunique()} varianti (durata del range, direzione, trend, gap, ampiezza del range, volatilità, obiettivo, stop) su Nasdaq, S&P 500 e insieme. Scelta fatta **solo sul 2004–2021**, verifica sui 5 anni dopo.", "",
     "| Strategia | PF 2004–2021 | PF ultimi 5 anni | Trade ultimi 5 anni |", "|---|---|---|---|"]
o += [f"| {n} | {n2(v.pf_prima)} | {n2(v.pf_dopo)} | {v.trade_dopo} |" for n, v in (("ORB classica, Nasdaq 100", b["Nasdaq 100"]), ("ORB classica, Nasdaq + S&P 500", b["Nasdaq + S&P 500"]), (f"Migliore ORB con filtri: {pi.nome}, {pi.mercato}", pi), ("Zona di rumore ×1,5, Nasdaq + S&P 500", ru))]


def tab(nomi, da, c=50):
    r = ["| Conto | Finale | Rendimento annuo | Calo massimo | PF | Sharpe | Trade | Vincenti |", "|" + "---|" * 8]
    return r + [f"| {n} | {e(m[CF])} | {pc(m['Rendimento annuo composto (CAGR)'])} | {pc(m[DD])} | {n2(m[PF])} | {n2(m.Sharpe)} | {int(m.Trade)} | {pc(m['Win rate'])} |" for n in nomi for m in [x(n, da, c)]]


for t, da in (("Ultimi 5 anni", T5), ("Ultimi 3 anni", T3), ("Ultimo anno", T1), ("22 anni", L)):
    o += ["", f"## {t}, da 50 €", ""] + tab(C5, da)
o += ["", "Su 22 anni gli importi grandi sono teorici: nessun broker esegue senza limiti a quelle dimensioni. Nessuno di questi conti ha avuto chiusure forzate.", "", "## Metriche complete, ultimi 5 anni", ""]
cc = ["ORB base 4%", U, "B 2%", "B 4%", CO]
o += ["| Metrica | " + " | ".join(cc) + " |", "|" + "---|" * 6]
P = [("Volatilità annua", pc), ("Sharpe", n2), ("Sortino", n2), ("Max drawdown (€)", e), ("Calmar (CAGR / max DD)", n2), ("Durata max drawdown (giorni)", lambda v: str(int(v))), ("Mesi positivi", pc), ("Mese migliore", pc), ("Mese peggiore", pc), ("Vincita media (€)", e), ("Perdita media (€)", e), ("Expectancy per trade (€)", e), ("Trade migliore (€)", e), ("Trade peggiore (€)", e), ("Max perdite consecutive", lambda v: str(int(v))), ("Spread+slippage pagati (€)", e), ("Swap pagati (€)", e)]
o += [f"| {k} | " + " | ".join(g(x(c)[k]) for c in cc) + " |" for k, g in P]
o += ["", "## Anno per anno, 5 anni", "", "| Anno | " + " | ".join(cc) + " |", "|" + "---|" * 6]
an = A[A.da == T5].set_index("conto")
for y in range(2022, 2027):
    o.append(f"| {y} | " + " | ".join(f"{'+' if an.loc[c, str(y)] >= an.loc[c, str(y - 1)] else ''}{pc(an.loc[c, str(y)] / an.loc[c, str(y - 1)] - 1)} ({e(an.loc[c, str(y)])})" for c in cc) + " |")
o += ["", "Il 2022 parte dal conto a fine dicembre 2021. Il 2026 arriva al 10/12.", "", f"## Partendo in momenti diversi: {len(f)} conti da 5 anni", "", "Un conto nuovo da 50 € ogni 3 mesi dal 2004. I periodi si sovrappongono, quindi non sono prove indipendenti.", "", "| Conto | Finale mediano | Peggiore | Migliore | In perdita | Calo peggiore | Batte B 2% | Batte B 4% |", "|" + "---|" * 8]
o += [f"| {n} | {e(f[n].median())} | {e(f[n].min())} | {e(f[n].max())} | {pc((f[n] < 50).mean())} | {pc(F[F.conto == n][DD].min())} | {'–' if n == 'B 2%' else pc((f[n] > f['B 2%']).mean())} | {'–' if n == 'B 4%' else pc((f[n] > f['B 4%']).mean())} |" for n in C5]
o += ["", "## Quanto è solida la zona di rumore", "", "| Prova | PF 2004–2021 | PF ultimi 5 anni |", "|---|---|---|"] + [f"| {k} | {n2(v['pf_prima'])} | {n2(v['pf_dopo'])} |" for k, v in S.items()]
vp, vd = ([v[k] for v in J["vicini"]] for k in ("prima", "dopo"))
o += ["", f"Con {len(vp)} combinazioni di parametri vicine il profit factor resta sopra 1: {n2(min(vp))}–{n2(max(vp))} prima e {n2(min(vd))}–{n2(max(vd))} dopo. Con B si muove in modo quasi indipendente (correlazione giornaliera {n2(J['correlazione'])}).", "", "## Limiti", "",
      "- **I costi decidono tutto.** Sono circa 290 trade l'anno con un margine piccolo: con costi tripli il guadagno sparisce quasi del tutto.", f"- **Con costi fissi in punti, uguali a quelli di oggi, prima del 2021 perdeva** (PF {n2(S['Costi fissi in punti']['pf_prima'])}). Il risultato lungo vale solo se in passato lo spread era più piccolo in proporzione al prezzo.",
      f"- **L'ultimo anno è debole:** da sola al 4% porta 50 € a {e(x(U, T1)[CF])}.", "- **La verifica non è del tutto vergine:** lo studio è del 2024 e i suoi autori conoscevano già parte degli ultimi 5 anni.", "- **I livelli di rischio della coppia sono esempi,** non scelti in anticipo su dati separati.", "- **Va automatizzata:** 12 controlli al giorno fra le 10:00 e le 15:30 di New York.", "",
      "Per riprodurre: `python scripts/orb_migliorata.py dati/ .`, `python scripts/orb_contro_b.py dati/ .` e `python scripts/report_orb.py .` (circa 1 minuto in tutto). `orb_contro_b.py` richiede i risultati di `pf_conto.py`."]
open(f"{repo}/ORB_CONTRO_B.md", "w").write("\n".join(o) + "\n")
print("\n".join(o))
