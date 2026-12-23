"""Scrive RSI2_TUTTI_CFD.md dai risultati di rsi2_tutti.py. Uso: python scripts/report_rsi2_tutti.py <cartella_repo>"""
import sys
import pandas as pd

repo = sys.argv[1]
T, P, Z = (pd.read_csv(f"{repo}/risultati/rsi2_tutti{x}.csv") for x in ("", "_portafogli", "_conto"))
f = lambda x, d=1: f"{x + 0.0:+.{d}f}%".replace(".", ",").replace("-", "−")
n = lambda x: f"{x:.2f}".replace(".", ",").replace("-", "−")
e = lambda x: (f"{x:,.2f} €" if x < 1000 else f"{x:,.0f} €").replace(",", "X").replace(".", ",").replace("X", ".")
both = T[(T.tot_3y > 0) & (T.cagr_pre > 0)]
p = P.set_index("portafoglio")
usa, tutto, met, cry, sel = (p.loc[x] for x in ("3 indici USA (di prima)", "Tutto (26 CFD)", "Tutti i 5 metalli", "Tutte le 4 crypto", "Selezionati sui dati fino al 2023"))
# le frasi del testo valgono solo se restano vere queste condizioni
assert usa.tot_3y == P.tot_3y.max() and met.cagr_pre < 0 and abs(sel.tot_3y) < 1 and sel.strumenti == "NAS100 FR40"
assert set(both[both.tipo == "metalli"].simbolo) == {"XAUUSD", "XCUUSD"} and len(T) == 26
o = ["# RSI(2) su tutti i CFD: indici, metalli e crypto", "",
     "**Periodo:** ultimi 3 anni dall'11/12/2023 al 10/12/2026, controllo sugli anni prima (dal 2004, le crypto solo dal 2016–2020). **Costi:** spread, slippage e swap di ogni notte.", "",
     "> Non è una consulenza finanziaria: sono risultati passati di un backtest.", "", "## In breve", "",
     f"- **I 3 indici USA restano la scelta migliore:** {f(usa.tot_3y)} in 3 anni, contro {f(tutto.tot_3y)} usando tutti i 26 CFD allo stesso livello di rischio.",
     f"- **{(T.tot_3y > 0).sum()} strumenti su 26 hanno guadagnato** negli ultimi 3 anni, e {len(both)} anche negli anni prima.",
     f"- **Metalli:** sul 2004–2023 il gruppo perdeva ({f(met.cagr_pre)} l'anno). Solo l'oro e, di poco, il rame sono positivi in entrambi i periodi.",
     f"- **Crypto:** {f(cry.tot_3y)} in 3 anni ma {f(cry.ultimo_anno)} nell'ultimo anno, e lo storico è troppo corto per fidarsi.", "",
     "## Strumento per strumento", "",
     "Regole uguali per tutti e stesso rischio: 3% del conto su 1 ATR (l'escursione media giornaliera degli ultimi 20 giorni). In grassetto quelli in guadagno in entrambi i periodi."]
for tipo, tit in (("indici", "Indici"), ("metalli", "Metalli"), ("crypto", "Crypto")):
    o += ["", f"### {tit}", "", "| Strumento | Ultimi 3 anni | Ultimo anno | Calo max 3 anni | Trade | Vincenti | Con costi doppi | Rend. annuo prima | Dati prima dal |", "|" + "---|" * 9]
    for x in T[T.tipo == tipo].sort_values("tot_3y", ascending=False).itertuples():
        b = "**" if x.simbolo in set(both.simbolo) else ""
        o.append(f"| {b}{x.nome}{b} | {b}{f(x.tot_3y)}{b} | {f(x.ultimo_anno)} | {f(x.dd_3y)} | {x.trade_3y} | {x.vincenti_3y}% | {f(x.tot_3y_costi_doppi)} | {f(x.cagr_pre)} | {x.dal} |")
o += ["", "## Portafogli", "", "Parti uguali per ogni strumento, rischio uguale fra i portafogli: 15% di volatilità annua misurata prima dell'11/12/2023.", "",
      "| Portafoglio | Ultimi 3 anni | Rend. annuo | Calo max | Ultimo anno | Rend. annuo prima | Calo max prima | Rischio a trade |", "|" + "---|" * 8]
for x in P.itertuples():
    o.append(f"| {x.portafoglio} | **{f(x.tot_3y)}** | {f(x.cagr_3y)} | {f(x.dd_3y)} | {f(x.ultimo_anno)} | {f(x.cagr_pre)} | {f(x.dd_pre)} | {f(x.rischio_trade_pct, 2)[1:]} |")
o += ["", "**Selezionati sui dati fino al 2023** sono Nasdaq e CAC 40, gli unici con Sharpe sopra 0,3 e almeno 4 sotto-periodi su 5 in guadagno. Il CAC 40 ha poi perso e il risultato è zero: scegliere gli strumenti uno per uno dal passato non ha funzionato.", "",
      "## Sul conto vero", "", "Lotti minimi, margine ESMA e chiusura forzata inclusi. \"Ultimo anno\" è un conto nuovo aperto l'11/12/2025.", "",
      "| Portafoglio | Conto | Livello | Dopo 3 anni | Calo max | Trade | Vincenti | Trade saltati | Ultimo anno | Partenze in perdita |", "|" + "---|" * 10]
for x in Z.itertuples():
    o.append(f"| {x.portafoglio} | {e(x.capitale)} | {x.livello}x | **{e(x.finale_3y)}** | {f(x.dd_3y)} | {x.trade} | {f(x.vincenti_pct)[1:]} | {x.saltati} | {e(x.ultimo_anno)} | {x.partenze_perdita} su {x.partenze} |")
o += ["", "Le 13 partenze sono una ogni 2 mesi dall'11/12/2023 e finiscono tutte il 10/12/2026.", "", "## Limiti", "",
      f"- **Il passato di uno strumento dice poco sul futuro:** la correlazione fra Sharpe prima e dopo il 2023 è {n(T.sharpe_pre.corr(T.sharpe_3y))}. S&P 500 e Nikkei sono i migliori degli ultimi 3 anni, ma il Nikkei prima era in lieve perdita.",
      "- **Mercato in forte rialzo:** quasi tutti gli indici sono saliti molto negli ultimi 3 anni, e una strategia che compra soltanto ne approfitta.",
      "- **Spread indicativi:** per gli indici nuovi ho usato valori pubblicati da [FXCM](https://www.fxcm.com/ca/indices/) e [Fusion Markets](https://fusionmarkets.com/Trading/Equity-Indices-CFD). Per SMI, H-Shares, Singapore, platino, palladio, rame, Litecoin e Bitcoin Cash sono stime mie. Lo swap crypto è il 18% annuo.",
      "- **Dividendi non conteggiati**, e crypto solo dal lunedì al venerdì.",
      "- **Nessuno stop:** un crollo improvviso può costare molto più del rischio indicato.", "",
      "Strumenti: 17 indici (il Nikkei una volta sola), 5 metalli contro dollaro, 4 crypto, cioè tutti quelli di OANDA nei dati. Per riprodurre: `python scripts/rsi2_tutti.py dati/ .` e `python scripts/report_rsi2_tutti.py .`"]
open(f"{repo}/RSI2_TUTTI_CFD.md", "w").write("\n".join(o) + "\n")
print("\n".join(o))
