"""Scrive PERDITE.md dai risultati di perdite.py e perdite_conto.py. Uso: python scripts/report_perdite.py <cartella_repo>"""
import json, sys
import pandas as pd

repo = sys.argv[1]
F, U, X, W = (pd.read_csv(f"{repo}/risultati/perdite_{f}.csv") for f in ("gruppi", "uscite", "conto", "conto_finestre"))
D = json.load(open(f"{repo}/risultati/perdite_descrizione.json"))
MO = {m["strategia"]: m for m in json.load(open(f"{repo}/risultati/perdite_modello.json"))}
CF, DD, PF = "Capitale finale (€)", "Max drawdown", "Profit factor"
n2 = lambda v, d=2: f"{v:.{d}f}".replace(".", ",").replace("-", "−")
s1 = lambda v: f"{v:+.1f}".replace(".", ",").replace("-", "−")
pc = lambda v: f"{100 * v + 0.0:.0f}%".replace("-", "−")
e = lambda v: (f"{v:,.2f} €" if abs(v) < 1000 else f"{v:,.0f} €").replace(",", "X").replace(".", ",").replace("X", ".").replace("-", "−")
z, b, eu = D["zona"], D["b"], D["euro"]
ORA, T5, L = "Com'è ora", "2021-12-11", "2004-12-11"
x = lambda v, da: X[(X.variante == v) & (X.da == da)].iloc[0]
sc = F[F.scelto]
us = lambda s, t, k: U[(U.strategia == s) & (U.uscita == t) & (U.x == k)].iloc[0]
f = W.pivot(index="da", columns="variante", values=CF)
VAR = list(X.variante.unique())
# le frasi del testo valgono solo se restano vere queste condizioni
assert set(zip(sc.strategia, sc.gruppo)) == {("RUM", "13:00"), ("RUM", "13:30"), ("B", "terzo più basso")} and list(U[U.scelto].uscita) == ["stop"] and U[U.scelto].x.iloc[0] == .25
assert MO["RUM"]["auc_dopo"] < .52 and MO["B"]["peggiori_dopo"][1] > 0 and all(x(v, T5)[CF] <= x(ORA, T5)[CF] + 1e-6 for v in VAR)
assert all(abs(us("RUM", "stop", 2.0)[f"somma_{k}"] - us("RUM", "stop", 2.0)[f"base_{k}"]) < 1e-9 and us("RUM", "stop", 2.0)[f"peggiore_{k}"] > -2 for k in ("p1", "p2", "dopo")) and (U[(U.strategia == "B") & (U.uscita == "stop")].somma_p2 < 79.8).all()
s5, s10 = us("B", "stop", 5.0), us("B", "stop", 10.0)
o = ["# Trade in perdita: si possono evitare?", "", "**Strategia:** B 2% + zona di rumore 4%, conto da 50 €, costi inclusi. Ultimi 5 anni = 11/12/2021 – 10/12/2026.", "", "> Non è una consulenza finanziaria: sono risultati passati di un backtest.", "", "## In breve", "",
     f"- **No, non in modo affidabile.** Ho provato {len(F)} gruppi di trade da escludere e {len(U)} uscite diverse. Negli ultimi 5 anni nessun rimedio portato sul conto ha guadagnato più della strategia com'è ora.",
     f"- **Le perdite della zona di rumore sono il costo per trovare i pochi trade buoni:** su {z['trade']} trade, {z['fine'][0]} arrivano a fine giornata e di solito guadagnano; gli altri {z['rientro'][0]} escono prima e quasi sempre perdono poco. All'ingresso i due tipi non si distinguono.",
     f"- **Le perdite di B sono poche ma grandi:** {b['persi']} su {b['trade']}, e {len(b['peggiori'])} da sole fanno l'{pc(sum(t[3] for t in b['peggiori']) / b['somma_persi'])} del totale perso. Gli stop però tolgono più guadagni che perdite.",
     f"- **La perdita che si può davvero ridurre è lo spread:** i costi si mangiano il {pc(z['costi'] / (z['somma'] + z['costi']))} del guadagno lordo della zona di rumore.", "",
     "## Da dove vengono le perdite (ultimi 5 anni)", "", "| | Zona di rumore | Strategia B |", "|---|---|---|", f"| Trade persi | {z['persi']} su {z['trade']} | {b['persi']} su {b['trade']} |", f"| Somma delle perdite | {e(eu['RUM'][1])} | {e(eu['B'][1])} |", f"| Somma delle vincite | {e(eu['RUM'][2])} | {e(eu['B'][2])} |",
     f"| Perdita media | {n2(z['perdita_media'])} ATR | {n2(b['perdita_media'])} ATR |", f"| Vincita media | {n2(z['vincita_media'])} ATR | {n2(b['vincita_media'])} ATR |", "", "ATR = escursione media di una giornata.", "",
     "### Zona di rumore", "", "| Come esce | Trade | Vincenti | Risultato totale |", "|---|---|---|---|", f"| Il prezzo rientra nella zona | {z['rientro'][0]} | {pc(z['rientro'][1])} | {s1(z['rientro'][2])} ATR |", f"| Arriva alla chiusura delle 16:00 | {z['fine'][0]} | {pc(z['fine'][1])} | {s1(z['fine'][2])} ATR |", "",
     f"- Il 10% dei trade migliori porta {s1(z['migliori_10pc'])} ATR su un guadagno netto di {s1(z['somma'])}: basta perderne pochi per andare in rosso.", f"- Solo il {pc(z['arrivati_025'])} dei trade persi era stato in guadagno di almeno 0,25 ATR: ci sono pochi guadagni \"lasciati sfuggire\".", f"- I trade persi soltanto per colpa dei costi sono {z['solo_costi']}.", "",
     "### Strategia B: le perdite peggiori", "", "| Indice | Entrata | Uscita | Risultato |", "|---|---|---|---|"]
o += [f"| {'S&P 500' if s == 'SPX500' else 'Nasdaq 100'} | {'/'.join(a.split('-')[::-1])} | {'/'.join(u.split('-')[::-1])} | {n2(r)} ATR |" for s, a, u, r in b["peggiori"]]
o += ["", f"Un trade perso dura in media {n2(b['durata_persi'], 1)} giorni di borsa, uno vinto {n2(b['durata_vinti'], 1)}. Ma chiudere dopo un certo numero di giorni non aiuta (tabella sotto): molti trade lunghi recuperano.", "",
      "## Si possono riconoscere prima di entrare?", "", "Ho diviso i trade per ora, direzione, indice, giorno, volatilità, trend, gap, trade precedente, conferma dell'altro indice e altro. Un filtro serve solo se i trade che toglie, tutti insieme, **perdono**. Regola: devono perdere sia nel 2004–2012 sia nel 2013–2021. Gli ultimi 5 anni servono solo da verifica.", "",
      f"Su {len(F)} gruppi ne sono passati {len(sc)}:", "", "| Trade da escludere | 2004–2012 | 2013–2021 | Ultimi 5 anni | Confermato |", "|---|---|---|---|---|"]
nome = {"13:00": "Zona, ingressi delle 13:00", "13:30": "Zona, ingressi delle 13:30", "terzo più basso": "B, quando il calo dal massimo di 20 giorni è piccolo"}
o += [f"| {nome[t.gruppo]} | {s1(t.somma_p1)} ATR | {s1(t.somma_p2)} ATR | {s1(t.somma_dopo)} ATR | {'sì, di poco' if t.somma_dopo < 0 else '**no, guadagnavano**'} |" for t in sc.itertuples()]
o += ["", "Con così tanti gruppi, qualcuno passa per caso. Ho provato anche un modello che usa tutte le caratteristiche insieme. Misura: quante volte dà un voto più alto a un trade vinto che a uno perso (50% = come tirare a caso).", "", "| | 2004–2021 | Ultimi 5 anni | Trade giudicati peggiori, ultimi 5 anni | Gli altri |", "|---|---|---|---|---|"]
o += [f"| {n} | {pc(MO[k]['auc_prima'])} | **{pc(MO[k]['auc_dopo'])}** | {n2(MO[k]['peggiori_dopo'][1], 3)} ATR in media | {n2(MO[k]['altri_dopo'][1], 3)} ATR in media |" for k, n in (("RUM", "Zona di rumore"), ("B", "Strategia B"))]
o += ["", "Per la zona di rumore è come lanciare una moneta. Per B i trade giudicati peggiori rendono meno, ma restano in guadagno: toglierli fa perdere soldi.", "", "## Uscite diverse", "", "Somma dei risultati in ATR; fra parentesi la differenza con la strategia com'è ora.", "", "| Strategia | Uscita | 2004–2021 | Ultimi 5 anni |", "|---|---|---|---|"]
et = {"stop": "stop a {} ATR", "obiettivo": "obiettivo a {} ATR", "trailing": "stop che segue il prezzo a {} ATR", "pari": "stop in pari dopo {} ATR di guadagno", "minuti": "chiude dopo {} minuti se è in perdita", "giorni": "chiude dopo {} giorni", "utile": "chiude al primo guadagno", "sma100": "chiude sotto la media a 100 giorni"}
for t in U.itertuples():
    p, q = t.somma_p1 + t.somma_p2, t.base_p1 + t.base_p2
    o.append(f"| {'B' if t.strategia == 'B' else 'Zona'} | {et[t.uscita].format(f'{t.x:g}'.replace('.', ','))} | {n2(p, 1)} ({s1(p - q)}) | {n2(t.somma_dopo, 1)} ({s1(t.somma_dopo - t.base_dopo)}) |")
o += ["", "L'unica che migliorava in tutte e due le metà del 2004–2021 è lo stop a 0,25 ATR sulla zona, e negli ultimi 5 anni ha peggiorato.", "", "Altri tipi di trailing stop, anche su B, sono in [TRAILING_STOP.md](TRAILING_STOP.md): lì una variante migliora di poco.", "", "## Sul conto da 50 €", "", "| Variante | 5 anni | Calo 5 anni | 3 anni | Ultimo anno | 22 anni (teorico) | Mediana di 69 conti da 5 anni | Batte la versione attuale |", "|" + "---|" * 8]
o += [f"| {'**' + v + '**' if v == ORA else v} | {e(x(v, T5)[CF])} | {pc(x(v, T5)[DD])} | {e(x(v, '2023-12-11')[CF])} | {e(x(v, '2025-12-11')[CF])} | {e(x(v, L)[CF])} | {e(f[v].median())} | {'–' if v == ORA else pc((f[v] > f[ORA] * (1 + 1e-9)).mean())} |" for v in VAR]
o += ["", "I 69 conti partono ogni 3 mesi dal 2004, si sovrappongono e comprendono gli anni usati per scegliere i filtri: lì il vantaggio dei filtri è gonfiato. La prova che conta sono gli ultimi 5 anni.", "", "\"B a metà rischio con volatilità alta\" l'ho aggiunta dopo aver visto i risultati, quindi non è una verifica indipendente. Rende quasi uguale nei 5 anni e meno nei 3.", "",
      "## Correzione sullo stop di emergenza", "", f"Nelle istruzioni dell'EA avevo scritto che lo stop a 5 ATR su B costa poco. **Era vero solo per gli ultimi 5 anni.** Nel 2004–2021 toglieva il {pc(1 - (s5.somma_p1 + s5.somma_p2) / (s5.base_p1 + s5.base_p2))} del guadagno di B, perché chiudeva in perdita trade che poi recuperavano.", "",
      "- **Zona di rumore, `StopEmergenzaZona = 2`:** non è mai scattato in 22 anni, quindi non costa niente. Conviene attivarlo.", f"- **Strategia B, `StopEmergenzaB`:** 0, oppure 10 come protezione estrema (toglieva il {pc(1 - (s10.somma_p1 + s10.somma_p2) / (s10.base_p1 + s10.base_p2))} nel 2004–2021 e niente negli ultimi 5 anni).", "",
      "## Cosa fare", "", "1. **Non aggiungere filtri.** Le perdite fanno parte del metodo.", "2. **Scegliere un broker con spread basso:** è l'unica perdita che si evita con certezza.", "3. **Se le perdite pesano troppo, abbassare il rischio,** non cambiare i segnali.", "",
      "Per riprodurre: `python scripts/perdite.py dati/ .`, `python scripts/perdite_conto.py dati/ .` e `python scripts/report_perdite.py .` (meno di 1 minuto in tutto)."]
open(f"{repo}/PERDITE.md", "w").write("\n".join(o) + "\n")
print("\n".join(o))
