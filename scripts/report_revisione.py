"""Scrive REVISIONE.md e mette l'avviso in testa ai report precedenti (si puo' rieseguire: l'avviso non si duplica).
Uso: python scripts/report_revisione.py <cartella_repo>"""
import json, os, re, sys
import pandas as pd

INIZIO, FINE = "<!-- avviso-revisione -->", "<!-- /avviso-revisione -->"
REPORT = ["STRATEGIE", "CONTO_50_EURO", "METRICHE", "ULTIMO_ANNO", "METRICHE_DAL_2025-12-11", "OTTIMIZZAZIONE", "ANTI_MARTINGALA",
          "MARTINGALA", "TABELLA_METRICHE", "MASSIMIZZA_CAGR", "DOPPIA_POSIZIONE", "COMBINAZIONI", "RISCHIO_CRESCENTE",
          "SOGLIA_RISCHIO_FISSO", "DETTAGLIO_SOGLIA_10"]


def n(x, d=1, segno=False):
    x = round(float(x), d) + 0.0  # niente "-0,0"
    return (f"{x:+.{d}f}" if segno else f"{x:.{d}f}").replace(".", ",").replace("-", "−")


def pc(x):
    return n(x, 1, True) + "%"


def eur(x):
    return n(x, 2) + " €"


def main(repo):
    r = f"{repo}/risultati"
    J = json.load(open(f"{r}/verifica_storica.json"))
    F = {(x["selezione"], x["livello"]): x for x in J["finestre_3_anni"]}
    Q = pd.read_csv(f"{r}/verifica_storica_4_strategie.csv")
    P = pd.read_csv(f"{r}/verifica_storica_periodi.csv")
    S = {x["test"]: x for x in J["stress"]}
    fuori, dentro = "tutto fuori campione (2004-2023)", "periodo di scelta (2023-2026)"
    q = lambda s, p, c="pct": Q[(Q.strategia == s) & (Q.periodo == p) & (Q.costi == c)].iloc[0]
    spx = "S&P 500 comprato e tenuto (senza leva, senza dividendi)"
    a4, w4 = F[("EA (scelte di oggi)", 4)], F[("walk-forward 3 anni", 4)]
    base = S["base"]
    # le frasi del testo devono restare vere se i dati cambiano
    assert base["capitale_finale"] == 266.1 and base["cagr_mediano_pct"] == 74.7
    assert a4["cagr_mediano_pct"] < 0 and w4["cagr_mediano_pct"] < 0 and min(a4["in_perdita_pct"], w4["in_perdita_pct"]) > 50
    strategie = ["RSI(2), 6 indici", "ORB Nasdaq 30 minuti", "Trend oro/argento", "Momentum 12 mesi, 14 CFD"]
    assert all(q(s, fuori).sharpe < q(spx, fuori, "zero").sharpe and q(s, fuori).sharpe < q(s, dentro).sharpe / 3 for s in strategie)
    assert S["costi x3"]["cagr_mediano_pct"] < 0 < S["costi x2"]["cagr_mediano_pct"]

    o = ["# Revisione di tutto il lavoro", "",
         "Ho ricontrollato motore di backtest, conclusioni ed Expert Advisor. **La conclusione principale cambia.**", "",
         "> Non è una consulenza finanziaria: sono risultati passati di un backtest.", "", "## In breve", "",
         f"1. **La configurazione \"migliore\" (RSI(2) + ORB a 4x) non regge fuori dal periodo in cui è stata scelta.** Sulle finestre di 3 anni fra il 2004 e il 2023 ha perso soldi nel {a4['in_perdita_pct']}% dei casi. La chiusura forzata è scattata nel {a4['forzate_pct']}% dei casi e il CAGR mediano è {pc(a4['cagr_mediano_pct'])}. **Non va usata con soldi veri.**",
         "2. **Vale per tutte e 4 le strategie di partenza.** Prima del dicembre 2023 rendevano poco o niente. Erano state scelte perché erano andate bene proprio nei 3 anni del test.",
         f"3. **Il backtest dell'ORB era troppo ottimista.** Saltava i giorni in cui la stessa candela toccava massimo e minimo del range, che dal vivo sono perdite. Corretto l'errore, a 4x 50 € diventano {eur(base['capitale_finale'])} invece di 372,13 €, e il CAGR mediano è {pc(base['cagr_mediano_pct'])} invece di +92,9%.",
         "4. **L'Expert Advisor consegnato prima aveva difetti seri.** Ora è corretto e provato in un emulatore: riproduce i trade del backtest quasi uno per uno. Va ancora compilato in MetaEditor.", "",
         "## 1. La verifica che mancava: 2004–2023", "",
         "I report precedenti usano dicembre 2023 – dicembre 2026, più i 3 anni prima come controllo. OANDA però ha le candele dal 2003, a 5 minuti per Nasdaq e S&P 500. Le stesse regole, con gli stessi parametri, sono state provate su tutto questo periodo. Gli anni 2004–2020 non erano mai stati guardati; il 2021–2023 era già servito come controllo e per il primo walk-forward.", "",
         "**Sharpe per periodo, al netto dei costi** (sotto 0,3 un vantaggio è difficile da distinguere dal caso):", ""]
    per = ["2004-2007", "2008-2009", "2010-2014", "2015-2019", "2020-2023", fuori, dentro]
    o += ["| Strategia | " + " | ".join(["2004–07", "2008–09", "2010–14", "2015–19", "2020–23", "**2004–2023**", "2023–26 (periodo di scelta)"]) + " |", "|---" * 8 + "|"]
    for s in strategie + [spx]:
        c = "zero" if s == spx else "pct"
        o.append(f"| {s} | " + " | ".join(f"**{n(q(s, p, c).sharpe, 2)}**" if p == fuori else n(q(s, p, c).sharpe, 2) for p in per) + " |")
    ps = lambda s, p: P[(P.costi == "pct") & (P.serie == s) & (P.periodo == p)].iloc[0]
    o += ["", f"Il trend su oro e argento parte dal 2007, il momentum aggiunge i mercati man mano che ci sono i dati. L'S&P 500 comprato e tenuto fermo, senza leva, ha reso {pc(q(spx, fuori, 'zero').cagr_pct)} l'anno, più di ognuna delle 4 strategie ({', '.join(pc(q(s, fuori).cagr_pct) for s in strategie)}). Il suo calo massimo è stato però {pc(q(spx, fuori, 'zero').max_dd_pct)}.", "",
          f"Il pezzo più debole è l'ORB: Sharpe {n(ps('ORB NAS100', fuori).sharpe, 2)} sul Nasdaq e {n(ps('ORB SPX500', fuori).sharpe, 2)} sull'S&P 500. Il più solido è RSI(2) sul Nasdaq, con {n(ps('RSI(2) NAS100', fuori).sharpe, 2)}: positivo, ma lontano da quanto servirebbe per rischiare a 4x.", "",
          "**Il conto da 50 € su tutte le finestre di 3 anni** (una partenza ogni 3 mesi, fine entro il 10/12/2023, con micro-lotti, margine e chiusura forzata):", "",
          "| Selezione | Livello | Finestre | CAGR mediano | Dal 25° al 75° percentile | Peggiore / migliore | In perdita | Finite sotto 25 € | Con chiusura forzata | Calo max mediano |", "|---" * 10 + "|"]
    nomi = {"EA (scelte di oggi)": "Strumenti e rischi di oggi", "walk-forward 3 anni": "Scelti ogni 6 mesi sui 3 anni precedenti"}
    for (s, l), x in F.items():
        o.append(f"| {nomi[s]} | {l}x | {x['finestre']} | {pc(x['cagr_mediano_pct'])} | {pc(x['cagr_25pct'])} / {pc(x['cagr_75pct'])} | {pc(x['cagr_min_pct'])} / {pc(x['cagr_max_pct'])} | {x['in_perdita_pct']}% | {x['sotto_25_euro_pct']}% | {x['forzate_pct']}% | {pc(x['dd_mediano_pct'])} |")
    k = J["costo_pct_per_lato"]
    o += ["", "Le finestre si sovrappongono, quindi non sono prove indipendenti. Il messaggio però è lo stesso con i due metodi di selezione e a tutti i livelli: non c'è un vantaggio stabile da moltiplicare con la leva.", "",
          f"**Costi usati:** spread e slippage in percentuale del prezzo uguali a quelli di oggi (per lato {n(k['NAS100'], 4)}% sul Nasdaq, {n(k['SPX500'], 4)}% sull'S&P 500). È un'ipotesi favorevole, perché vent'anni fa costava di più. Con i costi di oggi in punti l'ORB va molto peggio (`risultati/verifica_storica_periodi.csv`). I tassi per lo swap prima del 2020 sono approssimati.", "",
          "**Controlli sui dati:** in ogni anno dal 2003 la volatilità balza alle 9:30 di New York, quindi gli orari sono allineati. Anche a costi zero le 4 strategie restano sotto l'S&P 500 fermo.", ""]
    assert all(q(s, fuori, "zero").sharpe < q(spx, fuori, "zero").sharpe for s in strategie)
    o += ["## 2. L'errore nel backtest dell'ORB", "",
          "Se la prima candela che rompe il range ne tocca sia il massimo sia il minimo, l'ordine è scattato e lo stop è stato colpito: è una perdita certa. Il motore invece saltava il giorno. Nel periodo di test sono solo 8 casi fra Nasdaq e S&P 500 (12 contando tutto il 2023), ma a 4x contano molto.", "",
          "| Variante (dal 2023 al 2026) | Capitale finale prima | Corretto | CAGR mediano prima | Corretto | Partenza peggiore prima | Corretto | Partenze con chiusura forzata prima | Corretto |", "|---" * 9 + "|"]
    va, vn = pd.read_csv(f"{r}/massimizza_cagr.csv").set_index("variante"), pd.read_csv(f"{r}/corretti/massimizza_cagr.csv").set_index("variante")
    da, dn = pd.read_csv(f"{r}/doppia_posizione.csv").set_index("variante"), pd.read_csv(f"{r}/corretti/doppia_posizione.csv").set_index("variante")
    righe = [(v, va.loc[v], vn.loc[v]) for v in ("Standard 1x", "Standard 2x", "Standard 3x", "Standard 4x", "Standard 5x", "Standard 6x", "RSI(2) 1x, ORB 0.5x", "Martingala morbida 4x", "D'Alembert 4x")]
    righe += [(f"Doppia posizione {v}", da.loc[v], dn.loc[v]) for v in ("2 × 4x", "2 × 2x")]
    for nome, a, b in righe:
        o.append(f"| {nome} | {eur(a.capitale_finale)} | **{eur(b.capitale_finale)}** | {pc(a.partenze_rend_annuo_mediano)} | **{pc(b.partenze_rend_annuo_mediano)}** | {pc(a.partenze_rend_annuo_peggiore)} | **{pc(b.partenze_rend_annuo_peggiore)}** | {int(a.partenze_con_chiusura_forzata)}/13 | **{int(b.partenze_con_chiusura_forzata)}/13** |")
    assert vn.loc["Martingala morbida 4x"].partenze_con_chiusura_forzata == 1 == vn.loc["D'Alembert 4x"].partenze_con_chiusura_forzata
    o += ["", "Tutti i test precedenti sono stati rifatti con il motore corretto: i numeri sono in `risultati/corretti/`. Le differenze più importanti:",
          "- **RSI(2) 1x + ORB 0,5x** ora batte lo standard 4x per capitale finale, CAGR mediano e partenza peggiore. È un altro segno che l'ORB aggiunge rischio più che rendimento;",
          "- **martingala morbida e D'Alembert** ora fanno scattare una chiusura forzata e hanno una partenza in forte perdita;",
          "- **l'S&P 500 esce dalla selezione ORB** per i prossimi 6 mesi: il suo Sharpe passato scende sotto la soglia di 0,3.", "",
          "Bastano 8 trade per spostare così tanto il risultato: vuol dire che i numeri di un conto da 50 € a leva alta dipendono molto dal caso.", "",
          "## 3. Prova di resistenza sul 2023–2026", "", "RSI(2) + ORB a 4x, motore corretto, 13 date di partenza:", "",
          "| Prova | Capitale finale | CAGR mediano | Partenza peggiore | Partenze in perdita | Calo max peggiore |", "|---" * 6 + "|"]
    for x in S.values():
        o.append(f"| {x['test'].replace('base', 'Base')} | {eur(x['capitale_finale'])} | {pc(x['cagr_mediano_pct'])} | {pc(x['cagr_peggiore_pct'])} | {x['in_perdita']}/13 | {pc(x['dd_peggiore_pct'])} |")
    o += ["", "Entrare con RSI(2) mezz'ora o un'ora dopo l'apertura, quando lo spread è più stretto, cambia poco. I costi invece contano molto: se sul tuo broker spread e slippage sono il triplo di quelli simulati, la strategia perde anche nel suo periodo migliore.", "",
          "## 4. L'Expert Advisor", "",
          "Difetti della prima versione, trovati rileggendola e facendola girare in un emulatore sui prezzi 2023–2026:", "",
          "| Difetto | Effetto | Ora |", "|---|---|---|",
          "| Nessun controllo su festivi USA e sedute corte | 40 posizioni ORB rimaste aperte oltre la giornata, in 21 giorni diversi | L'ORB non opera in quei giorni |",
          "| Il ritardo d'ingresso si contava dalla mezzanotte del server | Sul DAX, nei dati OANDA, due giorni su tre il primo prezzo arriva oltre il limite di 180 minuti: ingresso saltato | Si conta dal primo prezzo del giorno |",
          "| Se un solo ordine era attivo e veniva stoppato, l'EA poteva piazzarne altri | Secondo trade nello stesso giorno | Lo stato dipende dai ticket, anche dopo un riavvio |",
          "| Avviato a seduta iniziata, entrava in ritardo | Trade che nel backtest non esistono | Se il range è già rotto, salta il giorno |",
          "| ORB da spegnere a mano su tre grafici | Facile dimenticarsene | Parte solo sui simboli in `SimboliORB` |",
          "| Ricalcolo completo a ogni tick | Lento, soprattutto nello Strategy Tester | Una volta al giorno |", "",
          "Altre aggiunte: avviso sul grafico se `OffsetServerNY` sembra sbagliato, gestione dell'ora legale europea, niente messaggi ripetuti a raffica.", "",
          "**Confronto con il backtest**, stessi strumenti, senza spread (`bash test_ea/esegui.sh`): 741 trade ORB su 741 e 161 trade RSI(2) su 163 coincidono per giorno e prezzo di ingresso e di uscita. Fanno eccezione un giorno ambiguo, dove cambia la direzione ma non la perdita, e un giorno con dati mancanti in cui opera solo l'EA. I due RSI(2) mancanti sono un segnale già in corso il primo giorno e un trade saltato per il lotto minimo. Con riavvii continui, terminale occupato, StopLevel alto o EA spento all'apertura non compaiono mai trade doppi né posizioni ORB tenute oltre la giornata.", "",
          "L'emulatore compila il vero file `.mq4` con un compilatore C++. **Non sostituisce MetaEditor**: la compilazione vera e la prova in demo restano da fare.", "",
          "## 5. Cosa fare adesso", "",
          "- **Non usare la configurazione a 4x con soldi veri.** Se vuoi vedere l'EA all'opera, usa un conto demo.",
          "- **Abbassare il livello non basta.** A 1x i cali sono più piccoli, ma il CAGR mediano 2004–2023 è vicino a zero: "
          f"{pc(F[('EA (scelte di oggi)', 1)]['cagr_mediano_pct'])} e {pc(F[('walk-forward 3 anni', 1)]['cagr_mediano_pct'])} con i due metodi di selezione.",
          "- **Prima di fidarsi di una nuova strategia**, provarla subito con `scripts/verifica_storica.py` su tutti gli anni disponibili, non solo sugli ultimi 3.", "",
          "## Come riprodurre", "", "```", "pip install -r requirements.txt", "python scripts/download_data.py dati/",
          "python scripts/test_motore.py                      # test del motore, pochi secondi",
          "python scripts/verifica_storica.py dati/ .         # sezioni 1 e 3, meno di un minuto",
          "python scripts/report_revisione.py .               # questo report",
          "bash test_ea/esegui.sh dati/ /tmp/ea               # EA contro backtest, circa un minuto",
          "python scripts/prossime_scelte.py dati/ 2027-06-11 # revisione semestrale", "```", "",
          "I report precedenti e i loro file in `risultati/` restano come erano, con un avviso in testa. Per riottenere quei numeri: `AMBIGUE_SALTATE = True` in `scripts/backtest.py`."]
    open(f"{repo}/REVISIONE.md", "w").write("\n".join(o) + "\n")

    avviso = (f"{INIZIO}\n> **Avviso (dicembre 2026):** questo report è superato da [REVISIONE.md](REVISIONE.md). I risultati valgono solo per il 2023–2026, "
              "il periodo su cui le strategie sono state scelte: sul 2004–2023 non reggono. I numeri che includono l'ORB sono inoltre "
              f"troppo ottimisti (quelli corretti sono in `risultati/corretti/`). **Da non usare per operare con soldi veri.**\n{FINE}\n")
    for f in REPORT:
        p = f"{repo}/{f}.md"
        s = re.sub(re.escape(INIZIO) + ".*?" + re.escape(FINE) + "\n\n?", "", open(p).read(), flags=re.S)
        titolo, resto = s.split("\n", 1)
        open(p, "w").write(f"{titolo}\n\n{avviso}\n{resto.lstrip(chr(10))}")


if __name__ == "__main__":
    main(sys.argv[1])
