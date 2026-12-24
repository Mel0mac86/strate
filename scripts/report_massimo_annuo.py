"""Scrive MASSIMO_ANNUO.md dai risultati di massimo_annuo.py. Uso: python scripts/report_massimo_annuo.py <cartella_repo>"""
import sys
import numpy as np
import pandas as pd

repo = sys.argv[1]
S, W, E, H = (pd.read_csv(f"{repo}/risultati/massimo_annuo{x}.csv", parse_dates=["da"] if x else None) for x in ("", "_anni", "_prove", "_scelta_onesta"))
f = lambda v, d=1: f"{100 * v + 0.0:+.{d}f}%".replace(".", ",").replace("-", "−")
pc = lambda v, d=1: f(v, d).lstrip("+")
e = lambda v: f"{v + 0.0:.2f} €".replace(".", ",").replace("-", "−")
CF, DD, FZ, CAP = "Capitale finale (€)", "Max drawdown", "Chiusure forzate ESMA", 50.0
b = lambda g: g.replace("Gli 11 in guadagno nell'ultimo anno", "11 CFD in guadagno")
anni = lambda g, r, x: W[(W.gruppo == g) & (W.regola == r) & np.isclose(W.rischio, x)].sort_values("da").reset_index(drop=True)
v = S.loc[S.ultimo_anno.idxmax()]
U = "S&P 500, Nasdaq, Dow"
usa = S[(S.gruppo == U) & (S.regola == "Standard") & np.isclose(S.rischio, .02)].iloc[0]
A, B = anni(v.gruppo, v.regola, v.rischio), anni(U, "Standard", .02)
prova = lambda n: E[E.prova == n].iloc[0]
sp = E[E.prova == "partenza spostata"]
onesta = np.exp(np.log(H.finale / CAP).mean()) - 1
prima = A.iloc[-2]
# le frasi del testo valgono solo se restano vere queste condizioni
assert v.regola == "Standard" and np.isclose(v.rischio, .04) and prima[CF] < 12 and v.crescita_media < 0 and onesta < 0 and len(A) == 21
assert usa.anni_forzata == 0 and usa.crescita_senza_ultimi3 > .05 and usa.crescita_media == S[S.gruppo == U].crescita_media.max()
o = ["# Quale configurazione guadagna di più in un anno?", "",
     "**Strategia:** RSI(2), conto unico da 50 €, costi, lotti minimi, margine ESMA e chiusura forzata inclusi. Provate " + str(len(S)) + " configurazioni: gruppo di CFD, regola di rischio e rischio a trade.", "",
     "> Non è una consulenza finanziaria: sono risultati passati di un backtest.", "", "## In breve", "",
     f"- **La più redditizia dell'ultimo anno** è la regola standard al {pc(v.rischio, 0)} a trade sugli 11 CFD in guadagno: da 50 € a **{e(v.ultimo_anno)}**, con un calo massimo del {pc(v.ultimo_dd).lstrip('−')}.",
     f"- **L'anno prima la stessa configurazione portava 50 € a {e(prima[CF])}.** Su 21 anni ne perde {v.anni_perdita} e in {v.anni_forzata} subisce la chiusura forzata: reinvestendo, la crescita media è {f(v.crescita_media)} l'anno.",
     f"- **La più solida su 21 anni** è la regola standard al 2% su S&P 500, Nasdaq e Dow: {f(usa.crescita_media)} l'anno, senza chiusure forzate, con {usa.anni_perdita} anni in perdita e un calo massimo del {pc(B[DD].min(), 0).lstrip('−')}.", "",
     "## Le 10 più redditizie dell'ultimo anno", "", "| CFD | Regola | Rischio a trade | Ultimo anno | Calo max | Crescita media su 21 anni | Anni in perdita | Anni con chiusura forzata |", "|" + "---|" * 8]
for x in S.sort_values("ultimo_anno", ascending=False).head(10).itertuples():
    o.append(f"| {b(x.gruppo)} | {x.regola} | {pc(x.rischio)} | **{e(x.ultimo_anno)}** | {pc(x.ultimo_dd)} | {f(x.crescita_media)} | {x.anni_perdita} su 21 | {x.anni_forzata} su 21 |")
o += ["", "La **crescita media** è il rendimento annuo che si avrebbe reinvestendo di anno in anno (media geometrica). È la misura giusta di quanto si guadagna all'anno: un anno a −80% ne cancella diversi buoni.", "",
      "## La vincitrice anno per anno", "", "Ogni anno parte l'11 dicembre con 50 € nuovi. A destra, per confronto, i 3 indici USA al 2%.", "",
      "| Anno | Vincitrice | Calo max | Chiusure forzate | 3 indici USA al 2% | Calo max |", "|" + "---|" * 6]
for x, y in zip(A.to_dict("records"), B.to_dict("records")):
    o.append(f"| {x['da'].year}–{x['da'].year + 1} | **{e(x[CF])}** | {pc(x[DD], 0)} | {x[FZ]} | {e(y[CF])} | {pc(y[DD], 0)} |")
o += [f"| **Crescita media** | **{f(v.crescita_media)}** | | | **{f(usa.crescita_media)}** | |", "",
      "## Quanto è fragile il risultato dell'ultimo anno", "", "| Prova | Capitale finale | Calo max | Chiusure forzate |", "|---|---|---|---|", f"| Vincitrice, partenza 11/12/2025 | **{e(v.ultimo_anno)}** | {pc(v.ultimo_dd)} | 0 |"]
for n, t in (("costi doppi", "Costi di spread e slippage doppi"), ("rischio 3.75%", "Rischio 3,75% invece di 4%"), ("rischio 4.25%", "Rischio 4,25% invece di 4%"), ("senza Nikkei 225", "Senza il Nikkei"), ("senza S&P 500", "Senza l'S&P 500"),
             ("14 scelti a dicembre 2025", "I 14 CFD che si potevano scegliere a dicembre 2025"), ("3 anni di fila", "Conto aperto l'11/12/2023, 3 anni di fila")):
    x = prova(n)
    o.append(f"| {t} | {e(x[CF])} | {pc(x[DD])} | {x[FZ]} |")
gen = sp[sp[CF] < 140]
o += [f"| Partenza spostata di 1–20 giorni di borsa | da {e(sp[CF].min())} a {e(sp[CF].max())} | {pc(sp[DD].min())} nel caso peggiore | 1 in {len(gen)} partenze su {len(sp)} |", "",
      f"Chi avesse aperto il conto il {gen.da.min():%d/%m/%Y} invece dell'11/12/2025 avrebbe finito con {e(gen[CF].iloc[0])}, meno della metà.", "",
      "## Se ogni anno si scegliesse la migliore fino a quel momento", "",
      f"Dal 2010, ogni 11 dicembre si prende la configurazione con la crescita media più alta negli anni già finiti e la si usa per l'anno dopo. Risultato: **{f(onesta)} l'anno**.", "", "| Anno | Configurazione scelta | Rischio | Finale |", "|---|---|---|---|"]
for x in H.itertuples():
    o.append(f"| {x.da.year}–{x.da.year + 1} | {b(x.gruppo)}, {x.regola} | {pc(x.rischio)} | {e(x.finale)} |")
o += ["", "Inseguire la configurazione che ha guadagnato di più porta quasi sempre a quella più rischiosa, che poi crolla.", "", "## Le più redditizie su 21 anni", "",
      "| CFD | Regola | Rischio a trade | Crescita media | Prima del 2023 | Peggior anno | Anni in perdita | Anni con chiusura forzata | Ultimo anno |", "|" + "---|" * 9]
for x in S.sort_values("crescita_media", ascending=False).head(10).itertuples():
    o.append(f"| {b(x.gruppo)} | {x.regola} | {pc(x.rischio)} | **{f(x.crescita_media)}** | {f(x.crescita_senza_ultimi3)} | {e(x.peggiore)} | {x.anni_perdita} su 21 | {x.anni_forzata} su 21 | {e(x.ultimo_anno)} |")
o += ["", "**S&P 500 e Nikkei** sono in cima solo grazie agli ultimi 3 anni, su cui li ho scelti: prima crescevano di circa il 3% l'anno. I 3 indici USA invece crescevano già del 6% circa.", "", "## Limiti", "",
      "- Gli 11 CFD sono scelti sapendo che hanno guadagnato nell'ultimo anno. Litecoin e H-Shares mancano nei primi anni, e IBEX fino al 2017.",
      "- Anche il 2% sui 3 indici USA è scelto guardando gli stessi 21 anni: dal vivo è prudente aspettarsi meno. L'S&P 500 comprato e tenuto ha reso il 7,4% l'anno nel 2004–2023.",
      "- RSI(2) non ha stop: con il 4% a trade e 5–6 posizioni aperte insieme, un crollo può azzerare il conto.", "- Con 50 € i lotti minimi spostano molto i singoli risultati.", "",
      "Per riprodurre: `python scripts/massimo_annuo.py dati/ .` e `python scripts/report_massimo_annuo.py .`"]
open(f"{repo}/MASSIMO_ANNUO.md", "w").write("\n".join(o) + "\n")
print("\n".join(o))
