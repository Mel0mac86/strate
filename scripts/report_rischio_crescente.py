"""Scrive RISCHIO_CRESCENTE.md dai risultati di rischio_crescente.py.

Uso: python scripts/report_rischio_crescente.py <cartella_repo>
"""
import json, os, sys
import pandas as pd

sys.path.insert(0, os.path.dirname(__file__))
from report_ottimizzazione import eur, pct  # noqa: E402
from report_anti_martingala import num  # noqa: E402


def main(repo):
    R = pd.read_csv(f"{repo}/risultati/rischio_crescente.csv")
    Bt = pd.DataFrame(json.load(open(f"{repo}/risultati/rischio_crescente_bootstrap.json")))
    R = R.merge(Bt, on="variante")
    r = lambda n: R[R.variante == n].iloc[0]
    c3, c4, c5, c6 = (r(f"Costante {m}x") for m in (3, 4, 5, 6))
    u1, u2, u3, u4 = (r(n) for n in ("4x → 5x da 100 € → 6x da 200 €", "4x → 6x da 100 € → 8x da 200 €",
                                     "3x → 4x da 100 € → 5x da 200 € → 6x da 400 €", "2x → 4x da 100 € → 6x da 200 €"))
    d1, d2, d3, d4 = (r(n) for n in ("6x → 5x da 100 € → 4x da 200 €", "6x → 4x da 100 € → 3x da 200 €",
                                     "8x → 6x da 100 € → 4x da 200 €", "5x → 4x da 100 € → 3x da 200 € → 2x da 400 €"))
    cres = R[R.gruppo == "Rischio crescente"]
    decr = R[R.gruppo == "Rischio decrescente"]
    # le affermazioni del testo devono valere sui dati
    assert (cres.partenze_rend_annuo_mediano < c4.partenze_rend_annuo_mediano).all()
    assert (cres.cagr_mediano_pct < c4.cagr_mediano_pct).all()
    assert u1.livello_medio_richiesto > c4.livello_medio_richiesto and u1.prob_calo_oltre_80_pct > c4.prob_calo_oltre_80_pct
    assert (decr.partenze_con_chiusura_forzata > 0).all() and (decr.prob_calo_oltre_80_pct > c4.prob_calo_oltre_80_pct).all()
    assert abs(d2.livello_medio_richiesto - 4) < 0.05 and abs(u3.livello_medio_richiesto - 4) < 0.1
    assert d2.cagr_mediano_pct > u3.cagr_mediano_pct and d4.prob_calo_oltre_80_pct < c5.prob_calo_oltre_80_pct
    rob = R[(R.partenze_in_perdita == 0) & (R.partenze_con_chiusura_forzata == 0)]
    assert set(rob.variante) == {c4.variante, u1.variante} and c4.partenze_rend_annuo_mediano > u1.partenze_rend_annuo_mediano

    o = []
    a = o.append
    a("# Rischio che cambia con la crescita del conto")
    a("")
    a("**Configurazione:** quella del CAGR massimo, cioè RSI(2) + ORB con walk-forward e parametri fissi ([MASSIMIZZA_CAGR.md](MASSIMIZZA_CAGR.md)). **Conto:** 50 € iniziali, micro-lotti, costi, swap, lotti minimi, margine ESMA e chiusura forzata reali. **Periodo:** dall'11/12/2023 al 10/12/2026, più 13 date di partenza (ognuna da 50 €) e l'ultimo anno. In più, 5.000 scenari casuali costruiti rimescolando a blocchi i rendimenti giornalieri (bootstrap).")
    a("")
    a("> Non è una consulenza finanziaria: sono risultati passati di un backtest.")
    a("")
    a("Nelle regole normali la **percentuale** di rischio per trade resta fissa: quando il conto cresce aumentano gli euro rischiati, non la percentuale. Qui invece la percentuale cambia a scalini quando il conto supera 100 €, 200 € o 400 € (2, 4 o 8 volte il capitale iniziale), e torna indietro se il conto scende sotto la soglia.")
    a("")
    a("- **Rischio crescente:** si parte da un livello e si sale quando il conto cresce.")
    a("- **Rischio decrescente:** il contrario. Si rischia di più quando il conto è piccolo e meno quando è cresciuto.")
    a("")
    a("I livelli sono in multipli del livello prudente: 4x è il livello aggressivo, quello del CAGR massimo.")
    a("")
    a("## In breve")
    a("")
    a(f"1. **Alzare la percentuale quando il conto cresce abbassa il CAGR.** Tutte e 4 le regole crescenti hanno un CAGR mediano più basso del 4x costante, sia sulle 13 partenze sia nei 5.000 scenari. Per esempio 4x → 5x → 6x: CAGR mediano {pct(u1.partenze_rend_annuo_mediano)} contro {pct(c4.partenze_rend_annuo_mediano)}. Negli scenari casuali la probabilità di un calo oltre l'80% sale da {pct(c4.prob_calo_oltre_80_pct, False)} a {pct(u1.prob_calo_oltre_80_pct, False)}.")
    a("2. **Il motivo: si compra in alto e si vende in basso.** La regola aumenta l'esposizione dopo i guadagni e la riduce dopo le perdite. Ma un buon periodo non annuncia un altro buon periodo: lo si era già visto con l'anti-martingala ([ANTI_MARTINGALA.md](ANTI_MARTINGALA.md)). Così spesso il rischio sale poco prima di un calo, che colpisce posizioni più grandi.")
    a(f"3. **La regola opposta (rischio decrescente) alza il CAGR, ma con il conto piccolo rischia di farlo saltare.** 6x → 5x → 4x ha CAGR mediano {pct(d1.partenze_rend_annuo_mediano)} e arriva a {eur(d1.capitale_finale)}. In cambio la chiusura forzata scatta in {int(d1.partenze_con_chiusura_forzata)} partenze su 13, la partenza peggiore fa {pct(d1.partenze_rend_annuo_peggiore)} l'anno e negli scenari casuali la probabilità di un calo oltre l'80% è del {pct(d1.prob_calo_oltre_80_pct, False)}. Tutte le regole decrescenti hanno almeno una partenza con chiusura forzata.")
    a(f"4. **A parità di rischio medio, scendere è meglio che salire.** 6x → 4x → 3x e 3x → 4x → 5x → 6x usano in media circa 4x, come il costante. Ma la prima ha CAGR mediano {pct(d2.cagr_mediano_pct)} negli scenari casuali, la seconda {pct(u3.cagr_mediano_pct)}. Il rischio alto pesa di più quando il conto è piccolo e una perdita costa pochi euro.")
    a(f"5. **Il 4x costante resta la scelta migliore se non si vuole far saltare il conto.** Solo due regole non hanno né partenze in perdita né chiusure forzate: il 4x costante e 4x → 5x → 6x, e il 4x costante ha il CAGR mediano più alto. Per chi accetta più rischio, 5x → 4x → 3x → 2x ha negli scenari casuali lo stesso CAGR mediano del 5x costante ({pct(d4.cagr_mediano_pct)} contro {pct(c5.cagr_mediano_pct)}), con una probabilità più bassa di un calo oltre l'80% ({pct(d4.prob_calo_oltre_80_pct, False)} contro {pct(c5.prob_calo_oltre_80_pct, False)}). Però ha {int(d4.partenze_con_chiusura_forzata)} partenze su 13 con chiusura forzata.")
    a("")
    a("## 1. Risultati")
    a("")
    a("Il **livello medio** è il livello richiesto in media per trade sul percorso dall'11/12/2023. Il **rischio effettivo** tiene conto anche di lotto minimo e margine.")
    a("")
    a("| Regola | Livello medio | Rischio effettivo | Capitale finale | CAGR | CAGR mediano (13 partenze) | Partenza peggiore | Calo max peggiore | Partenze con chiusura forzata | Scenari: CAGR mediano | Scenari: 5% peggiore | Scenari: calo oltre 80% | Ultimo anno |")
    a("|---|---|---|---|---|---|---|---|---|---|---|---|---|")
    for g in R.gruppo.unique():
        a(f"| *{g}* | | | | | | | | | | | | |")
        for _, x in R[R.gruppo == g].iterrows():
            n = f"**{x.variante}**" if x.name == c4.name else x.variante
            a(f"| {n} | {num(x.livello_medio_richiesto)}x | {num(x.rischio_effettivo_medio)}x | {eur(x.capitale_finale)} | {pct(x.rend_annuo_pct)} "
              f"| {pct(x.partenze_rend_annuo_mediano)} | {pct(x.partenze_rend_annuo_peggiore)} | {pct(x.partenze_dd_peggiore)} "
              f"| {int(x.partenze_con_chiusura_forzata)}/13 | {pct(x.cagr_mediano_pct)} | {pct(x.cagr_5pct_peggiore_pct)} "
              f"| {pct(x.prob_calo_oltre_80_pct, False)} | {pct(x.ultimo_anno_rend_pct)} |")
    a("")
    a("\"Scenari\" sono i 5.000 scenari casuali del bootstrap. Usano il motore percentuale, che non conta lotti minimi, margine e chiusura forzata: sul conto vero i livelli alti vanno un po' peggio. \"5% peggiore\" è il CAGR sotto cui finisce il 5% degli scenari.")
    a("")
    a("## 2. Cosa usare")
    a("")
    a("| Obiettivo | Regola | Perché |")
    a("|---|---|---|")
    a(f"| CAGR alto senza far saltare il conto | **4x costante** | CAGR mediano {pct(c4.partenze_rend_annuo_mediano)}, nessuna partenza in perdita né chiusura forzata, {pct(c4.prob_calo_oltre_80_pct, False)} di probabilità di un calo oltre l'80%. |")
    a(f"| Più CAGR, accettando di poter perdere quasi tutto | 5x → 4x → 3x → 2x | Scenari: CAGR mediano {pct(d4.cagr_mediano_pct)}, calo oltre l'80% nel {pct(d4.prob_calo_oltre_80_pct, False)} dei casi. Sul conto: partenza peggiore {pct(d4.partenze_rend_annuo_peggiore)}. |")
    a("| Da evitare | Alzare la percentuale quando il conto cresce | CAGR più basso e cali più profondi. |")
    a("")
    a("Le soglie (100, 200 e 400 €) e i livelli sono stati scelti a mano e confrontati sugli stessi dati: è un'indicazione, non una regola ottimizzata.")
    a("")
    a("## Come riprodurre")
    a("")
    a("```")
    a("python scripts/rischio_crescente.py dati/ .        # 12 regole x 15 percorsi + 5.000 scenari")
    a("python scripts/report_rischio_crescente.py .       # questo report")
    a("```")
    a("")
    a("File: `risultati/rischio_crescente.csv`, `risultati/rischio_crescente_bootstrap.json`.")
    open(f"{repo}/RISCHIO_CRESCENTE.md", "w").write("\n".join(o) + "\n")
    print("\n".join(o))


if __name__ == "__main__":
    main(sys.argv[1])
