"""Scrive RSI2_TREND_100.md: la prova di rsi2_trend.py con 100 EUR, a confronto con 50 EUR. Uso: python scripts/report_rsi2_trend_100.py <cartella_repo>"""
import json, os, sys
import pandas as pd

sys.path.insert(0, os.path.dirname(__file__))
import metriche as M  # noqa: E402

repo = sys.argv[1]
W = pd.concat([pd.read_csv(f"{repo}/risultati/rsi2_trend{s}.csv").assign(conto=c) for s, c in (("", 50), ("_100", 100))])
E, Q = json.load(open(f"{repo}/risultati/rsi2_trend_100_ea.json")), pd.read_csv(f"{repo}/risultati/rsi2_trend_100_mesi.csv", index_col=0, parse_dates=True)
f = lambda v, d=1: "–" if pd.isna(v) else f"{100 * v + 0.0:+.{d}f}%".replace(".", ",").replace("-", "−")
pc = lambda v, d=0: f(v, d).lstrip("+")
e = lambda v: (f"{v:,.2f} €" if abs(v) < 1000 else f"{v:,.0f} €").replace(",", "X").replace(".", ",").replace("X", ".").replace("-", "−")
CF, CA, DD, FZ = "Capitale finale (€)", "Rendimento annuo composto (CAGR)", "Max drawdown", "Chiusure forzate ESMA"
DA, TRE, ANNO = "2003-12-11", "2023-12-11", "2025-12-11"
g = lambda c, d=TRE, k=100: W[(W.prova == "base") & (W.rischio_rsi == c[0]) & (W.rischio_trend == c[1]) & (W.da == d) & (W.capitale == k) & (W.conto == k)].iloc[0]
S2, S1, CH, PR, UU = (.02, 0), (.01, 0), (.02, .02), (.01, .02), (.01, .01)
nome = {S2: "RSI(2) 2%", S1: "RSI(2) 1%", CH: "RSI(2) 2% + trend 2%", PR: "RSI(2) 1% + trend 2%", UU: "RSI(2) 1% + trend 1%"}
ea = lambda p, c: next(x for x in E if x["prova"] == p and (x["rsi"], x["trend"]) == c)
# le frasi del testo valgono solo se restano vere queste condizioni
assert g(S2)[CF] < g(CH)[CF] < g(UU)[CF] < g(PR)[CF] and g(S2)[FZ] == g(CH)[FZ] == 1 and g(PR)[FZ] == g(UU)[FZ] == 0 and g(PR, DA)[FZ] == 1 and g(UU, DA)[FZ] == 0
assert ea("normale", UU)["forzate"] == ea("normale", S2)["forzate"] == 0 and ea("normale", CH)["forzate"] == 1 and all(x["doppi"] == 0 for x in E)
o = ["# RSI(2) + trend con 100 €", "", "Stessa prova di [RSI2_TREND.md](RSI2_TREND.md) con 100 € invece di 50 €. **Periodo:** 11/12/2023 – 10/12/2026, più ultimo anno e 23 anni. **Costi:** spread, slippage e swap, con lotti minimi, margine ESMA e chiusura forzata.", "",
     "> Non è una consulenza finanziaria: sono risultati passati di un backtest.", "", "## In breve", "",
     f"- **Insieme danno di più:** al 2% si passa da {e(g(S2)[CF])} a {e(g(CH)[CF])} aggiungendo il trend, con RSI(2) all'1% da {e(g(S1)[CF])} a {e(g(PR)[CF])}.",
     f"- **Il risultato più alto è RSI(2) 1% + trend 2%:** {e(g(PR)[CF])}, con un calo del {pc(-g(PR)[DD])}. Su 23 anni ha però una chiusura forzata ({g(PR, DA)['Data chiusura forzata']}).",
     f"- **La più equilibrata è RSI(2) 1% + trend 1%:** {e(g(UU)[CF])}, calo del {pc(-g(UU)[DD])} e nessuna chiusura forzata nemmeno in 23 anni.",
     "- **Al 2% la chiusura forzata del 07/04/2025 scatta anche con 100 €.**", "", "## Metriche degli ultimi 3 anni, 100 €", "", "| Metrica | " + " | ".join(nome.values()) + " |", "|" + "---|" * 6]
fuori = {"prova", "rischio_rsi", "rischio_trend", "da", "capitale", "seme", "conto", "Costi / guadagno lordo", "Giorni con posizioni aperte"}
for k in W.columns:
    if k not in fuori:
        o.append(f"| {k} | " + " | ".join((m[k] if isinstance(m[k], str) and m[k] else "–") if k.startswith("Data") else str(int(m[k])) if k.startswith(("Saltati", "Trade RSI2", "Trade TREND")) else M.fmt(k, m[k]).replace("-", "−") for m in map(g, nome)) + " |")
o += ["", "## 50 € e 100 € a confronto", "", "| Rischio | 50 € in 3 anni | Per 1 € | 100 € in 3 anni | Per 1 € | Trade 50 € / 100 € |", "|" + "---|" * 6]
x1 = lambda c, k: f"{g(c, TRE, k)[CF] / k:.2f}".replace(".", ",")
for c, t in nome.items():
    o.append(f"| {t} | {e(g(c, TRE, 50)[CF])} | {x1(c, 50)} | {e(g(c)[CF])} | {x1(c, 100)} | {g(c, TRE, 50).Trade} / {g(c).Trade} |")
o += ["", "\"Per 1 €\" dice quanto è diventato ogni euro iniziale. Con 100 € si aprono più trade perché il lotto minimo pesa meno. Questo aiuta all'1%; al 2% dipende soprattutto da come si supera aprile 2025.", "",
      "## Ultimo anno e 23 anni, 100 €", "", "| Rischio | Ultimo anno | 23 anni | Rend. annuo 23 anni | Calo 23 anni | Chiusure forzate 23 anni |", "|" + "---|" * 6]
for c, t in {**nome, (.005, .01): "RSI(2) 0,5% + trend 1%"}.items():
    o.append(f"| {t} | {e(g(c, ANNO)[CF])} | {e(g(c, DA)[CF])} | {f(g(c, DA)[CA])} | {pc(g(c, DA)[DD])} | {g(c, DA)[FZ]} |")
o += ["", "## Anno per anno, 100 €", "", "| Periodo | RSI(2) 2% | RSI(2) 2% + trend 2% | RSI(2) 1% + trend 2% |", "|---|---|---|---|"]
fin = pd.concat([pd.DataFrame(100.0, index=[pd.Timestamp("2023-12-10")], columns=Q.columns), Q])
for t, a, z in (("11/12/2023 – fine 2024", "2023-12-10", "2024-12-31"), ("2025", "2024-12-31", "2025-12-31"), ("2026 fino al 10/12", "2025-12-31", "2026-12-31")):
    o.append(f"| {t} | " + " | ".join(f"{f(fin.loc[z, c] / fin.loc[a, c] - 1)} ({e(fin.loc[z, c])})" for c in Q.columns) + " |")
o += ["", "## Expert Advisor nell'emulatore, 100 €", "", "| Prova | Rischio | Finale EA | Finale backtest | Chiusure forzate EA / backtest | Trade uguali |", "|" + "---|" * 6]
for c in (S2, CH, PR, UU):
    x = ea("normale", c)
    o.append(f"| Normale | {nome[c]} | {e(x['finale'])} | {e(x['finale_python'])} | {x['forzate']} / {g(c)[FZ]} | {x['comuni']} su {x['python']} |")
for t, k in (("Terminale riavviato spesso", "riavvii"), ("Terminale spesso occupato", "occupato"), ("Entra 60 minuti dopo", "ritardo 60 minuti"), ("Lotti minimi di un normale broker MT4", "broker normale")):
    x = ea(k, PR)
    o.append(f"| {t} | {nome[PR]} | {e(x['finale'])} | – | {x['forzate']} / – | – |")
x = ea("broker normale", PR)
o += ["", f"**RSI(2) da sola al 2% è un testa o croce:** il backtest, che somma i minimi di giornata di tutti gli strumenti, chiude il conto il 07/04/2025 e finisce a {e(g(S2)[CF])}. L'emulatore segue i prezzi a 5 minuti, evita la chiusura e arriva a {e(ea('normale', S2)['finale'])}, pur con un calo del {pc(-ea('normale', S2)['calo_max'])}. Lì il trend non aiuta: insieme fanno {e(ea('normale', CH)['finale'])}, con chiusura forzata.", "",
      f"Con i lotti minimi di un normale broker MT4 (0,1 sugli indici, 1 oncia d'oro) si aprono solo {x['trade']} trade su {ea('normale', PR)['trade']}, su {x['strumenti']} strumenti.", "",
      "## Limiti", "", "- **Senno di poi:** strumenti e trend sono scelti perché hanno guadagnato proprio in questi anni.", "- **EA non compilato in MetaEditor** né provato su un vero MT4.", "",
      "Per riprodurre: `python scripts/rsi2_trend.py dati/ . <cartella_lavoro> 100` e `python scripts/report_rsi2_trend_100.py .`"]
open(f"{repo}/RSI2_TREND_100.md", "w").write("\n".join(o) + "\n")
print("\n".join(o))
