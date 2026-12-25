"""Scrive IDEE_GROK.md dai risultati di idee_grok.py. Uso: python scripts/report_idee_grok.py <cartella_dati> <cartella_repo>"""
import json, os, sys
import pandas as pd

sys.path.insert(0, os.path.dirname(__file__))
import backtest as B  # noqa: E402

data, repo = sys.argv[1:]
U, A, W = (pd.read_csv(f"{repo}/risultati/idee_grok{f}.csv") for f in ("", "_conto", "_finestre"))
CF, DD, PF = "Capitale finale (€)", "Max drawdown", "Profit factor"
n2 = lambda v, d=2: f"{v:.{d}f}".replace(".", ",").replace("-", "−")
s1 = lambda v: f"{v:+.1f}".replace(".", ",").replace("-", "−")
pc = lambda v: f"{100 * v + 0.0:.0f}%".replace("-", "−")
e = lambda v: (f"{v:,.2f} €" if abs(v) < 1000 else f"{v:,.0f} €").replace(",", "X").replace(".", ",").replace("X", ".").replace("-", "−")
T5, ORA = "2021-12-11", "Com'è ora"
u = lambda k: U[U.idea.str.startswith(k + ".")].iloc[0]
a = lambda k, da=T5, c=50: A[(A.variante.str.startswith(k)) & (A.da == da) & (A.capitale == c)].iloc[0]
f = W.pivot(index="da", columns="variante", values=CF)
VAR = list(A.variante.unique())
# le 8 perdite peggiori di B negli ultimi 5 anni: quanto era alta la volatilita' all'ingresso
pe, D = json.load(open(f"{repo}/risultati/perdite_descrizione.json"))["b"]["peggiori"], {}
for s in ("NAS100", "SPX500"):
    d = B.carica_daily(data, s)
    tr = pd.concat([d.high - d.low, (d.high - d.close.shift()).abs(), (d.low - d.close.shift()).abs()], axis=1).max(axis=1)
    D[s] = (tr.rolling(20).mean() / tr.rolling(60).mean()).shift()
q = [(s, g, r, D[s][pd.Timestamp(g)]) for s, g, _, r in pe]
print([(s, g, r, round(float(x), 2)) for s, g, r, x in q])
# le frasi del testo valgono solo se restano vere queste condizioni
assert not any(u(k).passa for k in ("1", "2", "4", "5")) and u("3").confermata and u("0").confermata and u("3").somma_dopo - u("3").base_dopo < 1
assert a("3.", "2025-12-11")[CF] < a(ORA, "2025-12-11")[CF] and u("1").somma_dopo < u("1").base_dopo and u("2").prob_dopo > .99 and max(x for *_, x in q) < 1.2
b2, tolti = u("2"), u("2").base_dopo - u("2").somma_dopo
o = ["# Le 5 idee di Grok alla prova", "", "**Strategia di partenza:** B 2% + zona di rumore 4%, costi inclusi. Ultimi 5 anni = 11/12/2021 – 10/12/2026.", "", "> Non è una consulenza finanziaria: sono risultati passati di un backtest.", "", "## In breve", "",
     "- **Nessuna delle 5 idee vale l'aggiunta all'Expert Advisor.** Così come le ha scritte, quattro non superano la selezione. L'isteresi la supera, ma negli ultimi 5 anni il vantaggio è quasi zero.",
     f"- **La migliore resta l'uscita sul prezzo medio della giornata** trovata prima ([TRAILING_STOP.md](TRAILING_STOP.md)): 50 € → {e(a('0.')[CF])} in 5 anni invece di {e(a(ORA)[CF])}.",
     f"- **L'idea 5 (B in due stadi) è la più interessante,** ma nel 2004–2012 peggiorava e con 50 € spesso non si può eseguire: una posizione da un lotto minimo non si divide a metà.", "",
     "## La regola", "", "Un'idea passa se migliora il risultato **sia** nel 2004–2012 **sia** nel 2013–2021. Gli ultimi 5 anni servono solo da verifica. Le idee 1 e 4 cambiano il rischio dei trade: le confronto a parità di rischio totale, altrimenti vincerebbe chi rischia di più.", "",
     "## Risultati", "", "Differenza con la strategia com'è ora, in ATR (escursioni medie giornaliere). In grassetto la versione scritta da Grok, sotto i valori vicini.", "", "| Idea | 2004–2012 | 2013–2021 | Passa | Ultimi 5 anni | PF ultimi 5 anni (ora) | Anni migliori |", "|" + "---|" * 7]
for t in U.itertuples():
    k = "**" if t.principale else ""
    o.append(f"| {k}{t.idea}{k} | {s1(t.somma_p1 - t.base_p1)} | {s1(t.somma_p2 - t.base_p2)} | {'sì' if t.passa else 'no'} | {s1(t.somma_dopo - t.base_dopo)} | {n2(t.pf_dopo)} ({n2(t.base_pf_dopo)}) | {t.anni_meglio} su {t.anni} |")
o += ["", "## Una per una", "",
      f"1. **Rischio per ora: no.** Nel 2004–2021 i trade delle 10:00–10:30 rendevano appena più degli altri (0,029 ATR a trade contro 0,023 dalle 13:30). Negli ultimi 5 anni è successo l'opposto: 0,005 contro 0,060. L'ora non è un criterio stabile, e infatti nemmeno il contrario (1b) supera la selezione.",
      f"2. **Filtro di volatilità su B: no.** Negli ultimi 5 anni avrebbe tolto {b2.n_dopo and 110 - b2.n_dopo} trade che insieme guadagnavano {n2(tolti, 1)} ATR. Le 8 perdite peggiori sono arrivate con volatilità normale: ATR20/ATR60 fra {n2(min(x for *_, x in q))} e {n2(max(x for *_, x in q))}, quindi il filtro non ne avrebbe evitata nessuna. La versione più severa (2b, con 1,2) supera la selezione, ma negli ultimi 5 anni peggiora.",
      f"3. **Isteresi in uscita: passa, ma non basta.** Bene nel 2004–2012, poi il vantaggio si riduce fino a {s1(u('3').somma_dopo - u('3').base_dopo)} ATR in 5 anni. Nell'ultimo anno 50 € diventano {e(a('3.', '2025-12-11')[CF])} invece di {e(a(ORA, '2025-12-11')[CF])}.",
      "4. **Conferma dell'altro indice: no.** Alza il profit factor, ma nel 2013–2021 rendeva meno a parità di rischio. Con 50 €, inoltre, dimezzare il rischio fa saltare più trade per il lotto minimo.",
      f"5. **B in due stadi: quasi.** Migliora nel 2013–2021 e dopo, peggiora di poco nel 2004–2012. Il {e(a('5.')[CF])} da 50 € è gonfiato: il simulatore apre due mezze posizioni, ognuna arrotondata al lotto minimo, e su B finisce per aprire dal 14% al 45% in più, secondo l'anno. Con 10.000 €, dove questo effetto quasi sparisce, il guadagno passa da {e(a(ORA, T5, 10000)[CF])} a {e(a('5.', T5, 10000)[CF])}, come l'uscita sul prezzo medio ({e(a('0.', T5, 10000)[CF])}).", "",
      "## Sul conto", "", "Versioni scritte da Grok, con i rischi indicati da lui.", "", "| Variante | 50 €, 5 anni | Calo | 50 €, 3 anni | 50 €, ultimo anno | 10.000 €, 5 anni | Calo | Mediana di 69 conti da 5 anni (50 €) |", "|" + "---|" * 8]
o += [f"| {v} | {e(a(v)[CF])} | {pc(a(v)[DD])} | {e(a(v, '2023-12-11')[CF])} | {e(a(v, '2025-12-11')[CF])} | {e(a(v, T5, 10000)[CF])} | {pc(a(v, T5, 10000)[DD])} | {e(f[v].median())} |" for v in VAR]
o += ["", "I 69 conti si sovrappongono e comprendono gli anni usati per la selezione. Il risultato dell'ultimo anno da 50 € dipende molto dal lotto minimo: il vantaggio dell'uscita sul prezzo medio in quell'anno non viene dalla regola ([TRAILING_STOP.md](TRAILING_STOP.md)).", "", "## Note", "", "- **Non erano tutte nuove:** ora di ingresso e conferma dell'altro indice erano fra i 91 gruppi di [PERDITE.md](PERDITE.md), anche se come filtro e non come rischio ridotto. L'idea 5 è una variante di \"lascia correre\" di [TRAILING_STOP.md](TRAILING_STOP.md).",
      "- **Idea 5, regola ambigua:** ho interpretato \"successivo segnale di rientro in fuori\" come la prossima volta che l'RSI(2) supera 70 dopo un nuovo ingresso, e i 12 giorni contati dalla vendita della prima metà.", "- **Stop di emergenza:** Grok scrive di \"lasciare\" `StopEmergenzaZona = 2`, ma nell'Expert Advisor il valore di partenza è 0 (spento). Chi lo vuole deve impostarlo.", "- **Rischio diverso:** nella tabella del conto l'idea 4 rischia in media meno delle altre, quindi parte della differenza viene da lì.", "- **Troppe prove:** con questa sono più di 200 le varianti provate sugli stessi dati. Ogni nuova idea ha più probabilità di sembrare buona per caso.", "",
      "Per riprodurre: `python scripts/idee_grok.py dati/ .` e `python scripts/report_idee_grok.py dati/ .` (meno di 1 minuto in tutto)."]
open(f"{repo}/IDEE_GROK.md", "w").write("\n".join(o) + "\n")
print("\n".join(o))
