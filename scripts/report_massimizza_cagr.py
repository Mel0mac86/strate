"""Scrive MASSIMIZZA_CAGR.md dai risultati di massimizza_cagr.py (e del Monte Carlo della martingala).

Uso: python scripts/report_massimizza_cagr.py <cartella_repo>
"""
import json, os, sys
import pandas as pd

sys.path.insert(0, os.path.dirname(__file__))
from report_ottimizzazione import eur, pct  # noqa: E402
from report_anti_martingala import num  # noqa: E402


def riga(R, nome):
    q = R[R.variante == nome]
    assert len(q) == 1, nome
    return q.iloc[0]


INTEST = ("| Variante | Capitale finale | CAGR | Calo max | Rischio effettivo | CAGR mediano (13 partenze) | Partenza peggiore "
          "| Partenze in perdita | Calo max peggiore | Partenze con chiusura forzata | Ultimo anno |")
SEP = "|---|---|---|---|---|---|---|---|---|---|---|"


def cella(r, grassetto=False):
    n = f"**{r.variante}**" if grassetto else r.variante
    return (f"| {n} | {eur(r.capitale_finale)} | {pct(r.rend_annuo_pct)} | {pct(r.max_dd_pct)} | {num(r.rischio_effettivo_medio)}x "
            f"| {pct(r.partenze_rend_annuo_mediano)} | {pct(r.partenze_rend_annuo_peggiore)} | {int(r.partenze_in_perdita)}/13 "
            f"| {pct(r.partenze_dd_peggiore)} | {int(r.partenze_con_chiusura_forzata)}/13 | {pct(r.ultimo_anno_rend_pct)} |")


def main(repo):
    R = pd.read_csv(f"{repo}/risultati/massimizza_cagr.csv")
    B = json.load(open(f"{repo}/risultati/massimizza_cagr_bootstrap.json"))
    MC = json.load(open(f"{repo}/risultati/martingala_montecarlo.json"))
    bt = {b["leva_x_prudente"]: b for b in B["bootstrap"]}
    s4, s3, s5, s6 = (riga(R, f"Standard {m}x") for m in (4, 3, 5, 6))
    w = riga(R, "RSI(2) 1x, ORB 0.5x")
    best_boot = max(B["bootstrap"], key=lambda b: b["cagr_mediano_pct"])
    mcg = {(x["rischio"], x["regola"]): x for x in MC["risultati"]}

    o = []
    a = o.append
    a("# Massimizzare il CAGR del conto da 50 €")
    a("")
    a("**Configurazione:** quella consigliata, cioè RSI(2) + ORB con walk-forward e parametri fissi ([OTTIMIZZAZIONE.md](OTTIMIZZAZIONE.md)). **Conto:** 50 € iniziali, broker con micro-lotti, costi, swap, lotti minimi, margine ESMA e chiusura forzata reali. **Periodo:** dall'11/12/2023 al 10/12/2026.")
    a("")
    a("> Non è una consulenza finanziaria: sono risultati passati di un backtest. Massimizzare il CAGR vuol dire accettare cali molto profondi: leggi la sezione 2 prima di scegliere un livello.")
    a("")
    a("Ogni variante è provata partendo l'11/12/2023, poi da 13 date di partenza (ogni 2 mesi da dicembre 2023 a dicembre 2025) e infine sull'ultimo anno. Il **rischio effettivo** è il rischio davvero preso in media, in multipli del livello prudente. Tiene conto del lotto minimo e del margine.")
    a("")
    a("## In breve")
    a("")
    a(f"1. **Il CAGR non cresce all'infinito con il rischio.** Sul conto da 50 € il massimo robusto è a **4x** il rischio prudente, cioè il livello aggressivo: CAGR mediano {pct(s4.partenze_rend_annuo_mediano)}, nessuna partenza in perdita, nessuna chiusura forzata. Oltre 4x il CAGR smette di crescere in modo affidabile. Partendo dal 2023 scende: {pct(s5.rend_annuo_pct)} a 5x e {pct(s6.rend_annuo_pct)} a 6x, contro {pct(s4.rend_annuo_pct)} a 4x. Il CAGR mediano sale di poco ({pct(s6.partenze_rend_annuo_mediano)} a 6x). Intanto la chiusura forzata ESMA scatta in {int(s5.partenze_con_chiusura_forzata)} partenze su 13 a 5x, in {int(s6.partenze_con_chiusura_forzata)} a 6x e in tutte a 10x.")
    a(f"2. **Il bootstrap conferma il limite.** Su 5.000 scenari il CAGR mediano più alto è a {best_boot['leva_x_prudente']}x ({pct(best_boot['cagr_mediano_pct'])}). Il valore teorico di Kelly, cioè il rischio che massimizza la crescita, è {num(B['leva_kelly_teorica'], 1)}x. Ma già a 5x la probabilità di un calo oltre l'80% sale al {pct(bt[5]['prob_calo_oltre_80_pct'], False)}, a 6x al {pct(bt[6]['prob_calo_oltre_80_pct'], False)}. A 4x è il {pct(bt[4]['prob_calo_oltre_80_pct'], False)}. Inoltre il bootstrap non conta margine e chiusura forzata, che sul conto vero tolgono crescita prima.")
    a(f"3. **La variante migliore trovata: ridurre il peso dell'ORB.** Al livello aggressivo, RSI(2) a peso pieno e ORB a metà peso dà quasi lo stesso CAGR mediano dello standard ({pct(w.partenze_rend_annuo_mediano)} contro {pct(s4.partenze_rend_annuo_mediano)}). Ma la partenza peggiore guadagna {pct(w.partenze_rend_annuo_peggiore)} l'anno invece di {pct(s4.partenze_rend_annuo_peggiore)}, e il calo peggiore è {pct(w.partenze_dd_peggiore)} invece di {pct(s4.partenze_dd_peggiore)}. Attenzione: il peso è stato scelto guardando questi stessi dati.")
    a("4. **Aumentare il peso di RSI(2) fa saltare il conto.** RSI(2) apre posizioni su più indici insieme, quindi raddoppiarne il rischio esaurisce il margine nei giorni di crollo. La chiusura forzata scatta in 7–13 partenze su 13.")
    a("5. **Rischio a gradini e volatilità obiettivo non battono lo standard al livello aggressivo.** Il rischio a gradini a 2x è invece una buona versione \"tranquilla\" (sezione 3).")
    a("6. **Martingala morbida e D'Alembert hanno i CAGR più alti** (sezione 5), ma solo grazie all'ordine fortunato dei trade di questi 3 anni (vedi [MARTINGALA.md](MARTINGALA.md)). Non sono una base affidabile per il futuro.")
    a("")

    a("## 1. Scala del rischio standard: conto da 50 € e bootstrap")
    a("")
    a("Rischio in % fissa del conto. 1x è il livello prudente, 2x il medio, 4x l'aggressivo.")
    a("")
    a(INTEST)
    a(SEP)
    for m in (1, 2, 3, 4, 5, 6, 8, 10):
        a(cella(riga(R, f"Standard {m}x"), m == 4))
    a("")
    a("**Bootstrap a blocchi:** i rendimenti giornalieri del portafoglio (motore percentuale, stesse scelte walk-forward) sono rimescolati a blocchi di circa 20 giorni in 5.000 scenari di 3 anni. Il rischio è costante, senza i limiti di margine e di lotto del conto vero.")
    a("")
    a(f"A 1x la volatilità annua è {pct(B['vol_annua_1x_pct'], False)} e il rendimento medio {pct(B['rend_medio_annuo_1x_pct'], False)}, quindi il rischio teorico di Kelly è {num(B['leva_kelly_teorica'], 1)}x.")
    a("")
    a("| Rischio | CAGR nel periodo reale | CAGR mediano | CAGR nel 5% peggiore | Prob. di chiudere in perdita | Prob. calo oltre 50% | Prob. calo oltre 80% |")
    a("|---|---|---|---|---|---|---|")
    for b in B["bootstrap"]:
        a(f"| {b['leva_x_prudente']}x | {pct(b['cagr_reale_pct'])} | {pct(b['cagr_mediano_pct'])} | {pct(b['cagr_5pct_peggiore_pct'])} "
          f"| {pct(b['prob_perdita_pct'], False)} | {pct(b['prob_calo_oltre_50_pct'], False)} | {pct(b['prob_calo_oltre_80_pct'], False)} |")
    a("")
    a("Il CAGR mediano sale fino a circa 6x, poi crolla. Oltre quel punto ogni perdita pesa più di quanto le vincite recuperino. È il motivo per cui \"rischiare il doppio\" non vuol dire \"guadagnare il doppio\". Il CAGR medio resta alto più a lungo, ma solo perché pochi scenari fortunatissimi alzano la media.")
    a("")
    a(f"Molti trader usano **metà del rischio di Kelly**: circa 3x, con CAGR mediano {pct(bt[3]['cagr_mediano_pct'])} e probabilità di un calo oltre il 50% del {pct(bt[3]['prob_calo_oltre_50_pct'], False)}. Si rinuncia a una parte della crescita per evitare quasi sempre i cali più profondi. Sul conto da 50 €, però, 3x è andato peggio di 4x: la partenza peggiore ha fatto {pct(s3.partenze_rend_annuo_peggiore)} l'anno. Su un conto così piccolo i singoli percorsi sono irregolari, quindi la differenza fra 3x e 4x non va presa come una regola.")
    a("")

    a("## 2. Pesi diversi fra RSI(2) e ORB (rischio di base 4x)")
    a("")
    a("\"RSI(2) 2x, ORB 1x\" vuol dire RSI(2) a 8x il rischio prudente e ORB a 4x.")
    a("")
    a(INTEST)
    a(SEP)
    a(cella(s4, True))
    for x in R[R.gruppo.str.startswith("B.")].itertuples():
        a(cella(x, x.variante == "RSI(2) 1x, ORB 0.5x"))
    a("")
    a("Ogni combinazione con RSI(2) sopra il peso normale finisce in chiusure forzate. Ridurre l'ORB a metà, invece, toglie poco CAGR mediano e migliora la partenza peggiore e il calo peggiore.")
    a("")

    a("## 3. Rischio fisso in € a gradini")
    a("")
    a("Il rischio in € resta fisso e si ricalcola sul conto solo quando questo raddoppia o si dimezza rispetto all'ultimo ricalcolo. È una via di mezzo fra la regola standard e il rischio fisso in €, che in [ANTI_MARTINGALA.md](ANTI_MARTINGALA.md) era risultato il più stabile.")
    a("")
    a(INTEST)
    a(SEP)
    for x in R[R.gruppo.str.startswith("C.")].itertuples():
        a(cella(x))
    a(cella(riga(R, "Standard 2x")))
    a("")
    a("A 2x i gradini funzionano: CAGR mediano simile allo standard 2x, e nessuna partenza in perdita invece di una. A 4x e 6x no: dopo un raddoppio il rischio in € sale di colpo, e un calo subito dopo colpisce con la posizione più grande.")
    a("")

    a("## 4. Volatilità obiettivo")
    a("")
    a("Il rischio di ogni trade è moltiplicato per il rapporto fra la volatilità voluta e la volatilità del conto negli ultimi 60 giorni, con un moltiplicatore fra 0,25x e 4x. Così si rischia di più quando il conto oscilla poco e meno quando oscilla tanto.")
    a("")
    a(INTEST)
    a(SEP)
    for x in R[R.gruppo.str.startswith("D.")].itertuples():
        a(cella(x))
    a("")
    a("Nessuna versione batte lo standard 4x. Queste strategie fanno pochi trade al giorno, quindi la volatilità del conto cambia di colpo e il moltiplicatore insegue il passato.")
    a("")

    a("## 5. Martingale a 4x (solo per confronto)")
    a("")
    a(INTEST)
    a(SEP)
    for x in R[R.gruppo.str.startswith("E.")].itertuples():
        a(cella(x))
    a("")
    a(f"Sul percorso reale hanno i CAGR più alti di tutto il test. Ma rischiano in media 4–7 volte il livello prudente, e la sequenza dei trade di questi 3 anni è stata eccezionalmente favorevole. Il Monte Carlo di [MARTINGALA.md](MARTINGALA.md) rimescola gli stessi trade dell'ORB in ordine casuale. Al livello aggressivo la martingala morbida ha il {pct(mcg[('aggressivo', 'morbida')]['mc_prob_calo_oltre_80_pct'], False)} di probabilità di un calo oltre l'80%, la D'Alembert il {pct(mcg[('aggressivo', 'dalembert')]['mc_prob_calo_oltre_80_pct'], False)}, la regola standard lo {pct(mcg[('aggressivo', 'standard')]['mc_prob_calo_oltre_80_pct'], False)}.")
    a("")

    a("## 6. Cosa usare per il CAGR massimo")
    a("")
    a("| Obiettivo | Regola | Perché |")
    a("|---|---|---|")
    a(f"| CAGR massimo con rischio ancora controllato | **Standard 4x** (livello aggressivo) | CAGR mediano {pct(s4.partenze_rend_annuo_mediano)}, nessuna partenza in perdita né chiusura forzata. È il punto oltre cui rischiare di più non fa più crescere il conto. |")
    a(f"| Stesso CAGR, caso peggiore migliore | RSI(2) a 4x, ORB a 2x | CAGR mediano {pct(w.partenze_rend_annuo_mediano)}, partenza peggiore {pct(w.partenze_rend_annuo_peggiore)}. Il peso è scelto sugli stessi dati: è un'indicazione, non una certezza. |")
    a(f"| Crescita forte con meno rischio | Standard 3x (metà Kelly) | Nel bootstrap il CAGR mediano è {pct(bt[3]['cagr_mediano_pct'])} e la probabilità di un calo oltre l'80% lo {pct(bt[3]['prob_calo_oltre_80_pct'], False)}. Sul conto da 50 € però la partenza peggiore ha fatto {pct(s3.partenze_rend_annuo_peggiore)} l'anno. |")
    a("| Da evitare | Oltre 4x, RSI(2) sopra il peso normale, martingale | Il CAGR non sale, oppure sale solo grazie alla fortuna, e le chiusure forzate diventano frequenti. |")
    a("")
    a(f"Anche il livello 4x ha avuto cali fino al {pct(-s4.partenze_dd_peggiore, False)} in qualche partenza, e nel bootstrap ha il {pct(bt[4]['prob_calo_oltre_50_pct'], False)} di probabilità di un calo oltre il 50%. Va usato solo con soldi che si è pronti a perdere. Inoltre le 4 strategie sono state scelte guardando questi stessi 3 anni ([STRATEGIE.md](STRATEGIE.md)): nel futuro conviene aspettarsi un CAGR più basso.")
    a("")
    a("## Come riprodurre")
    a("")
    a("```")
    a("python scripts/massimizza_cagr.py dati/ .        # 25 varianti x 15 percorsi + bootstrap")
    a("python scripts/report_massimizza_cagr.py .       # questo report")
    a("```")
    a("")
    a("File: `risultati/massimizza_cagr.csv`, `risultati/massimizza_cagr_bootstrap.json`.")
    open(f"{repo}/MASSIMIZZA_CAGR.md", "w").write("\n".join(o) + "\n")
    print("\n".join(o))


if __name__ == "__main__":
    main(sys.argv[1])
