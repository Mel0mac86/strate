"""Scrive TRAILING_STOP.md dai risultati di trailing.py e trailing_conto.py. Uso: python scripts/report_trailing.py <cartella_repo>"""
import json, sys
import pandas as pd

repo = sys.argv[1]
U, N, X, W = (pd.read_csv(f"{repo}/risultati/trailing{f}.csv") for f in ("", "_vicini", "_conto", "_conto_finestre"))
S = json.load(open(f"{repo}/risultati/trailing_solidita.json"))
CF, DD, PF = "Capitale finale (€)", "Max drawdown", "Profit factor"
n2 = lambda v, d=2: f"{v:.{d}f}".replace(".", ",").replace("-", "−")
s1 = lambda v: f"{v:+.1f}".replace(".", ",").replace("-", "−")
g_ = lambda v: f"{v:g}".replace(".", ",")
pc = lambda v: f"{100 * v + 0.0:.0f}%".replace("-", "−")
e = lambda v: (f"{v:,.2f} €" if abs(v) < 1000 else f"{v:,.0f} €").replace(",", "X").replace(".", ",").replace("X", ".").replace("-", "−")
T5, L = "2021-12-11", "2004-12-11"
x = lambda v, da=T5: X[(X.variante == v) & (X.da == da)].iloc[0]
f = W.pivot(index="da", columns="variante", values=CF)
VAR = list(X.variante.unique())
ORA, ME, CO, DUE = VAR[:4]
sc, z, b = U[U.scelto], S["RUM"], S["B"]
nm, nb = N[N.strategia == "RUM"], N[N.strategia == "B"]
ore = lambda a: f"{(570 + 5 * int(a)) // 60}:{(570 + 5 * int(a)) % 60:02d}"


def nome(t):
    a, k = g_(t.a), g_(t.x)
    u = "giorni" if t.strategia == "B" else "candele da 5 minuti"
    return {"fisso": f"a {k} ATR dal massimo", "dopo": f"a {k} ATR dal massimo, solo dopo {a} ATR di guadagno", "quota": f"dopo {a} ATR di guadagno, restituisce al massimo il {pc(t.x)}", "chiusura": f"a {k} ATR, conta solo la chiusura della candela", "gradini": f"a {k} ATR, aggiornato ogni 30 minuti",
            "barre": "sotto il minimo di ieri" if t.strategia == "B" and t.x == 1 else f"sotto il minimo delle ultime {k} {u}" if t.strategia == "RUM" else f"sotto il minimo degli ultimi {k} {u}", "sera": f"a {k} ATR, solo dopo le {ore(t.a)}", "limite": f"sul limite della zona, controllato ogni {int(t.x) * 5} minuti",
            "media": f"sul prezzo medio della giornata, controllato ogni {int(t.x) * 5} minuti", "corre": ("dopo RSI > 70 non vende, segue il prezzo a " if t.strategia == "B" else "tiene anche se rientra nella zona, stop a ") + f"{k} ATR"}[t.tipo]


# le frasi del testo valgono solo se restano vere queste condizioni
assert set(zip(sc.strategia, sc.tipo, sc.x)) == {("RUM", "media", 1), ("RUM", "media", 6), ("B", "corre", 1)} and (sc.somma_dopo > sc.base_dopo).all()
assert ((nm.somma_p1 > nm.base_p1) & (nm.somma_p2 > nm.base_p2)).all() and (nm.somma_dopo > nm.base_dopo).sum() == 4 and (U[(U.strategia == "B") & (U.tipo != "corre")].somma_dopo < 47).all()
assert (nb[nb.x >= 1.25].somma_dopo < nb.base_dopo.iloc[0]).all() and x(ME)[CF] > x(ORA)[CF] and x(ME)[DD] > x(ORA)[DD] and x(CO)[DD] < x(ORA)[DD] and b["anni_meglio"] < b["anni"] / 2
nr = U[~U.tipo.isin(["media", "corre"])]
peggio = int((nr.somma_p1 + nr.somma_p2 < nr.base_p1 + nr.base_p2).sum())
assert peggio == len(nr) - int((nr.somma_p1 + nr.somma_p2 > nr.base_p1 + nr.base_p2).sum())
o = ["# Trailing stop provato in modi diversi", "", "**Strategia:** B 2% + zona di rumore 4%, costi inclusi. Scelta sul 2004–2021, verifica sugli ultimi 5 anni (11/12/2021 – 10/12/2026).", "", "> Non è una consulenza finanziaria: sono risultati passati di un backtest.", "", "## In breve", "",
     f"- **I trailing stop classici peggiorano la strategia:** distanza fissa, dopo un certo guadagno, a percentuale, sui minimi precedenti. Nel 2004–2021 {peggio} su {len(nr)} hanno guadagnato meno della versione attuale.",
     f"- **Uno funziona, sulla zona di rumore: uscire quando il prezzo torna oltre il prezzo medio della giornata.** Nei 5 anni 50 € diventano {e(x(ME)[CF])} invece di {e(x(ORA)[CF])}, con lo stesso calo. Sull'ultimo anno però non aiuta (vedi sotto).",
     f"- **Su B, vendere non subito ma con un trailing a 1 ATR** ha superato la selezione, ma è fragile: funziona solo con certe distanze, migliora {b['anni_meglio']} anni su {b['anni']} e sul conto aggiunge poco. Lo lascerei fuori.", "",
     "## L'uscita sul prezzo medio", "", "Ai controlli ogni 30 minuti si guarda anche il prezzo medio della seduta, cioè la media dalle 9:30 di New York di (massimo + minimo + chiusura) / 3 delle candele a 5 minuti.", "", "- **Acquisto:** esce se il prezzo è rientrato nella zona, come ora, **oppure se è sotto il prezzo medio**.", "- **Vendita allo scoperto:** al contrario.", "- Dopo l'uscita non rientra finché il segnale non cambia.", "",
     "Il prezzo medio segue lentamente il mercato, quindi fa da trailing stop senza farsi buttare fuori dalle oscillazioni normali. Assomiglia al VWAP usato nello studio originale, che qui non si può calcolare perché mancano i volumi.", "",
     "| Controllo ogni | 2004–2021 | Ultimi 5 anni |", "|---|---|---|"]
o += [f"| {int(t.x) * 5} minuti | {n2(t.somma_p1 + t.somma_p2, 1)} ATR ({s1(t.somma_p1 + t.somma_p2 - t.base_p1 - t.base_p2)}) | {n2(t.somma_dopo, 1)} ATR ({s1(t.somma_dopo - t.base_dopo)}) |" for t in nm.itertuples()]
o += ["", f"Fra parentesi la differenza con la versione attuale. Migliora nel 2004–2021 con ogni frequenza di controllo e in 4 casi su 5 dopo. Nella versione a 30 minuti migliora {z['anni_meglio']} anni su {z['anni']}. **Il vantaggio però è piccolo:** cambia solo {z['dopo']['cambiati']} trade su {z['dopo']['trade']} negli ultimi 5 anni, e pescando a caso le giornate il vantaggio sparisce nel {pc(z['prima']['prob_peggiora'])} dei casi nel 2004–2021 e nell'{pc(z['dopo']['prob_peggiora'])} dopo: è probabile, non certo.", "",
      "## B: lasciar correre il guadagno", "", "Quando l'RSI supera 70, invece di vendere si mette uno stop sotto il massimo raggiunto e si segue il prezzo.", "", "| Distanza dello stop | 2004–2021 | Ultimi 5 anni |", "|---|---|---|"]
o += [f"| {g_(t.x)} ATR | {n2(t.somma_p1 + t.somma_p2, 1)} ATR ({s1(t.somma_p1 + t.somma_p2 - t.base_p1 - t.base_p2)}) | {n2(t.somma_dopo, 1)} ATR ({s1(t.somma_dopo - t.base_dopo)}) |" for t in nb.itertuples()]
o += ["", f"Fra 0,25 e 1,1 ATR migliora, da 1,25 in poi negli ultimi 5 anni peggiora, perché la posizione resta aperta e fa perdere gli ingressi successivi. Quasi tutto il vantaggio viene da pochi periodi: i 5 giorni d'ingresso migliori valgono {s1(b['prima']['migliori_5'])} ATR su {s1(b['prima']['differenza'])} nel 2004–2021 e {s1(b['dopo']['migliori_5'])} su {s1(b['dopo']['differenza'])} dopo.", "",
      "## Sul conto da 50 €", "", "| Variante | 5 anni | Calo 5 anni | PF 5 anni | 3 anni | Ultimo anno | 22 anni (teorico) | Mediana di 69 conti da 5 anni | Batte la versione attuale |", "|" + "---|" * 9]
o += [f"| {'**' + v + '**' if v in (ORA, ME) else v} | {e(x(v)[CF])} | {pc(x(v)[DD])} | {n2(x(v)[PF])} | {e(x(v, '2023-12-11')[CF])} | {e(x(v, '2025-12-11')[CF])} | {e(x(v, L)[CF])} | {e(f[v].median())} | {'–' if v == ORA else pc((f[v] > f[ORA] * (1 + 1e-9)).mean())} |" for v in VAR]
o += ["", "I 69 conti si sovrappongono e comprendono gli anni usati per la scelta: la prova che conta sono gli ultimi 5 anni.", "", "**Correzione sull'ultimo anno.** Il salto da 61,64 € a 76,50 € non viene dalla regola: in quell'anno cambia solo 13 uscite, con effetto quasi nullo. Il resto è arrotondamento al lotto minimo su un conto molto piccolo. Nell'emulatore di MT4 l'Expert Advisor fa 77,66 € con l'uscita e 78,42 € senza; con 10.000 € sono 13.699 € e 13.903 €. Sui 5 anni invece il vantaggio resta: 63.909 € contro 56.830 €.", "", f"## Tutti gli {len(U)} trailing provati", "", "Somma dei risultati in ATR (escursioni medie giornaliere); fra parentesi la differenza con la versione attuale. In grassetto quelli che migliorano in tutte e due le metà del 2004–2021.", "", "| Strategia | Trailing stop | 2004–2021 | Ultimi 5 anni |", "|---|---|---|---|"]
for t in U.itertuples():
    p, q = t.somma_p1 + t.somma_p2, t.base_p1 + t.base_p2
    k = "**" if t.scelto else ""
    o.append(f"| {'B' if t.strategia == 'B' else 'Zona'} | {k}{nome(t)}{k} | {n2(p, 1)} ({s1(p - q)}) | {n2(t.somma_dopo, 1)} ({s1(t.somma_dopo - t.base_dopo)}) |")
o += ["", "## Limiti", "", f"- Con {len(U)} prove qualcuna può passare per caso. L'uscita sul prezzo medio è più credibile perché regge quasi sempre cambiando la frequenza di controllo e ha una logica già nota (il VWAP dello studio).", "- Lo stop è calcolato su candele a 5 minuti per la zona e giornaliere per B: il percorso dentro la candela non si conosce, e nel dubbio ho contato il caso peggiore.", "- L'uscita sul prezzo medio è nell'Expert Advisor `B_ZONA_RUMORE.mq4` dalla versione 1.10, con l'opzione `UscitaPrezzoMedio` ([B_ZONA_RUMORE.md](B_ZONA_RUMORE.md)).", "",
      "Per riprodurre: `python scripts/trailing.py dati/ .`, `python scripts/trailing_conto.py dati/ .` e `python scripts/report_trailing.py .` (meno di 1 minuto in tutto)."]
open(f"{repo}/TRAILING_STOP.md", "w").write("\n".join(o) + "\n")
print("\n".join(o))
