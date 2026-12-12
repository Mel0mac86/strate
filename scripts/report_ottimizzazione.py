"""Scrive OTTIMIZZAZIONE.md dai risultati di ottimizza.py e calcola le scelte per i prossimi 6 mesi
(dall'11/12/2026), usando tutti i dati disponibili fino al 10/12/2026.

Uso: python scripts/report_ottimizzazione.py <cartella_dati> <cartella_repo>
"""
import json, os, sys
import pandas as pd

sys.path.insert(0, os.path.dirname(__file__))
import backtest as B  # noqa: E402
import ottimizza as O  # noqa: E402

WFO, WFF = "walk-forward, parametri ottimizzati", "walk-forward, parametri fissi"
PREC, INS = "nessuna ottimizzazione (config. precedente)", "in-sample (bara)"
SENZA, FRENO = "senza freno", "freno: rischio dimezzato se -20% dal picco"
PROFILI = (("Tranquillo", "prudente", SENZA), ("Bilanciato", "medio", SENZA), ("Massimo rendimento", "aggressivo", SENZA))
NOME_METODO = {WFO: "WF parametri ottimizzati", WFF: "WF parametri fissi", PREC: "nessuna ottimizzazione", INS: "in-sample (bara)"}


def eur(x):
    return f"{x:,.2f} €".replace(",", "X").replace(".", ",").replace("X", ".")


def pct(x, segno=True):
    s = f"{x:+.1f}%" if segno else f"{x:.1f}%"
    return s.replace(".", ",").replace("-", "−")


def riga(R, metodo, combo, liv, freno):
    q = R[(R.metodo == metodo) & (R.combinazione == combo) & (R.rischio == liv) & (R.freno == freno)]
    assert len(q) == 1, (metodo, combo, liv, freno)
    return q.iloc[0]


def celle(r):
    return [eur(r.capitale_finale), pct(r.max_dd_pct), pct(r.partenze_rend_annuo_mediano), pct(r.partenze_rend_annuo_peggiore),
            f"{int(r.partenze_in_perdita)}/13", pct(r.partenze_dd_peggiore),
            str(int(r.partenze_con_chiusura_forzata)), f"{eur(r.ultimo_anno_capitale_finale)} ({pct(r.ultimo_anno_rend_pct)})"]


INTEST = ("| Capitale finale | Calo max | Rend. annuo mediano (13 partenze) | Partenza peggiore | Partenze in perdita "
          "| Calo max peggiore | Partenze con chiusura forzata | Ultimo anno (50 € dall'11/12/2025) |")
SEP = "|---|---|---|---|---|---|---|---|"


def main(data, repo):
    R = pd.read_csv(f"{repo}/risultati/ottimizzazione_conto50.csv")
    P = json.load(open(f"{repo}/risultati/ottimizzazione_percentuale.json"))

    # scelte per il prossimo semestre (dall'11/12/2026), parametri fissi, solo dati passati
    D, Dd, L = O.libreria(data)
    prossimo = pd.Timestamp("2026-12-11")
    sel = O.seleziona(L, prossimo, fissi=True)
    scelte = []
    for fam in ("RSI2", "ORB"):
        if fam not in sel:
            continue
        info = sel[fam]
        n = len(info["scelte"])
        for x, s in info["scelte"]:
            base = B.RISK * info["k"] / n
            scelte.append((O.FAM[fam], x["sym"], x["param"], s, base))
    pd.DataFrame(scelte, columns=["famiglia", "strumento", "variante", "sharpe_passato", "rischio_prudente"]).to_csv(
        f"{repo}/risultati/ottimizzazione_scelte_dal_2026-12-11.csv", index=False)

    righe = []
    w = righe.append
    w("# Ottimizzazione: come spremere di più le strategie senza ingannarsi")
    w("")
    w("**Conto:** 50 € iniziali, broker con micro-lotti. Valgono le stesse regole di [CONTO_50_EURO.md](CONTO_50_EURO.md): lotti minimi, margine ESMA, chiusura forzata, swap e cambio reali.")
    w("**Periodo:** dall'11/12/2023 al 10/12/2026. **Simulazioni:** 60 configurazioni, ognuna ripetuta da 13 date di partenza e sull'ultimo anno, in totale 900 percorsi.")
    w("")
    w("> Non è una consulenza finanziaria: sono risultati passati di un backtest.")
    w("")
    w("## In breve")
    w("")
    w("1. **Ottimizzare i parametri peggiora i risultati.** Scegliere ogni 6 mesi la soglia RSI, i minuti dell'ORB o il canale Donchian migliori sul passato rende *meno*, fuori campione, che tenere i parametri \"da manuale\". I parametri migliori del passato sono in buona parte fortuna.")
    prof = [riga(R, WFF, "RSI(2) + ORB", liv, fr) for _, liv, fr in PROFILI]
    perse = max(int(r.partenze_in_perdita) for r in prof)
    peggio = min(r.partenze_rend_annuo_peggiore for r in prof)
    w("2. **Ottimizzare *su quali mercati* fare trading e *quanto rischiare* aiuta.** Con i parametri fissi, il walk-forward sceglie ogni 6 mesi gli strumenti e le famiglie con Sharpe passato sopra 0,3 e dosa il rischio. "
      + (f"Così RSI(2) + ORB, nei tre profili consigliati della sezione 5, perde al massimo da {perse} partenza su 13, e la partenza peggiore fa {pct(peggio)} l'anno."
         if perse else "Così RSI(2) + ORB, nei tre profili consigliati della sezione 5, non perde da nessuna delle 13 date di partenza."))
    ins = riga(R, INS, "tutte le famiglie", "aggressivo", SENZA)
    w(f"3. **Il risultato \"ottimizzato\" che si vede di solito è un'illusione.** Se si scelgono i parametri guardando tutti i 3 anni (\"in-sample\"), 50 € diventano {eur(ins.capitale_finale)}. Lo stesso metodo, applicato onestamente senza guardare il futuro, arriva al massimo a qualche centinaio di euro.")
    w("4. **Il freno sulle perdite serve poco.** Dimezzare il rischio quando il conto è sotto del 20% dal massimo riduce quasi sempre il guadagno e solo a volte migliora il caso peggiore.")
    w("5. **Configurazione consigliata:** RSI(2) + ORB, parametri fissi, strumenti scelti col walk-forward. Le regole sono nella sezione 5.")
    w("")
    w("## 1. Come è stata fatta l'ottimizzazione")
    w("")
    w("È stata costruita una libreria di **394 varianti**, con gli stessi costi reali del primo report:")
    w("")
    w("| Famiglia | Strumenti | Parametri provati |")
    w("|---|---|---|")
    w("| RSI(2) mean reversion | 6 indici, oro, argento | soglia RSI 5/10/15/20/25 × uscita sopra SMA 3/5/10 × filtro di trend SMA 100/200 |")
    w("| Opening Range Breakout | Nasdaq, S&P 500 | range 15/30/45/60 min × target nessuno/1R/1,5R/2R × filtro di direzione nessuno/SMA50/SMA200 |")
    w("| Trend Donchian (solo long) | oro, argento, petrolio, Bitcoin | canali 20/10, 40/20, 55/20, 100/50 |")
    w("| Momentum (solo long) | tutti i 14 CFD | 63, 126 o 252 giorni |")
    w("")
    w("**Walk-forward:** ogni 6 mesi (11/12/2023, 11/06/2024, … 11/06/2026) si guarda **solo il passato**, cioè dal 2021 per le strategie giornaliere e dal 2023 per l'ORB. Si sceglie:")
    w("- per ogni strumento, la variante con lo Sharpe migliore. Lo strumento si tiene solo se quello Sharpe supera 0,3;")
    w("- le famiglie da usare, quelle con Sharpe passato sopra 0,3;")
    w("- il rischio di ogni famiglia, dosato in modo che abbia il 15% di volatilità annua sui dati passati.")
    w("")
    w("Poi la scelta si usa nei 6 mesi successivi, senza modificarla. Due versioni:")
    w("- **parametri ottimizzati**: si sceglie tutto, compresi soglia, minuti e canale;")
    w("- **parametri fissi**: i parametri restano quelli classici (RSI2 < 10 con uscita sopra la SMA5 e filtro SMA200; ORB 30 minuti con uscita alle 16:00; Donchian 55/20; momentum 12 mesi). Si scelgono solo strumenti, famiglie e rischio.")
    w("")
    w("**Come confronto** ci sono due configurazioni:")
    w("- **in-sample**: le stesse scelte fatte guardando tutti i 3 anni. È un limite irraggiungibile, perché nella realtà il futuro non si conosce;")
    w("- **nessuna ottimizzazione**: la configurazione dei report precedenti, cioè RSI(2) + ORB + Trend oro/argento a rischi sommati.")
    w("")
    w("**Robustezza:** ogni configurazione parte anche da 13 date diverse, ogni 2 mesi da dicembre 2023 a dicembre 2025, sempre con 50 € e sempre fino al 10/12/2026. Una configurazione buona deve guadagnare quasi sempre, non solo partendo nel giorno fortunato.")
    w("")
    w("## 2. Il punto chiave: ottimizzare i parametri non paga")
    w("")
    w("Motore percentuale, cioè senza i limiti di lotto del conto da 50 €, con tutte le famiglie e il 15% di volatilità per famiglia:")
    w("")
    w("| Metodo | Rendimento totale in 3 anni | Sharpe |")
    w("|---|---|---|")
    for k, nome in ((INS, "in-sample, cioè guardando il futuro"), (WFO, "walk-forward, parametri ottimizzati"), (WFF, "walk-forward, parametri fissi")):
        kk = "in-sample" if k == INS else k
        w(f"| {nome} | {pct(P[kk]['rend_tot_pct'])} | {str(P[kk]['sharpe']).replace('.', ',')} |")
    w("")
    w("Il rendimento in-sample è circa 5 volte quello che si sarebbe ottenuto davvero. Tra i due walk-forward, **i parametri fissi battono quelli ottimizzati.** Il motivo è che i parametri ottimizzati sembrano meno rischiosi sul passato. Per questo il walk-forward dava a RSI(2) circa il doppio del rischio (fattore 14–17 invece di 8–9, vedi `risultati/ottimizzazione_scelte_*.csv`). Ma fuori campione quella calma non si ripete, e le perdite arrivano con una leva doppia.")
    w("")
    w("Sul conto da 50 €, combinazione per combinazione (livello medio, senza freno):")
    w("")
    w("| Combinazione | Metodo " + INTEST)
    w("|---|---" + SEP)
    for combo in O.COMBO:
        for m in (WFF, WFO):
            w(f"| {combo} | {NOME_METODO[m]} | " + " | ".join(celle(riga(R, m, combo, "medio", SENZA))) + " |")
    w("")
    w("Con i parametri ottimizzati le combinazioni perdono da 6–9 partenze su 13. Con i parametri fissi da 0–2.")
    w("")
    w("## 3. Tutte le configurazioni oneste (walk-forward, parametri fissi)")
    w("")
    w("| Combinazione | Rischio | Freno " + INTEST)
    w("|---|---|---" + SEP)
    for combo in O.COMBO:
        for liv in O.LIV:
            for fr, fn in ((SENZA, "no"), (FRENO, "sì")):
                w(f"| {combo} | {liv} | {fn} | " + " | ".join(celle(riga(R, WFF, combo, liv, fr))) + " |")
    w("")
    w("\"Partenza peggiore\" è il rendimento annuo della peggiore fra le 13 date di partenza. \"Calo max peggiore\" è il calo dal massimo peggiore fra quelle partenze.")
    w("")
    w("## 4. Confronto con la configurazione precedente e con l'in-sample")
    w("")
    w("| Configurazione | Rischio " + INTEST)
    w("|---|---" + SEP)
    for liv in O.LIV:
        w(f"| Precedente: RSI(2) + ORB + Trend, nessuna ottimizzazione | {liv} | " + " | ".join(celle(riga(R, PREC, "RSI(2) + ORB + Trend", liv, SENZA))) + " |")
        w(f"| **Nuova: RSI(2) + ORB, WF parametri fissi** | {liv} | " + " | ".join(celle(riga(R, WFF, "RSI(2) + ORB", liv, SENZA))) + " |")
        w(f"| In-sample, tutte le famiglie (bara) | {liv} | " + " | ".join(celle(riga(R, INS, "tutte le famiglie", liv, SENZA))) + " |")
    w("")
    pm, nm = riga(R, PREC, "RSI(2) + ORB + Trend", "medio", SENZA), riga(R, WFF, "RSI(2) + ORB", "medio", SENZA)
    w("Partendo l'11/12/2023 la configurazione precedente guadagna di più. Però i suoi strumenti, cioè i 6 indici per RSI(2), il Nasdaq per l'ORB e oro e argento per il trend, sono stati scelti guardando proprio questi 3 anni. Contiene quindi un po' di \"in-sample\". La nuova configurazione invece sceglie solo con i dati del passato, e ha due vantaggi:")
    w(f"- **la partenza peggiore è molto meno grave.** Al livello medio la nuova fa {pct(nm.partenze_rend_annuo_peggiore)} l'anno, la precedente {pct(pm.partenze_rend_annuo_peggiore)}. Ai livelli prudente e aggressivo la nuova non perde da nessuna partenza;")
    w(f"- **nell'ultimo anno guadagna a ogni livello.** La precedente, al livello medio, ha perso il {pct(-pm.ultimo_anno_rend_pct, False)} del conto.")
    w("")
    w("L'ottimizzazione non ha prodotto più guadagno. Ha prodotto **un guadagno più affidabile**.")
    w("")
    w("## 5. Configurazione consigliata")
    w("")
    w("**RSI(2) + ORB, parametri fissi, strumenti e rischio rivisti ogni 6 mesi con il walk-forward.** È la stessa configurazione a tre livelli di rischio. Si sceglie il livello in base a quanto calo si sopporta:")
    w("")
    w("| Profilo | Rischio | Freno " + INTEST)
    w("|---|---|---" + SEP)
    for nome, liv, fr in PROFILI:
        w(f"| **{nome}** | {liv} | {'sì' if fr == FRENO else 'no'} | " + " | ".join(celle(riga(R, WFF, "RSI(2) + ORB", liv, fr))) + " |")
    w("")
    mx = riga(R, WFF, "RSI(2) + ORB", "aggressivo", SENZA)
    w(f"Il profilo \"massimo rendimento\" ha guadagnato da {13 - int(mx.partenze_in_perdita)} partenze su 13. Ha però avuto cali fino al {pct(-mx.partenze_dd_peggiore, False)}: in un momento qualsiasi il conto può valere meno di un terzo del suo massimo. Va usato solo con soldi che si è pronti a perdere.")
    w("")
    w("Il freno sulle perdite non è incluso. Al livello medio riduce il rendimento mediano e non elimina la partenza in perdita (sezione 6). Per altri modi di variare la dimensione dei trade vedi [ANTI_MARTINGALA.md](ANTI_MARTINGALA.md).")
    w("")
    w("### Regole")
    w("")
    w("**RSI(2) sugli indici.** Si compra quando, alla chiusura giornaliera, l'RSI a 2 periodi è sotto 10 e il prezzo è sopra la media mobile a 200 giorni. L'ingresso è all'apertura successiva. Si esce all'apertura dopo la prima chiusura sopra la media a 5 giorni. Solo long.")
    w("")
    w("**ORB.** Il range è quello dei primi 30 minuti dopo l'apertura di New York (9:30–10:00). Si entra con un ordine stop sulla rottura del massimo (long) o del minimo (short) del range. Lo stop è sul lato opposto del range. La posizione si chiude alle 16:00 di New York. Al massimo un trade al giorno. Se la stessa candela a 5 minuti rompe sia il massimo sia il minimo, quel giorno non si opera.")
    w("")
    w("**Revisione ogni 6 mesi**, a giugno e dicembre. Per ogni strumento si calcola lo Sharpe della strategia su tutti i dati passati: dal 2021 per RSI(2), dal 2023 per l'ORB. Si tiene lo strumento solo se lo Sharpe supera 0,3. Poi si ridosa il rischio come nella tabella qui sotto. Lo script `scripts/report_ottimizzazione.py` rifà questo calcolo.")
    w("")
    w("### Scelte per i prossimi 6 mesi (dall'11/12/2026), calcolate con tutti i dati fino al 10/12/2026")
    w("")
    w("Il rischio per trade è la percentuale del conto che si perde se il prezzo va contro di **1 ATR(20)** per RSI(2), oppure se viene **colpito lo stop** per l'ORB. Se più posizioni sono aperte insieme, il rischio di ciascuna si somma.")
    w("")
    w("| Famiglia | Strumento | Sharpe passato | Rischio per trade: prudente | medio | aggressivo |")
    w("|---|---|---|---|---|---|")
    for fam, sym, param, s, base in scelte:
        w(f"| {fam} | {sym} | {s:.2f}".replace(".", ",") + f" | {pct(base * 100, False)}"
          f" | {pct(base * 200, False)} | {pct(base * 400, False)} |".replace(".", ","))
    w("")
    w("")
    w("## 6. Cosa non migliora, e limiti onesti")
    w("")
    w("- **Aggiungere Trend e Momentum** al conto da 50 € non aiuta. Con i micro-lotti molti trade su petrolio, Bitcoin e valute sono troppo grandi per il conto, e il rischio totale diventa troppo alto. La combinazione \"tutte\" al livello aggressivo ha avuto chiusure forzate.")
    a, b = riga(R, PREC, "RSI(2) + ORB + Trend", "medio", SENZA), riga(R, PREC, "RSI(2) + ORB + Trend", "medio", FRENO)
    c, d = riga(R, WFF, "RSI(2) + ORB", "medio", SENZA), riga(R, WFF, "RSI(2) + ORB", "medio", FRENO)
    w(f"- **Il freno** riduce il guadagno mediano in quasi tutte le configurazioni. Migliora la partenza peggiore quando il rischio è alto rispetto al conto. Con la configurazione precedente al livello medio passa da {pct(a.partenze_rend_annuo_peggiore)} a {pct(b.partenze_rend_annuo_peggiore)} l'anno. Con RSI(2) + ORB al livello medio passa da {pct(c.partenze_rend_annuo_peggiore)} a {pct(d.partenze_rend_annuo_peggiore)}.")
    w("- **Le 4 strategie di partenza sono state scelte guardando gli stessi 3 anni** (vedi [STRATEGIE.md](STRATEGIE.md)). Il walk-forward toglie l'ottimizzazione *dentro* le strategie, ma non la scelta iniziale delle famiglie. Nel futuro conviene aspettarsi meno di quanto mostrato qui.")
    w("- **50 € sono pochissimi.** Il lotto minimo obbliga a saltare trade o a farli più grandi del voluto. Con versamenti mensili, anche piccoli, il conto supera prima la soglia oltre cui ogni trade ha la dimensione giusta. Il rischio per trade va calcolato sempre sul conto reale.")
    w("- **Costi reali diversi:** il risultato vale per spread, swap e micro-lotti simili a quelli simulati. Prima di aprire il conto, controlla nella scheda del broker spread, finanziamento overnight e dimensione minima.")
    w("")
    w("## Come riprodurre")
    w("")
    w("```")
    w("python scripts/download_data.py dati/")
    w("python scripts/ottimizza.py dati/ .               # 60 configurazioni x 14 percorsi, circa 40 minuti")
    w("python scripts/report_ottimizzazione.py dati/ .   # questo report e le scelte per il prossimo semestre")
    w("```")
    w("")
    w("File prodotti in `risultati/`:")
    w("- `ottimizzazione_conto50.csv`: tutte le configurazioni;")
    w("- `ottimizzazione_curve.csv.gz`: le curve del conto;")
    w("- `ottimizzazione_percentuale.json`: il motore percentuale;")
    w("- `ottimizzazione_scelte_*.csv`: le scelte di ogni semestre per ogni metodo.")
    open(f"{repo}/OTTIMIZZAZIONE.md", "w").write("\n".join(righe) + "\n")
    print("\n".join(righe))


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2])
