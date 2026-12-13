"""Scrive COMBINAZIONI.md dai risultati di combinazioni.py.

Uso: python scripts/report_combinazioni.py <cartella_repo>
"""
import os, sys
import pandas as pd

sys.path.insert(0, os.path.dirname(__file__))
from report_ottimizzazione import eur, pct  # noqa: E402
from report_anti_martingala import num  # noqa: E402


def main(repo):
    R = pd.read_csv(f"{repo}/risultati/combinazioni.csv")
    P = pd.read_csv(f"{repo}/risultati/combinazioni_percentuale.csv")
    ordine = list(P.combinazione)
    R["robusta"] = (R.partenze_in_perdita == 0) & (R.partenze_con_chiusura_forzata == 0)
    rob = R[R.robusta]
    best = rob.loc[rob.groupby("combinazione").partenze_rend_annuo_mediano.idxmax()]
    best = best.sort_values("partenze_rend_annuo_mediano", ascending=False)
    top = best.iloc[0]
    q = lambda c, m: R[(R.combinazione == c) & (R.livello == m)].iloc[0]
    p = lambda c: P[P.combinazione == c].iloc[0]
    ro, rsi, orb = p("RSI(2) + ORB"), p("RSI(2)"), p("ORB")
    best_rsi = best[best.combinazione == "RSI(2)"].iloc[0]
    senza_rsi = [c for c in ordine if "RSI(2)" not in c]
    con_mom = [c for c in ordine if "RSI(2)" in c and "Momentum" in c]

    # le affermazioni del testo devono valere sui dati
    assert top.combinazione == "RSI(2) + ORB" and top.livello == 4
    assert P.sharpe.idxmax() == ro.name and P.cagr_teorico_a_kelly_pct.idxmax() == ro.name
    assert not any(c in set(rob.combinazione) for c in senza_rsi)
    assert all(q(c, 3).partenze_con_chiusura_forzata > 0 for c in con_mom)
    assert all(q("ORB", m).partenze_in_perdita >= 5 for m in range(1, 7))
    assert ro.sharpe > max(rsi.sharpe, orb.sharpe)
    assert all(q("RSI(2) + Trend", m).robusta for m in range(1, 5))
    assert [m for m in range(1, 7) if q("RSI(2) + ORB", m).robusta] == [1, 4]
    assert all(q("RSI(2) + ORB", m).partenze_in_perdita == 1 for m in (2, 3))

    o = []
    a = o.append
    a("# Unire più strategie: si ottimizza il CAGR?")
    a("")
    a("**Strategie:** le 4 famiglie dei report precedenti, cioè RSI(2) sugli indici, ORB su Nasdaq e S&P 500, Trend Donchian su oro e argento e Momentum su 14 CFD. Sono scelte con il walk-forward a parametri fissi della configurazione consigliata ([OTTIMIZZAZIONE.md](OTTIMIZZAZIONE.md)). **Combinazioni:** tutte le 15 possibili, ognuna a 6 livelli di rischio, da 1x a 6x il livello prudente. **Conto:** 50 € iniziali, micro-lotti, costi, swap, lotti minimi, margine ESMA e chiusura forzata reali. **Periodo:** dall'11/12/2023 al 10/12/2026, più 13 date di partenza (ogni 2 mesi da dicembre 2023 a dicembre 2025) e l'ultimo anno.")
    a("")
    a("> Non è una consulenza finanziaria: sono risultati passati di un backtest.")
    a("")
    a("A livello 1x ogni famiglia ha il rischio che le dava una volatilità del 15% sui dati passati, e i rischi delle famiglie si sommano. Una combinazione con più famiglie quindi rischia di più allo stesso livello: per questo ogni combinazione è provata a tutti i livelli e confrontata al suo livello migliore.")
    a("")
    a("## In breve")
    a("")
    a(f"1. **Sì, unire le strategie giuste alza il CAGR.** RSI(2) da solo, al suo livello migliore ({int(best_rsi.livello)}x), ha un CAGR mediano di {pct(best_rsi.partenze_rend_annuo_mediano)}. L'ORB da solo è in perdita in almeno {int(min(q('ORB', m).partenze_in_perdita for m in range(1, 7)))} partenze su 13 a ogni livello. Insieme, a 4x, fanno {pct(top.partenze_rend_annuo_mediano)} di CAGR mediano, senza partenze in perdita né chiusure forzate.")
    a(f"2. **Il motivo è la diversificazione.** RSI(2) e ORB guadagnano in momenti diversi, quindi insieme il conto oscilla meno rispetto a quanto guadagna. Lo Sharpe passa da {num(rsi.sharpe)} (RSI(2)) e {num(orb.sharpe)} (ORB) a {num(ro.sharpe)} insieme. Con uno Sharpe più alto si può rischiare di più a parità di cali: il CAGR teorico massimo sale da {pct(rsi.cagr_teorico_a_kelly_pct)} a {pct(ro.cagr_teorico_a_kelly_pct)}.")
    a(f"3. **Aggiungere altre strategie non aiuta.** Con il Trend il CAGR mediano migliore scende a {pct(best[best.combinazione == 'RSI(2) + ORB + Trend'].iloc[0].partenze_rend_annuo_mediano)}. Il Trend guadagna poco in questi 3 anni e porta via rischio alle altre due.")
    a(f"4. **Il Momentum peggiora tutto.** È molto volatile e apre posizioni su molti CFD insieme, quindi consuma margine. Ogni combinazione con RSI(2) e Momentum ha almeno una chiusura forzata già a 3x. Tutte e 4 le famiglie insieme reggono solo a 1x ({pct(q('RSI(2) + ORB + Trend + Momentum', 1).partenze_rend_annuo_mediano)} di CAGR mediano).")
    a("5. **Senza RSI(2) nessuna combinazione regge.** Tutte quelle senza RSI(2) hanno partenze in perdita a ogni livello di rischio.")
    rt = best[best.combinazione == "RSI(2) + Trend"].iloc[0]
    a(f"6. **RSI(2) + Trend è la combinazione più regolare.** Nessuna partenza in perdita né chiusura forzata a tutti i livelli da 1x a 4x, e a 4x la partenza peggiore fa {pct(rt.partenze_rend_annuo_peggiore)} l'anno. Il CAGR mediano però è più basso: {pct(rt.partenze_rend_annuo_mediano)}. RSI(2) + ORB invece è senza partenze in perdita solo a 1x e 4x: a 2x e 3x una partenza su 13 perde. Sul conto da 50 € i singoli livelli sono irregolari, quindi il vantaggio di 4x su 3x non va preso come una regola.")
    a("")
    a("## 1. Il miglior livello di ogni combinazione")
    a("")
    a("Per ogni combinazione: il livello con il CAGR mediano più alto fra quelli **senza partenze in perdita e senza chiusure forzate**.")
    a("")
    a("| Combinazione | Livello migliore | Rischio effettivo | Capitale finale | CAGR | CAGR mediano (13 partenze) | Partenza peggiore | Calo max peggiore | Ultimo anno |")
    a("|---|---|---|---|---|---|---|---|---|")
    for _, r in best.iterrows():
        n = f"**{r.combinazione}**" if r.name == top.name else r.combinazione
        a(f"| {n} | {int(r.livello)}x | {num(r.rischio_effettivo_medio)}x | {eur(r.capitale_finale)} | {pct(r.rend_annuo_pct)} "
          f"| {pct(r.partenze_rend_annuo_mediano)} | {pct(r.partenze_rend_annuo_peggiore)} | {pct(r.partenze_dd_peggiore)} | {pct(r.ultimo_anno_rend_pct)} |")
    for c in ordine:
        if c not in set(best.combinazione):
            a(f"| {c} | nessuno | | | | | | | |")
    a("")
    a("\"Nessuno\" vuol dire che a ogni livello c'è almeno una partenza in perdita o una chiusura forzata.")
    a("")
    a("## 2. CAGR mediano a ogni livello di rischio")
    a("")
    a("CAGR mediano sulle 13 date di partenza. Fra parentesi: partenze in perdita / partenze con chiusura forzata. In grassetto i livelli senza nessuna delle due.")
    a("")
    a("| Combinazione | " + " | ".join(f"{m}x" for m in range(1, 7)) + " |")
    a("|---|" + "---|" * 6)
    for c in ordine:
        cel = []
        for m in range(1, 7):
            r = q(c, m)
            v = f"{pct(r.partenze_rend_annuo_mediano)} ({int(r.partenze_in_perdita)}/{int(r.partenze_con_chiusura_forzata)})"
            cel.append(f"**{v}**" if r.robusta else v)
        a(f"| {c} | " + " | ".join(cel) + " |")
    a("")
    a("## 3. Perché: volatilità e Sharpe di ogni combinazione")
    a("")
    a("Motore percentuale a livello 1x, cioè senza lotti minimi né margine, sugli stessi 3 anni. Lo **Sharpe** misura quanto si guadagna per ogni unità di oscillazione. Il **rischio di massima crescita** (Kelly) è il livello oltre il quale rischiare di più fa crescere il conto più lentamente. Il **CAGR teorico** è quello che si avrebbe a quel livello se il futuro fosse uguale al passato: è un limite superiore, non un obiettivo.")
    a("")
    a("| Combinazione | Volatilità a 1x | Rendimento medio a 1x | Sharpe | Rischio di massima crescita | CAGR teorico a quel rischio |")
    a("|---|---|---|---|---|---|")
    for _, r in P.iterrows():
        n = f"**{r.combinazione}**" if r.name == ro.name else r.combinazione
        a(f"| {n} | {pct(r.vol_annua_1x_pct, False)} | {pct(r.rend_medio_annuo_1x_pct)} | {num(r.sharpe)} | {num(r.leva_kelly, 1)}x | {pct(r.cagr_teorico_a_kelly_pct)} |")
    a("")
    a(f"Sul conto vero il livello migliore è più basso di quello teorico (4x invece di {num(ro.leva_kelly, 1)}x per RSI(2) + ORB) perché margine, chiusura forzata e lotti minimi tolgono crescita quando si rischia molto ([MASSIMIZZA_CAGR.md](MASSIMIZZA_CAGR.md)).")
    a("")
    a("## 4. Conclusione")
    a("")
    a(f"La combinazione che massimizza il CAGR resta **RSI(2) + ORB a 4x**: {eur(top.capitale_finale)} da 50 € in 3 anni, {pct(top.partenze_rend_annuo_mediano)} di CAGR mediano, partenza peggiore {pct(top.partenze_rend_annuo_peggiore)} l'anno. Unire due strategie che guadagnano in momenti diversi aiuta molto; aggiungerne altre più deboli o più volatili toglie spazio a quelle buone.")
    a("")
    a(f"Le famiglie e i livelli sono stati confrontati sugli stessi dati: il vantaggio della combinazione migliore nel futuro sarà probabilmente più piccolo. Anche a 4x, in qualche partenza, il conto è sceso fino al {pct(-top.partenze_dd_peggiore, False)} sotto il massimo.")
    a("")
    a("La \"configurazione precedente\" di [OTTIMIZZAZIONE.md](OTTIMIZZAZIONE.md) (RSI(2) + ORB + Trend senza walk-forward) aveva fatto molto di più, ma le sue strategie erano state scelte guardando tutti e 3 gli anni: quel risultato non è realistico.")
    a("")
    a("## Come riprodurre")
    a("")
    a("```")
    a("python scripts/combinazioni.py dati/ .        # 15 combinazioni x 6 livelli x 15 percorsi")
    a("python scripts/report_combinazioni.py .       # questo report")
    a("```")
    a("")
    a("File: `risultati/combinazioni.csv`, `risultati/combinazioni_percentuale.csv`.")
    open(f"{repo}/COMBINAZIONI.md", "w").write("\n".join(o) + "\n")
    print("\n".join(o))


if __name__ == "__main__":
    main(sys.argv[1])
