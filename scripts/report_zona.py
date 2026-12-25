"""Scrive B_ZONA_RUMORE.md: istruzioni dell'EA e metriche ottenute facendo girare il file .mq4 nell'emulatore (test_ea/esegui_zona.sh).
Uso: python scripts/report_zona.py <cartella_dati> <cartella_repo> <cartella_lavoro>"""
import os, sys
import pandas as pd

sys.path.insert(0, os.path.dirname(__file__))
import backtest as B, metriche as M  # noqa: E401,E402

data, repo, W = sys.argv[1:]
CF, DD, PF = "Capitale finale (€)", "Max drawdown", "Profit factor"
e = lambda v: (f"{v:,.2f} €" if abs(v) < 1000 else f"{v:,.0f} €").replace(",", "X").replace(".", ",").replace("X", ".").replace("-", "−")
n2 = lambda v: f"{v:.2f}".replace(".", ",").replace("-", "−")
pc = lambda v: f"{100 * v + 0.0:.0f}%".replace("-", "−")
X = pd.read_csv(f"{repo}/risultati/trailing_conto.csv")
py = lambda da: X[X.variante.str.startswith("Zona: uscita anche sul prezzo medio") & (X.da == da)].iloc[0]


def leggi(sc, cap):
    q = pd.read_csv(f"{W}/curva_{sc}.csv", header=None, names=["t", "v"])
    q.index = pd.to_datetime(q.t, unit="s")
    eq = pd.concat([pd.Series({q.index[0].normalize() - pd.Timedelta(days=1): float(cap)}), q.v])
    T = pd.read_csv(f"{W}/trade_{sc}.csv")
    v, p = T.pnl[T.pnl > 0], T.pnl[T.pnl <= 0]
    assert abs(T.pnl.sum() - (eq.iloc[-1] - cap)) < .01 * cap, (sc, T.pnl.sum(), eq.iloc[-1] - cap)
    return {**M.metriche_conto(eq, cap), "Trade": len(T), "Win rate": len(v) / len(T), PF: v.sum() / -p.sum(), "Vincita media (€)": v.mean(), "Perdita media (€)": p.mean(), "Trade migliore (€)": v.max(), "Trade peggiore (€)": p.min(),
            "B": T[T.strat == "B"].pnl.sum(), "ZONA": T[T.strat == "ZONA"].pnl.sum(), "nB": (T.strat == "B").sum(), "nZ": (T.strat == "ZONA").sum()}


R = {k: leggi(k, c) for k, c in (("m50_5", 50), ("m50_3", 50), ("m50_1", 50), ("stop_5", 50), ("s50_3", 50), ("s1000_3", 1000), ("s1000_1", 1000), ("senza_5", 50), ("senza_3", 50), ("senza_1", 50), ("senza_s50_3", 50),
                                        ("g10_5", 10000), ("senza_g10_5", 10000), ("g10_1", 10000), ("senza_g10_1", 10000))}
conf = open(f"{W}/confronto.txt").read()
# le frasi del testo valgono solo se restano vere queste condizioni
for sc in ("base", "riavvii", "ue", "senza"):
    assert f"{sc:10s} B   : Python 110, EA 110, identici 110" in conf and f"{sc:10s} ZONA: Python 1446, EA 1450, identici 1446" in conf
assert "occupato   ZONA: Python 1446, EA 1450" in conf and all(x.endswith("giornata 1" if x.startswith("occupato") else "giornata 0") for x in conf.splitlines() if "ZONA" in x)
v = pd.read_csv(f"{W}/trade_vivo.csv")
assert (v.strat == "ZONA").sum() == 0 and len(v) > 0 and R["senza_s50_3"][CF] < 50 and R["s50_3"]["nB"] < R["m50_3"]["nB"] / 4 and R["stop_5"][CF] < R["m50_5"][CF]
assert .88 < R["m50_5"][CF] / py("2021-12-11")[CF] < .92 and "uscite cambiate dal prezzo medio: 67 su 1446" in conf and R["g10_5"][CF] > R["senza_g10_5"][CF] and R["g10_1"][CF] < R["senza_g10_1"][CF]
eur = B.carica_daily(data, "EURUSD").close[:"2026-12-10"].iloc[-1]
AT = {s: B.carica_daily(data, s).atr[:"2026-12-10"].iloc[-1] / eur for s in ("NAS100", "SPX500")}     # euro persi su 1 ATR da un contratto da 1 unita'
minimo = lambda s, lotto, r: AT[s] * lotto / 3 / r
o = ["# Expert Advisor MT4: strategia B 2% + zona di rumore 4%", "", "File: [`mql4/B_ZONA_RUMORE.mq4`](mql4/B_ZONA_RUMORE.mq4)", "", "> Non è una consulenza finanziaria: i risultati sono un backtest. Provalo prima in demo.", "",
     "**Stato:** il file è stato provato in un emulatore di MT4, dove ripete tutti i trade del backtest. **Non è ancora stato compilato in MetaEditor**, che qui non è disponibile: se compilando compare un errore, basta mandarmi il messaggio.", "",
     "## Installazione", "", "1. In MT4: *File → Apri cartella dati → MQL4 → Experts*, copia lì `B_ZONA_RUMORE.mq4`.", "2. Aprilo in MetaEditor e premi F7 per compilarlo.", "3. Apri due grafici, **Nasdaq 100** e **S&P 500**, e attacca l'EA a entrambi con le stesse impostazioni. Il timeframe non conta.",
     "4. Attiva *AutoTrading* e, nelle proprietà dell'EA, *Consenti trading automatico*.", "5. Apri una volta i grafici M5 e D1 di tutti e due e scorri indietro: servono almeno un mese di candele a 5 minuti e 160 candele giornaliere.", "6. Il computer deve restare acceso e collegato, almeno dalle 15:30 alle 22:00 italiane, e all'apertura della giornata (mezzanotte italiana) per la strategia B. Meglio un VPS.", "",
     "## Cosa controllare prima", "", "- **`OffsetServerNY` (predefinito 7):** ore di differenza fra il server del broker e New York. Con un server GMT+2 d'inverno e GMT+3 d'estate è 7. Se non torna con l'orologio del PC, sul grafico compare un avviso e la zona di rumore non apre trade.",
     "- **`ServerOraLegaleUE`:** metti `true` se il server cambia l'ora con l'Europa invece che con gli USA.", "- **`SimboliAmmessi`:** se il broker chiama i due indici in modo diverso, aggiungi il nome. Su altri simboli l'EA non apre trade.", "- **Spread:** la zona di rumore vive di margini piccoli. Se lo spread supera lo 0,03% del prezzo (`MaxSpreadZona`) non entra. Nel backtest era circa 0,01%.",
     "- **Hedging:** le due strategie possono avere posizioni opposte sullo stesso indice. Serve un conto che lo permetta, come quasi tutti gli MT4 europei.", "",
     "## Quanto capitale serve", "", "Calcolato con la volatilità del 10/12/2026. Sotto queste cifre il lotto minimo rischia più di 3 volte il previsto e l'EA salta il trade. L'EA mostra sul grafico il valore esatto per il tuo broker.", "", "| Lotto minimo del broker | Zona, S&P 500 | Zona, Nasdaq | B, S&P 500 | B, Nasdaq |", "|---|---|---|---|---|"]
for l in (.01, .1, 1):
    o.append(f"| {n2(l) if l < .1 else str(l).replace('.', ',')} contratti (1 punto = {n2(l)} $) | " + " | ".join(f"{minimo(s, l, r):,.0f} €".replace(",", ".") for r in (.04, .02) for s in ("SPX500", "NAS100")) + " |")
o += ["", f"- **Con 50 € serve un broker con lotti da 0,01 contratti,** e anche così oggi il Nasdaq verrebbe in gran parte saltato finché il conto non cresce. Per fare tutti i trade servono circa {minimo('NAS100', .01, .02):.0f} €.",
      f"- **Con il lotto minimo più comune, 0,1 contratti, 50 € non bastano:** in 3 anni l'EA apre solo {R['s50_3']['nB']} trade di B invece di {R['m50_3']['nB']} e il risultato dipende dal caso: {e(R['s50_3'][CF])} con l'uscita sul prezzo medio, {e(R['senza_s50_3'][CF])} senza. Per fare tutti i trade servono circa {round(minimo('NAS100', .1, .02), -2):,.0f} €.".replace(",400 €", ".400 €"), "",
      "## Metriche dell'EA nell'emulatore", "", "Costi inclusi, fino al 10/12/2026.", "", "| Metrica | 50 €, 5 anni | 50 €, 3 anni | 50 €, ultimo anno | 1.000 €, lotto 0,1, 3 anni | 1.000 €, lotto 0,1, ultimo anno |", "|" + "---|" * 6]
cc = ("m50_5", "m50_3", "m50_1", "s1000_3", "s1000_1")
for k, f in ((CF, e), ("Rendimento annuo composto (CAGR)", pc), (DD, pc), (PF, n2), ("Sharpe", n2), ("Trade", lambda z: str(int(z))), ("Win rate", pc), ("Vincita media (€)", e), ("Perdita media (€)", e), ("Trade migliore (€)", e), ("Trade peggiore (€)", e), ("Mesi positivi", pc), ("Mese peggiore", pc)):
    o.append(f"| {k} | " + " | ".join(f(R[c][k]) for c in cc) + " |")
o += ["| Guadagno di B | " + " | ".join(f"{e(R[c]['B'])} ({R[c]['nB']} trade)" for c in cc) + " |", "| Guadagno della zona di rumore | " + " | ".join(f"{e(R[c]['ZONA'])} ({R[c]['nZ']} trade)" for c in cc) + " |",
      "| Backtest Python, stesso conto | " + " | ".join(e(py(d)[CF]) for d in ("2021-12-11", "2023-12-11", "2025-12-11")) + " | – | – |", "",
      f"**L'ultimo anno da 50 € va letto con cautela:** {e(R['m50_1'][CF])} nell'EA e {e(py('2025-12-11')[CF])} nel backtest. La differenza viene da pochi trade sul Nasdaq proprio al limite del lotto minimo, fatti in un caso e saltati nell'altro. Nessun conto ha avuto chiusure forzate.", "",
      f"**Sui 5 anni l'EA resta circa il 10% sotto il backtest** ({e(R['m50_5'][CF])} contro {e(py('2021-12-11')[CF])}), e lo stesso con 10.000 €. I trade sono gli stessi: cambia soprattutto il costo. Qui lo spread è fisso in punti, nel backtest è una percentuale del prezzo, quindi nel 2022–2024, con gli indici più bassi, l'EA paga di più. Il resto viene da 4 trade in più (vedi *Prove fatte*). Il numero dell'EA è il più prudente dei due.", "",
      "## Uscita sul prezzo medio: accesa o spenta", "", "L'opzione `UscitaPrezzoMedio` è **accesa** in partenza. Stesso EA, stessi costi:", "", "| Conto | Accesa | Calo | Spenta | Calo |", "|---|---|---|---|---|",
      *[f"| {t} | {e(R[a][CF])} | {pc(R[a][DD])} | {e(R[b][CF])} | {pc(R[b][DD])} |" for t, a, b in (("50 €, 5 anni", "m50_5", "senza_5"), ("50 €, 3 anni", "m50_3", "senza_3"), ("50 €, ultimo anno", "m50_1", "senza_1"), ("10.000 €, 5 anni", "g10_5", "senza_g10_5"), ("10.000 €, ultimo anno", "g10_1", "senza_g10_1"))], "",
      f"In 5 anni cambia 67 uscite su 1.446 e il guadagno cresce di poco. **Nell'ultimo anno non ha aiutato.** È un miglioramento piccolo e non certo: vedi [TRAILING_STOP.md](TRAILING_STOP.md).", "",
      "## Le regole dell'EA", "", "**Strategia B** (2% del conto su 1 ATR): compra all'apertura della giornata se alla chiusura precedente l'RSI(2) è sotto 15 e il prezzo sopra la media a 100 giorni. Vende all'apertura dopo che l'RSI ha superato 70.", "",
      "**Zona di rumore** (4% del conto su 1 ATR): ogni 30 minuti, dalle 10:00 alle 15:30 di New York, compra se il prezzo è sopra la zona, vende allo scoperto se è sotto. La zona è 1,5 volte il movimento medio di quell'ora nelle ultime 14 sedute. Esce quando il prezzo rientra o alle 15:59. Con `UscitaPrezzoMedio` esce, sempre ai controlli ogni 30 minuti, anche se il prezzo torna oltre il prezzo medio della giornata (media di (massimo + minimo + chiusura) / 3 delle candele a 5 minuti dalle 9:30), e poi non rientra finché il segnale non cambia. Non opera nei festivi e nelle sedute corte di New York.", "",
      "**Rischio in % del conto:** si ricalcola a ogni trade sul conto del momento. \"4% su 1 ATR\" vuol dire che si perde il 4% se il prezzo va contro di un'escursione giornaliera media: **non è una perdita massima garantita**.", "",
      f"**Nessuno stop loss,** come nel backtest. Se il computer si spegne con una posizione aperta, nessuno la chiude. Per avere uno stop presso il broker imposta `StopEmergenzaZona = 2` (in ATR): in 22 anni non è mai scattato, quindi non costa niente. Per B lascia 0, oppure 10 come protezione estrema: uno stop a 5 ATR negli ultimi 5 anni costava poco ({e(R['stop_5'][CF])} invece di {e(R['m50_5'][CF])}), ma nel 2004–2021 toglieva circa un terzo del guadagno di B ([PERDITE.md](PERDITE.md)).", "",
      "## Prove fatte", "", "Periodo 11/12/2021 – 10/12/2026, confronto trade per trade con il backtest (giorno, direzione, prezzo di entrata e di uscita).", "", "| Prova | Risultato |", "|---|---|", "| Normale | 110 trade su 110 di B e 1.446 su 1.446 della zona di rumore identici |", "| Uscita sul prezzo medio spenta | identici al backtest senza quell'uscita |", "| Riavvii continui dell'EA | identici, nessun doppione |",
      "| Server con ora legale europea | identici |", "| Terminale occupato due volte su tre | stessi trade, entrate e uscite al prezzo successivo. Una posizione chiusa la notte del 4/2/2026, perché mancavano i prezzi dopo le 15:40 |", "| Ora del server impostata male | avviso sul grafico e nessun trade della zona di rumore |", "",
      "L'EA fa 4 trade in più del backtest, tutti sul Nasdaq il 4/5/2022 e il 4/2/2026: in quei giorni nei dati mancano le candele prima delle 16:00 e il backtest non operava.", "", "**Tester di MT4:** prova un solo simbolo alla volta, quindi i risultati saranno diversi da quelli del conto unico. Serve lo storico M5.", "",
      "Per rifare le prove: `bash test_ea/esegui_zona.sh dati/ /tmp/ea_zona` (circa un minuto). Confronto con le altre strategie: [ORB_CONTRO_B.md](ORB_CONTRO_B.md)."]
open(f"{repo}/B_ZONA_RUMORE.md", "w").write("\n".join(o) + "\n")
print("\n".join(o))
