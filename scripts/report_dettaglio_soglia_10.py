"""Scrive DETTAGLIO_SOGLIA_10.md dai risultati di dettaglio_soglia_10.py.

Uso: python scripts/report_dettaglio_soglia_10.py <cartella_repo>
"""
import os, sys
import numpy as np
import pandas as pd

sys.path.insert(0, os.path.dirname(__file__))
from report_ottimizzazione import eur, pct  # noqa: E402
from report_anti_martingala import num  # noqa: E402

N, C10, F10, M10 = ("Normale 4x (nessun cambio)", "10% del conto da 100 €", "10 € fissi a trade da 100 €",
                    "10% del conto come margine da 100 €")
ULTIMO = "2025-12-11"


def data_it(s):
    return pd.Timestamp(s).strftime("%d/%m/%Y") if isinstance(s, str) and s else "mai"


def main(repo):
    P = pd.read_csv(f"{repo}/risultati/dettaglio_soglia_10_partenze.csv")
    E = pd.read_csv(f"{repo}/risultati/dettaglio_soglia_10_chiusure_forzate.csv")
    K = pd.read_csv(f"{repo}/risultati/dettaglio_soglia_10_curve.csv", index_col=0, parse_dates=True)
    tredici = P[P.partenza != ULTIMO]
    S = {}
    for v in P.variante.unique():
        t = tredici[tredici.variante == v]
        p0 = t[t.partenza == "2023-12-11"].iloc[0]
        u = P[(P.variante == v) & (P.partenza == ULTIMO)].iloc[0]
        S[v] = dict(p0=p0, mediano=float(np.median(t.cagr_pct)), peggiore=float(t.cagr_pct.min()),
                    in_perdita=int((t.finale < 50).sum()), forzate=int((t.chiusure_forzate > 0).sum()),
                    raggiunta=int((t.soglia_raggiunta_il.notna()).sum()), dd_peggiore=float(t.calo_max_pct.min()),
                    ultimo=float((u.finale / 50 - 1) * 100), rischio_max=float(t.rischio_max_dopo_pct.max()),
                    jp225=int(t.trade_jp225.sum()))
    c, f, m, n = S[C10], S[F10], S[M10], S[N]
    ec = E[E.variante == C10].reset_index(drop=True)
    # le affermazioni del testo devono valere sui dati
    assert c["forzate"] == c["raggiunta"] == 13 and c["in_perdita"] == 13
    assert m["forzate"] == 0 and m["in_perdita"] == 0 and m["p0"].calo_max_pct > n["p0"].calo_max_pct
    assert m["mediano"] > n["mediano"] and m["peggiore"] > n["peggiore"] and m["p0"].finale < n["p0"].finale
    assert f["forzate"] > 0 and f["in_perdita"] > 0
    feb26 = tredici[(tredici.variante == M10) & (tredici.soglia_raggiunta_il.isin(["2026-02-09", "2025-10-21"]))].partenza
    fin = tredici.pivot(index="partenza", columns="variante", values="finale")
    assert len(feb26) == 4 and (fin.loc[feb26, M10] > 1.5 * fin.loc[feb26, N]).all()
    primi = ["2023-12-11", "2024-02-01", "2024-04-01", "2024-06-01"]
    assert (fin.loc[primi, M10] < fin.loc[primi, N]).all()
    M5, M15, M20, M0 = tuple(f"{x} del conto come margine da 100 €" for x in ("5%", "15%", "20%")) + ("10% del conto come margine fin dall'inizio",)
    assert S[M5]["mediano"] < n["mediano"] and S[M0]["in_perdita"] > 0
    jp = tredici.pivot(index="partenza", columns="variante", values="pnl_jp225")
    njp = tredici.pivot(index="partenza", columns="variante", values="trade_jp225")
    quota = (jp.loc[feb26, M10] - jp.loc[feb26, N]) / (fin.loc[feb26, M10] - fin.loc[feb26, N])
    assert (njp.loc[feb26, N] <= 1).all() and (njp.loc[feb26, M10] == 7).all() and (quota > 0.7).all()
    assert S[M15]["rischio_max"] > 25 and S[M10]["rischio_max"] > 15
    assert (njp.loc[["2024-12-01", "2025-02-01", "2025-12-01"], M15] > njp.loc[["2024-12-01", "2025-02-01", "2025-12-01"], M10]).all()
    assert len(ec) == 3 and c["p0"].finale < 15
    t13 = tredici.pivot(index="partenza", columns="variante", values="finale")
    assert (t13[M10] > 50).all()

    o = []
    a = o.append
    a("# Conto da 50 €: dai 100 € in poi capitale di rischio del 10%")
    a("")
    a("**Configurazione:** RSI(2) + ORB con walk-forward e parametri fissi, regola normale a 4x il livello prudente ([MASSIMIZZA_CAGR.md](MASSIMIZZA_CAGR.md)). **Conto:** 50 € iniziali, micro-lotti, costi, swap, lotti minimi, margine ESMA e chiusura forzata reali. **Periodo:** dall'11/12/2023 al 10/12/2026, più 13 date di partenza (ognuna da 50 €) e l'ultimo anno.")
    a("")
    a("> Non è una consulenza finanziaria: sono risultati passati di un backtest.")
    a("")
    a("**La regola:** si parte da 50 € con la regola normale. Quando il conto arriva a 100 € si passa a un capitale di rischio del 10% e non si torna più indietro. \"Capitale di rischio del 10%\" si può intendere in tre modi, e li ho provati tutti:")
    a("")
    a("1. **10% del conto a trade:** ogni trade rischia il 10% del conto del momento, cioè la perdita se il prezzo arriva allo stop (ORB) o si muove contro di 1 ATR, l'escursione media giornaliera (RSI(2)).")
    a("2. **10 € fissi a trade:** ogni trade rischia il 10% dei 100 € della soglia, cioè sempre 10 €.")
    a("3. **10% del conto come margine:** ogni posizione impegna come margine il 10% del conto del momento. Con il margine ESMA del 5% sugli indici vuol dire una posizione grande 2 volte il conto.")
    a("")
    a(f"Per confronto: con la regola normale a 4x un trade RSI(2) rischia circa il 3,8% del conto e un trade ORB l'1,3% ([SOGLIA_RISCHIO_FISSO.md](SOGLIA_RISCHIO_FISSO.md)).")
    a("")
    a("## In breve")
    a("")
    a("| | Normale 4x | 1. 10% del conto a trade | 2. 10 € fissi a trade | 3. 10% del conto come margine |")
    a("|---|---|---|---|---|")
    row = lambda lab, fn: a(f"| {lab} | " + " | ".join(fn(S[v]) for v in (N, C10, F10, M10)) + " |")
    row("**Dall'11/12/2023:** 100 € raggiunti il", lambda s: "regola invariata" if s is S[N] else data_it(s["p0"].soglia_raggiunta_il))
    row("Massimo raggiunto", lambda s: f"{eur(s['p0'].massimo)} ({data_it(s['p0'].massimo_il)})")
    row("Capitale finale (10/12/2026)", lambda s: f"**{eur(s['p0'].finale)}**")
    row("CAGR", lambda s: pct(s["p0"].cagr_pct))
    row("Calo massimo", lambda s: pct(s["p0"].calo_max_pct))
    row("Chiusure forzate ESMA", lambda s: str(int(s["p0"].chiusure_forzate)))
    row("Rischio medio a trade dopo i 100 € (RSI(2) / ORB)", lambda s: "—" if pd.isna(s["p0"].rischio_rsi2_dopo_pct) else f"{pct(s['p0'].rischio_rsi2_dopo_pct, False)} / {pct(s['p0'].rischio_orb_dopo_pct, False)}")
    row("**13 date di partenza:** CAGR mediano", lambda s: pct(s["mediano"]))
    row("Partenza peggiore (CAGR)", lambda s: pct(s["peggiore"]))
    row("Partenze che finiscono sotto i 50 €", lambda s: f"{s['in_perdita']}/13")
    row("Partenze con chiusura forzata", lambda s: f"{s['forzate']}/13")
    row("Calo massimo peggiore", lambda s: pct(s["dd_peggiore"]))
    row("**Ultimo anno** (dall'11/12/2025)", lambda s: pct(s["ultimo"]))
    a("")
    a(f"1. **Rischiare il 10% del conto a trade distrugge il conto, sempre.** Tutte le 13 partenze arrivano a 100 €, e in tutte poi scatta la chiusura forzata. Tutte finiscono intorno a 11 €.")
    a(f"2. **10 € fissi a trade è una lotteria.** Sul percorso dal 2023 arriva a {eur(f['p0'].finale)}, più della regola normale. Ma {f['in_perdita']} partenze su 13 finiscono sotto i 50 € e l'ultimo anno fa {pct(f['ultimo'])}. Quando il conto scende, 10 € diventano una percentuale sempre più grande del conto: nelle partenze andate male un trade RSI(2) arrivava a rischiare il 14–16% del conto.")
    a(f"3. **Il 10% del conto come margine non fa mai saltare il conto e sui numeri va meglio della regola normale.** Nessuna chiusura forzata e nessuna partenza sotto i 50 €. CAGR mediano {pct(m['mediano'])} contro {pct(n['mediano'])}, partenza peggiore {pct(m['peggiore'])} contro {pct(n['peggiore'])}. Sul percorso dal 2023 finisce più in basso ({eur(m['p0'].finale)} contro {eur(n['p0'].finale)}), ma con un calo massimo di {pct(m['p0'].calo_max_pct)} invece di {pct(n['p0'].calo_max_pct)}.")
    a(f"4. **Attenzione: il vantaggio del margine al 10% è in gran parte fortuna.** Viene quasi tutto dalle 4 partenze del 2025 che arrivano a 100 € fra ottobre 2025 e febbraio 2026: finiscono fra {eur(fin.loc[feb26, M10].min())} e {eur(fin.loc[feb26, M10].max())}, contro {eur(fin.loc[feb26, N].min())}–{eur(fin.loc[feb26, N].max())} della regola normale. In quelle partenze la regola normale salta quasi tutti i 7 trade RSI(2) sul Nikkei (JP225): con un conto così piccolo anche il lotto minimo rischierebbe troppo. Con il margine al 10% le posizioni sono più grandi e quei trade si aprono. Hanno reso circa {int(round(jp.loc[feb26, M10].max()))} €, che spiegano da soli circa tre quarti della differenza. Nelle 4 partenze più vecchie, dove anche la regola normale apre quei trade, il margine al 10% finisce sotto la regola normale.")
    a(f"5. **Il margine fissa la grandezza della posizione, non il rischio.** Una posizione vale 2 volte il conto. Quando i mercati sono agitati il rischio sale: sul percorso dal 2023 un trade RSI(2) rischiava in media il {pct(m['p0'].rischio_rsi2_dopo_pct, False)}, ma in qualche partenza un singolo trade è arrivato al {pct(m['rischio_max'], False)} del conto.")
    a("")
    a("## 1. Cosa succede con il 10% del conto a trade (dall'11/12/2023)")
    a("")
    p0 = c["p0"]
    a(f"- **{data_it(p0.soglia_raggiunta_il)}:** il conto arriva a 100 € dopo {int(p0.giorni_per_arrivare_a_100)} giorni con la regola normale. Da qui ogni trade rischia il 10%.")
    a(f"- **{data_it(p0.massimo_il)}:** massimo a {eur(p0.massimo)}. Con il 10% a trade il conto sale in fretta.")
    for _, e in ec.iterrows():
        a(f"- **{data_it(e.data)}:** chiusura forzata ESMA. Il conto passa da {eur(e.conto_prima)} a {eur(e.conto_dopo)} ({pct(e.perdita_pct)} in un giorno).")
    a(f"- **10/12/2026:** il conto finisce a {eur(p0.finale)}, con un minimo di {eur(p0.minimo_dopo_soglia)}.")
    a("")
    a(f"Dopo i 100 € la percentuale di trade vincenti resta la stessa ({pct(p0.vincenti_dopo_soglia_pct, False)}): le strategie non sono peggiorate. Il conto salta solo perché ogni trade rischia troppo. Con il 10% a trade bastano pochi trade perdenti di fila, o una giornata storta su più indici insieme, per consumare il margine.")
    a("")
    a("## 2. Il conto, trimestre per trimestre (dall'11/12/2023)")
    a("")
    q = K.resample("QE").last()
    a("| Fine trimestre | " + " | ".join(("Normale 4x", "10% del conto a trade", "10 € fissi a trade", "10% come margine")) + " |")
    a("|---|---|---|---|---|")
    for d, x in q.iterrows():
        a(f"| {d.strftime('%m/%Y')} | " + " | ".join(eur(x[v]) for v in (N, C10, F10, M10)) + " |")
    a("")
    a("## 3. Ogni data di partenza (sempre da 50 €)")
    a("")
    a("Capitale al 10/12/2026 e, fra parentesi, il numero di chiusure forzate.")
    a("")
    a("| Partenza | 100 € raggiunti il | Normale 4x | 10% del conto a trade | 10 € fissi a trade | 10% come margine |")
    a("|---|---|---|---|---|---|")
    for p_ in sorted(P.partenza.unique()):
        x = P[P.partenza == p_].set_index("variante")
        lab = data_it(p_) + (" (ultimo anno)" if p_ == ULTIMO else "")
        a(f"| {lab} | {data_it(x.loc[C10].soglia_raggiunta_il)} | " +
          " | ".join(f"{eur(x.loc[v].finale)} ({int(x.loc[v].chiusure_forzate)})" for v in (N, C10, F10, M10)) + " |")
    a("")
    a("## 4. Altre percentuali di margine")
    a("")
    a("Per capire se il 10% di margine è un buon punto o solo un caso fortunato, ho provato anche 5%, 15% e 20%, e il 10% fin dall'inizio invece che dai 100 €.")
    a("")
    a("| Regola | CAGR mediano (13 partenze) | Partenza peggiore | Partenze sotto i 50 € | Partenze con chiusura forzata | Calo max peggiore | Dall'11/12/2023 | Ultimo anno | Rischio massimo di un trade dopo i 100 € | Trade sul Nikkei (JP225) |")
    a("|---|---|---|---|---|---|---|---|---|---|")
    for v in (N, M5, M10, M15, M20, M0):
        x = S[v]
        rmax = "—" if pd.isna(x["rischio_max"]) else pct(x["rischio_max"], False)
        a(f"| {'**' + v + '**' if v == M10 else v} | {pct(x['mediano'])} | {pct(x['peggiore'])} | {x['in_perdita']}/13 | {x['forzate']}/13 | {pct(x['dd_peggiore'])} | {eur(x['p0'].finale)} | {pct(x['ultimo'])} | {rmax} | {x['jp225']} |")
    a("")
    a("Il rischio massimo e i trade sul Nikkei sono contati su tutte le 13 partenze.")
    a("")
    a(f"- **5% di margine:** il conto è al sicuro, ma il CAGR mediano scende a {pct(S[M5]['mediano'])}.")
    a(f"- **15% e 20% di margine:** sembrano ancora meglio (CAGR mediano {pct(S[M15]['mediano'])} e {pct(S[M20]['mediano'])}), ma è lo stesso effetto del Nikkei, ancora più forte: con posizioni più grandi si aprono i trade sul Nikkei anche nelle partenze più recenti. In cambio un singolo trade è arrivato a rischiare il {pct(S[M15]['rischio_max'], False)} del conto con il 15% e il {pct(S[M20]['rischio_max'], False)} con il 20%. Non è un vantaggio su cui contare.")
    a(f"- **10% di margine fin dall'inizio:** con il conto piccolo va peggio, perché {S[M0]['in_perdita']} partenza su 13 finisce sotto i 50 €. Il cambio a 100 € serve.")
    a("")
    a("## Conclusione")
    a("")
    a("Se \"capitale di rischio del 10%\" vuol dire rischiare il 10% del conto a ogni trade, il test è chiaro: il conto salta in tutte le 13 partenze. Anche 10 € fissi a trade sono troppi appena il conto scende sotto i 100 €.")
    a("")
    a(f"Se invece vuol dire impegnare il 10% del conto come margine per ogni posizione, dai 100 € in poi, il conto non salta mai: nessuna partenza sotto i 50 € e un calo massimo più piccolo sul percorso dal 2023. Il CAGR mediano più alto ({pct(m['mediano'])} contro {pct(n['mediano'])}) però viene quasi tutto da 7 trade sul Nikkei aperti grazie al lotto minimo, non da un vantaggio della regola. Non è una ragione sufficiente per preferirla alla regola normale a 4x.")
    a("")
    a("Questi test usano gli stessi dati su cui sono stati misurati: nel futuro conviene aspettarsi risultati più bassi.")
    a("")
    a("## Come riprodurre")
    a("")
    a("```")
    a("python scripts/dettaglio_soglia_10.py dati/ .        # 4 regole x 14 partenze")
    a("python scripts/report_dettaglio_soglia_10.py .       # questo report")
    a("```")
    a("")
    a("File: `risultati/dettaglio_soglia_10_partenze.csv`, `risultati/dettaglio_soglia_10_chiusure_forzate.csv`, `risultati/dettaglio_soglia_10_curve.csv`.")
    open(f"{repo}/DETTAGLIO_SOGLIA_10.md", "w").write("\n".join(o) + "\n")
    print("\n".join(o))


if __name__ == "__main__":
    main(sys.argv[1])
