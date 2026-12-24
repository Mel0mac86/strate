"""Scrive PROVA_SOLIDA.md dai risultati di prova_solida.py. Uso: python scripts/report_prova_solida.py <cartella_repo>"""
import json, sys
import pandas as pd

repo = sys.argv[1]
W, X = pd.read_csv(f"{repo}/risultati/prova_solida.csv"), json.load(open(f"{repo}/risultati/prova_solida.json"))
def tondo(v):
    """Arrotonda per eccesso a 2 cifre significative: 278 -> 280 EUR."""
    p = 10 ** (len(str(int(v))) - 2)
    return f"{int(-(-v // p) * p):,} €".replace(",", ".")


oggi = X["oggi"]
amax = max(z["atr_eur"] for z in oggi.values())
f = lambda v, d=1: f"{100 * v + 0.0:+.{d}f}%".replace(".", ",").replace("-", "−")
pc = lambda v, d=0: f(v, d).lstrip("+")
e = lambda v: (f"{v:,.2f} €" if v < 1000 else f"{v:,.0f} €").replace(",", "X").replace(".", ",").replace("X", ".")
n = lambda v, d=2: f"{v:.{d}f}".replace(".", ",").replace("-", "−")
CF, CA, DD, FZ, SK = "Capitale finale (€)", "Rendimento annuo composto (CAGR)", "Max drawdown", "Chiusure forzate ESMA", "Saltati per lotto minimo"
b = W[(W.prova == "base") & (W.capitale == 10000)].iloc[0]
par, caso, leva, sc, ea, conf = W[W.prova == "parametri"], X["caso"], X["leva"], X["scenari"], X["ea"], X["confronto"]
r = lambda p: W[W.prova == p].iloc[0]
cap = lambda c, l: W[(W.prova == "capitale") & (W.capitale == c) & (W.lotto == l)].iloc[0]
eav = lambda p, c=1000: next(x for x in ea if x["prova"] == p and x["capitale"] == c)
h = {k: W[W.prova == f"partenze {k} anni"] for k in (1, 3, 5, 10)}
# le frasi del testo valgono solo se restano vere queste condizioni
assert all(c["python"] == c["ea"] == c["comuni"] for c in conf) and all(x["doppi"] == 0 and x["forzate"] == 0 for x in ea)
assert (par[CA] > 0).sum() == 45 and set(par[par[CA] < 0].variante.str[:5]) == {"RSI<5"} and caso["quota_meglio"] < .01 and r("costi x3.0")[CA] > .09
assert r("rischio 3%")[FZ] == 1 and r("rischio 4%")[FZ] == 4 and (h[10][CA] > 0).all() and cap(50, .01)[SK] == 44 and cap(100, .01)[SK] == 0 and cap(1000, .1)[SK] == 0 and cap(10000, 1)[SK] == 0
o = ["# Prova della strategia più solida: RSI(2) su S&P 500, Nasdaq e Dow", "",
     "**Regola:** compra se l'RSI a 2 periodi chiude sotto 10 con il prezzo sopra la media a 200 giorni; vende dopo la prima chiusura sopra la media a 5 giorni. Rischio 2% del conto a trade su 1 ATR. **Periodo:** 11/12/2003 – 10/12/2026, costi inclusi.", "",
     "> Non è una consulenza finanziaria: sono risultati passati di un backtest.", "", "## Esito", "", "| Prova | Esito | Risultato |", "|---|---|---|",
     f"| Costi tripli | superata | {f(r('costi x3.0')[CA])} l'anno invece di {f(b[CA])} |",
     f"| Altri parametri | superata | {(par[CA] > 0).sum()} combinazioni su {len(par)} in guadagno, mediana {f(par[CA].median())} l'anno |",
     f"| Ingressi a caso | superata | fa meglio del {pc(1 - caso['quota_meglio'], 1)} dei periodi spostati a caso |",
     f"| Expert Advisor in un emulatore di MT4 | superata | {conf[1]['comuni']} trade su {conf[1]['python']} uguali al backtest |",
     f"| Partenze diverse | in parte | {pc((h[1][CA] < 0).mean())} degli anni e {pc((h[5][CA] < 0).mean())} dei quinquenni in perdita |",
     f"| Calo massimo | **non superata** | {pc(b[DD])} al 2% di rischio |", f"| Leva | **non superata** | fino a {n(leva['massima'], 1)} volte il conto |",
     f"| Conto da 50 € oggi | **non superata** | {cap(50, .01)[SK]} trade su 102 saltati in 3 anni, calo del {pc(cap(50, .01)[DD]).lstrip('−')} |", "",
     "## 1. Quanto rischiare", "", "Conto da 10.000 €, 23 anni di fila (così il lotto minimo non conta).", "", "| Rischio a trade | Rend. annuo | Calo max | Sharpe | Chiusure forzate |", "|---|---|---|---|---|"]
for x in ("0.5%", "1%", "1.5%", "2%", "2.5%", "3%", "4%"):
    y = b if x == "2%" else r(f"rischio {x}")
    o.append(f"| {x.replace('.', ',')} | **{f(y[CA])}** | {pc(y[DD])} | {n(y.Sharpe)} | {y[FZ]} |")
o += ["", f"Oltre il 2,5% il rendimento crolla: al 3% arriva una chiusura forzata, al 4% il conto perde. Con il 2% il valore delle posizioni è in media {n(leva['media'], 1)} volte il conto quando è investito, e il {leva['giorno'][8:]}/{leva['giorno'][5:7]}/{leva['giorno'][:4]} è arrivato a **{n(leva['massima'], 1)} volte**: "
      "con una leva così, un calo del 10% in un giorno azzera il conto. In questi 23 anni non è successo mentre la strategia era così esposta, ma il giorno peggiore di uno dei 3 indici è stato " + f"{pc(leva['giorno_peggiore_mercato'])}. **Per questo in demo partirei dall'1%.**", "",
      "## 2. Partenze diverse", "", "Un conto nuovo ogni 3 mesi, rischio 2%.", "", "| Durata | Conti | Rend. annuo mediano | Peggiore | Migliore | In perdita |", "|---|---|---|---|---|---|"]
for k, g in h.items():
    o.append(f"| {k} {'anno' if k == 1 else 'anni'} | {len(g)} | {f(g[CA].median())} | {f(g[CA].min())} | {f(g[CA].max())} | {pc((g[CA] < 0).mean())} |")
o += ["", "## 3. Costi, stop e indici", "", "| Variante | Rend. annuo | Calo max | Profit factor |", "|---|---|---|---|", f"| **Standard** | **{f(b[CA])}** | {pc(b[DD])} | {n(b['Profit factor'])} |"]
for t, y in [("Spread e slippage x2", r("costi x2.0")), ("Spread e slippage x3", r("costi x3.0")), ("Costi in punti come oggi anche nel 2004", r("costi fissi in punti come oggi"))] + [
        (x.variante.replace("stop", "Stop di emergenza a").replace("senza", "Senza").replace(" ATR", " ATR"), x) for _, x in W[W.prova == "variante"].iterrows()]:
    o.append(f"| {t} | {f(y[CA])} | {pc(y[DD])} | {n(y['Profit factor'])} |")
o += ["", "Lo stop non risolve: a 2–3 ATR riduce un po' il calo e il rendimento, a 5 ATR peggiora entrambi. Per questo resta spento. Il modo efficace di ridurre il calo è rischiare meno.", "",
      "## 4. Altri parametri", "", "Rendimento annuo con soglia RSI, media lunga e media di uscita diverse (in grassetto quelli usati).", "", "| Soglia RSI | Media lunga | Uscita SMA 3 | Uscita SMA 5 | Uscita SMA 10 |", "|---|---|---|---|---|"]
P = par.set_index("variante")[CA]
for a in (5, 10, 15, 20):
    for m in (100, 150, 200, 250):
        o.append(f"| {a} | {m} | " + " | ".join(f"**{f(b[CA])}**" if (a, m, c) == (10, 200, 5) else f(P[f"RSI<{a} SMA{m} uscita{c}"]) for c in (3, 5, 10)) + " |")
assert ("RSI<10 SMA200 uscita5" in P.index) and abs(P["RSI<10 SMA200 uscita5"] - b[CA]) < 1e-9
o += ["", f"I parametri usati non sono un picco isolato: quelli vicini danno risultati simili. Nessuna combinazione evita però cali forti: il più piccolo è {pc(par[DD].max())}.", "",
      "## 5. È abilità o fortuna?", "",
      f"Ho spostato gli stessi {caso['trade']} trade in altri periodi, in {str(caso['prove'])[0]}.{str(caso['prove'])[1:]} modi diversi, sempre con il prezzo sopra la media a 200 giorni.", "",
      "| | Guadagno medio a trade, in ATR |", "|---|---|", f"| **Strategia vera** | **{n(caso['vero'], 3)}** |", f"| Ingressi spostati, media | {n(caso['medio'], 3)} |", f"| Ingressi spostati, il migliore 1% | da {n(caso['p99'], 3)} |", "",
      "Il segnale vale molto più di un acquisto qualsiasi. Attenzione però: ho scelto questa strategia dopo averne provate molte sugli stessi anni, quindi il vantaggio vero è probabilmente più piccolo.", "",
      "## 6. Cosa aspettarsi", "", "10.000 scenari, ricomponendo a caso blocchi di 3 mesi dei 23 anni, rischio 2%.", "", "| | 1 anno | 5 anni |", "|---|---|---|"]
for t, k in (("Rendimento mediano", "mediano"), ("Caso sfortunato (1 su 20)", "p5"), ("Caso fortunato (1 su 20)", "p95"), ("Probabilità di chiudere in perdita", "perdita"), ("Probabilità di dimezzare il conto", "meta"), ("Calo massimo tipico", "dd_mediano")):
    o.append(f"| {t} | " + " | ".join((f if k in ("mediano", "p5", "p95") else pc)(sc[y][k]) for y in ("1", "5")) + " |")
o += ["", "## 7. Quanto capitale serve oggi", "", "Gli indici valgono molto più che nel 2004, quindi anche il lotto minimo pesa di più. Ultimi 3 anni, rischio 2%; \"lotto\" è il numero minimo di contratti da 1 $ a punto.", "",
      "| Capitale | Lotto minimo 0,01 | Trade saltati | Lotto minimo 0,1 | Trade saltati | Lotto minimo 1 | Trade saltati |", "|" + "---|" * 7]
for c in (50, 100, 200, 500, 1000, 5000, 10000):
    o.append(f"| {e(c) if c >= 1000 else str(c) + ' €'} | " + " | ".join(f"{e(cap(c, l)[CF])} | {cap(c, l)[SK]} su 102" for l in (.01, .1, 1.0)) + " |")
o += ["", "Vicino al minimo il risultato è molto casuale: conta quali trade si aprono. Molti broker MT4 partono da 0,1, e con 50 € non si aprirebbe nessun trade.", "",
      f"**Chi parte oggi ha bisogno di più capitale.** La tabella parte da dicembre 2023, quando il Dow si muoveva in media di {n(oggi['US30']['atr_2023_eur'], 0)} € al giorno e il Nasdaq di {n(oggi['NAS100']['atr_2023_eur'], 0)} €. Al 10/12/2026 sono {n(oggi['US30']['atr_eur'], 0)} € e {n(oggi['NAS100']['atr_eur'], 0)} €. Capitale necessario adesso:", "",
      "| Rischio a trade | Lotto minimo | Per non saltare i trade (fino a 3 volte il rischio previsto) | Per rispettare il rischio previsto |", "|---|---|---|---|",
      *[f"| {pc(x)} | {str(l).replace('.', ',')} | circa {tondo(amax * l / x / 3)} | circa {tondo(amax * l / x)} |" for x in (.01, .02) for l in (.01, .1)], "",
      "## 8. L'Expert Advisor", "", "Il vero file `mql4/RSI2_ORB_4x.mq4`, con ORB spento, fatto girare in un emulatore di MT4 sui prezzi a 5 minuti degli ultimi 3 anni, con spread e swap, rischio 2%.", "",
      "| Conto | Trade EA | Trade backtest | Uguali | Finale EA | Finale backtest |", "|---|---|---|---|---|---|"]
for c in conf:
    o.append(f"| {e(c['capitale'])} | {c['ea']} | {c['python']} | {c['comuni']} | {e(c['finale_ea'])} | {e(c['finale_python'])} |")
o += ["", "| Situazione (conto da 1.000 €) | Finale | Trade doppi |", "|---|---|---|"]
for t, k in (("Normale", "Standard"), ("Entra 15 minuti dopo l'apertura", "Attesa di 15 minuti"), ("Entra 60 minuti dopo", "Attesa di 60 minuti"), ("Entra 150 minuti dopo", "Attesa di 150 minuti"), ("Terminale riavviato spesso", "riavvii"), ("Terminale spesso occupato", "occupato")):
    o.append(f"| {t} | {e(eav(k)['finale'])} | {eav(k)['doppi']} |")
o += ["", f"Con le impostazioni consegnate in `RSI2_3_indici_USA.set` (rischio 1%): 1.000 € → {e(eav('File .set')['finale'])} e 10.000 € → {e(eav('File .set', 10000)['finale'])} in 3 anni, con un calo massimo del {pc(eav('File .set', 10000)['calo_max']).lstrip('−')}.", "", "L'EA **non è ancora stato compilato in MetaEditor** né provato su un conto MT4.", "", "## Come provarla in demo", "",
      "1. Compila `mql4/RSI2_ORB_4x.mq4` in MetaEditor (F7).", "2. Attaccalo ai grafici di S&P 500, Nasdaq 100 e Dow Jones.", "3. Nelle proprietà dell'EA premi *Carica* e scegli `mql4/RSI2_3_indici_USA.set`: rischio 1% e ORB spento.",
      "4. Controlla `OffsetServerNY` come spiegato in [MQL4.md](MQL4.md) e il lotto minimo del tuo broker.", f"5. Usa un conto demo da almeno {tondo(amax * .01 / .01)} con lotto minimo 0,01, oppure {tondo(amax * .1 / .01)} con 0,1.", "6. Aspettati circa 2 trade al mese e valuta dopo almeno 6–12 mesi: con pochi trade il risultato è quasi solo fortuna.", "",
      "Per riprodurre: `python scripts/prova_solida.py dati/ . <cartella_lavoro>` e `python scripts/report_prova_solida.py .`"]
open(f"{repo}/PROVA_SOLIDA.md", "w").write("\n".join(o) + "\n")
print("\n".join(o))
