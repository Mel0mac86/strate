"""Scrive MARTINGALA.md dai risultati di martingala.py (e del test anti-martingala per il confronto).

Uso: python scripts/report_martingala.py <cartella_repo>
"""
import json, os, sys
import pandas as pd

sys.path.insert(0, os.path.dirname(__file__))
from martingala import VARIANTI  # noqa: E402
from report_ottimizzazione import eur, pct  # noqa: E402
from report_anti_martingala import num, efficienza  # noqa: E402

LIV = ["prudente", "medio", "aggressivo"]
MOLT_LIV = {"prudente": 1, "medio": 2, "aggressivo": 4}
CORTO = {"standard": "Standard (% fissa del conto)", "classica": "Martingala classica (max 8x)",
         "illimitata": "Martingala senza limite", "morbida": "Martingala morbida (×1,5, max 3x)",
         "dalembert": "D'Alembert", "sul_conto": "Martingala sul conto"}


def eff(r, liv):
    """Rischio davvero preso in media, in multipli del rischio standard del livello prudente."""
    return r.rischio_effettivo_medio * MOLT_LIV[liv]


def r_(R, cfg, liv, v):
    return R[(R.configurazione == cfg) & (R.rischio == liv) & (R.variante == v)].iloc[0]


def tabella(R, cfg, w):
    w("| Livello | Regola | Capitale finale | Calo max | Moltiplicatore medio chiesto | Moltiplicatore massimo chiesto | Rischio effettivo medio | Rend. annuo mediano (13 partenze) "
      "| Partenza peggiore | Partenze in perdita | Calo max peggiore | Rendimento / calo | Partenze con chiusura forzata | Ultimo anno |")
    w("|---|---|---|---|---|---|---|---|---|---|---|---|---|---|")
    for liv in LIV:
        for v in VARIANTI:
            r = r_(R, cfg, liv, v)
            nome = f"**{CORTO[v]}**" if v == "standard" else CORTO[v]
            w(f"| {liv} | {nome} | {eur(r.capitale_finale)} | {pct(r.max_dd_pct)} | {num(r.moltiplicatore_medio)}x "
              f"| {num(r.moltiplicatore_max, 0)}x | {num(eff(r, liv))}x | {pct(r.partenze_rend_annuo_mediano)} | {pct(r.partenze_rend_annuo_peggiore)} "
              f"| {int(r.partenze_in_perdita)}/13 | {pct(r.partenze_dd_peggiore)} | {num(efficienza(r))} "
              f"| {int(r.partenze_con_chiusura_forzata)}/13 | {eur(r.ultimo_anno_capitale_finale)} ({pct(r.ultimo_anno_rend_pct)}) |")


MC_NOMI = {"standard": "Standard", "classica": "Classica (max 8x)", "illimitata": "Senza limite",
           "morbida": "Morbida", "dalembert": "D'Alembert"}


def sezione_mc(mc):
    out = []
    w = out.append
    w("## 5. Il backtest è stato fortunato? Monte Carlo sull'ordine dei trade")
    w("")
    w(f"Il backtest mostra una sola sequenza di trade. Per la martingala l'ordine conta più di tutto, perché la rovina arriva da una lunga serie di perdite. Ho preso i **{mc['trade']} trade reali dell'ORB sul Nasdaq** (30 minuti, costi inclusi, win rate {pct(mc['win_rate_pct'], False)}, guadagno medio {num(mc['R_medio'], 3)} volte il rischio) e li ho rimescolati **5.000 volte**. I trade e il guadagno medio restano gli stessi, cambia solo l'ordine. Il rischio è in % del conto, con il limite di leva ESMA 1:20.")
    w("")
    w(f"**Nel periodo reale la serie di perdite più lunga è stata di {mc['serie_perdite_max_reale']} trade. Con un ordine casuale la serie più lunga tipica è di {num(mc['serie_perdite_max_mediana_rimescolati'], 0)}.** Il periodo testato ha avuto serie di perdite insolitamente corte, cioè proprio le condizioni ideali per la martingala.")
    w("")
    w("| Livello | Regola | Periodo reale: capitale × | Periodo reale: calo max | Ordine casuale: capitale × mediano | Ordine casuale: capitale × nel 5% peggiore | Prob. di chiudere in perdita | Prob. calo oltre 50% | Prob. calo oltre 80% | Su 100 ordini casuali, quanti fanno peggio del reale |")
    w("|---|---|---|---|---|---|---|---|---|---|")
    for x in mc["risultati"]:
        w(f"| {x['rischio']} | {MC_NOMI[x['regola']]} | {num(x['reale_multiplo_finale'])} | {pct(x['reale_calo_max_pct'])} "
          f"| {num(x['mc_multiplo_mediano'])} | {num(x['mc_multiplo_5pct'])} | {pct(x['mc_prob_in_perdita_pct'], False)} "
          f"| {pct(x['mc_prob_calo_oltre_50_pct'], False)} | {pct(x['mc_prob_calo_oltre_80_pct'], False)} | {num(x['percentile_reale_fra_rimescolati'], 0)} |")
    w("")
    w("Con la regola standard il capitale finale non dipende dall'ordine dei trade, perché ogni trade rischia la stessa percentuale. Cambia solo il calo massimo. Con la martingala invece l'ordine decide tutto.")
    w("")
    return out


def conclusioni_testo(R, dip, mc):
    out = []
    w = out.append
    g = {(x["rischio"], x["regola"]): x for x in mc["risultati"]}
    cm, sm = g[("medio", "classica")], g[("medio", "standard")]
    perc = [x["percentile_reale_fra_rimescolati"] for x in mc["risultati"] if x["regola"] != "standard"]
    agg = [r_(R, c, "aggressivo", v) for c in ("consigliata", "precedente") for v in ("classica", "illimitata", "dalembert")]
    w("## 6. Conclusioni")
    w("")
    w("1. **Nel backtest la martingala sembra funzionare.** Ai livelli prudente e medio rende più della regola standard dello stesso livello, ed è questo che la fa sembrare una buona idea. Però rischia in media 2–4 volte di più. A parità di rischio effettivo (sezione 4) la regola standard rende quasi sempre di più.")
    w(f"2. **Ma è fortuna nell'ordine dei trade.** La sequenza reale è migliore di {num(min(perc), 0)}–{num(max(perc), 0)} ordini casuali su 100 per ogni tipo di martingala. Con gli stessi trade in ordine casuale, la martingala classica al livello medio ha un capitale finale mediano di {num(cm['mc_multiplo_mediano'])} volte quello iniziale, praticamente uguale alla standard ({num(sm['mc_multiplo_mediano'])} volte). Però ha il {pct(cm['mc_prob_in_perdita_pct'], False)} di probabilità di chiudere in perdita, contro lo {pct(sm['mc_prob_in_perdita_pct'], False)} della standard. Ha anche il {pct(cm['mc_prob_calo_oltre_80_pct'], False)} di probabilità di un calo oltre l'80%, contro lo {pct(sm['mc_prob_calo_oltre_80_pct'], False)}.")
    w("3. **Non c'è un vantaggio statistico da sfruttare.** La probabilità di vincere dopo una perdita non è significativamente più alta (sezione 1). La martingala non aumenta il guadagno atteso: lo sposta da \"tanti piccoli guadagni\" a \"rare perdite enormi\".")
    alti = [int(x.partenze_con_chiusura_forzata) for x in agg if x.partenze_con_chiusura_forzata >= 5]
    w(f"4. **Al livello aggressivo il conto salta già nel backtest.** Si guardano classica, senza limite e D'Alembert sulle due configurazioni, cioè 6 casi. In {len(alti)} di questi la chiusura forzata ESMA scatta in {min(alti)}–{max(alti)} partenze su 13, con un calo massimo del {pct(-min(x.partenze_dd_peggiore for x in agg), False)}.")
    w("5. **Con 50 € la martingala ha un limite fisico.** Dopo 3–4 perdite di fila la posizione voluta supera il margine disponibile, e il broker la riduce. Quindi la prima vincita non recupera tutte le perdite, e il meccanismo si rompe proprio quando servirebbe.")
    c1, s1 = r_(R, "consigliata", "medio", "sul_conto"), r_(R, "consigliata", "medio", "standard")
    c2, s2 = r_(R, "precedente", "medio", "sul_conto"), r_(R, "precedente", "medio", "standard")
    ca = r_(R, "consigliata", "aggressivo", "sul_conto")
    w(f"6. **La martingala sul conto** raddoppia il rischio quando il conto è sotto più del 20% dal suo massimo. Al livello medio ha migliorato un po' i risultati in tutte e due le configurazioni. Il rendimento mediano passa da {pct(s1.partenze_rend_annuo_mediano)} a {pct(c1.partenze_rend_annuo_mediano)} nella consigliata e da {pct(s2.partenze_rend_annuo_mediano)} a {pct(c2.partenze_rend_annuo_mediano)} nella precedente. Ha funzionato perché in questi 3 anni ogni calo è stato recuperato. Ma è la stessa scommessa: se un calo non si recupera, si raddoppia il rischio nel momento peggiore. Al livello aggressivo della configurazione consigliata porta a chiusure forzate in {int(ca.partenze_con_chiusura_forzata)} partenze su 13 e a un calo massimo del {pct(-ca.partenze_dd_peggiore, False)}.")
    w("")
    w("**In pratica: la martingala non va usata con queste strategie.** Resta la regola standard (rischio in % fissa del conto) della configurazione consigliata in [OTTIMIZZAZIONE.md](OTTIMIZZAZIONE.md). Se si vuole rischiare di più, conviene alzare il livello in modo costante: dà lo stesso guadagno atteso con un rischio di rovina molto più basso.")
    return out


def main(repo, conclusioni=None):
    R = pd.read_csv(f"{repo}/risultati/martingala.csv")
    dip = json.load(open(f"{repo}/risultati/martingala_dipendenza_trade.json"))
    righe = []
    w = righe.append
    w("# Martingala sul conto da 50 €")
    w("")
    w("**Conto:** 50 € iniziali, broker con micro-lotti. Valgono le stesse regole di [CONTO_50_EURO.md](CONTO_50_EURO.md): lotti minimi, margine ESMA, chiusura forzata, swap e cambio reali.")
    w("**Periodo:** dall'11/12/2023 al 10/12/2026. Ogni regola è provata anche da 13 date di partenza (ogni 2 mesi da dicembre 2023 a dicembre 2025) e sull'ultimo anno. Il banco di prova è lo stesso di [ANTI_MARTINGALA.md](ANTI_MARTINGALA.md).")
    w("")
    w("> Non è una consulenza finanziaria: sono risultati passati di un backtest.")
    w("")
    w("La **martingala** aumenta la posizione dopo ogni perdita, così la prima vincita recupera tutte le perdite precedenti. Il problema è la serie di perdite lunga: la posizione cresce in modo esponenziale (1, 2, 4, 8, 16…) e prima o poi supera ciò che il conto può sostenere.")
    w("")
    w("## Regole provate")
    w("")
    w("Il moltiplicatore si applica al rischio per trade del livello scelto (prudente, medio o aggressivo). Vincite e perdite si contano **separatamente per ogni strategia**. Tutte le operazioni intraday dello stesso giorno sono dimensionate con lo stato di inizio sessione, perché il risultato di una non è noto quando si apre l'altra. Se il margine libero non basta, la posizione viene ridotta a quella che il margine permette, come farebbe il broker.")
    w("")
    w("| Regola | Come funziona |")
    w("|---|---|")
    for v, (desc, _) in VARIANTI.items():
        w(f"| {CORTO[v]} | {desc.split(': ', 1)[-1]} |")
    w("")
    w("## 1. C'è qualcosa da recuperare? Le vincite dopo le perdite")
    w("")
    w("La martingala avrebbe un vantaggio reale solo se, dopo una perdita, la probabilità di vincere fosse più alta. Trade della regola standard al livello medio:")
    w("")
    w("| Configurazione | Strategia | Trade | Win rate | Vince dopo una perdita | Vince dopo una vincita | Differenza significativa? |")
    w("|---|---|---|---|---|---|---|")
    for cfg, d in dip.items():
        for strat, x in d.items():
            sig = "sì" if abs(x["z"]) >= 1.96 else "no"
            w(f"| {cfg} | {strat} | {x['trade']} | {pct(x['win_rate'], False)} | {pct(x['p_vince_dopo_perdita'], False)} "
              f"| {pct(x['p_vince_dopo_vincita'], False)} | {sig} (z = {num(-x['z'])}) |")
    w("")
    w("\"Differenza significativa\" vuol dire |z| ≥ 1,96, cioè una differenza che difficilmente è dovuta al caso, al 95%.")
    w("")
    w("## 2. Configurazione consigliata: RSI(2) + ORB, walk-forward con parametri fissi")
    w("")
    tabella(R, "consigliata", w)
    w("")
    w("Il **moltiplicatore chiesto** è quello voluto dalla regola. Il **rischio effettivo medio** è il rischio davvero preso, in multipli del rischio standard del livello prudente: tiene conto del lotto minimo e del margine, che spesso riducono la posizione voluta. \"Rendimento / calo\" è il rendimento annuo mediano diviso per il calo massimo peggiore.")
    w("")
    w("## 3. Configurazione precedente: RSI(2) + ORB + Trend oro/argento")
    w("")
    tabella(R, "precedente", w)
    w("")
    w("## 4. Confronto a parità di rischio effettivo")
    w("")
    w("Una regola che rischia di più guadagna di più quasi per forza. Per ogni martingala c'è la regola standard con il rischio effettivo medio più vicino, nella stessa configurazione:")
    w("")
    w("| Configurazione | Regola | Livello | Rischio effettivo | Rend. annuo mediano | Calo max peggiore | Chiusure forzate | Standard più vicino | Rischio effettivo | Rend. annuo mediano | Calo max peggiore | Chiusure forzate |")
    w("|---|---|---|---|---|---|---|---|---|---|---|---|")
    for cfg in ("consigliata", "precedente"):
        for v in VARIANTI:
            if v in ("standard", "sul_conto"):
                continue
            r = r_(R, cfg, "prudente", v)
            liv = min(LIV, key=lambda l: abs(eff(r_(R, cfg, l, "standard"), l) - eff(r, "prudente")))
            s = r_(R, cfg, liv, "standard")
            w(f"| {cfg} | {CORTO[v]} | prudente | {num(eff(r, 'prudente'))}x | {pct(r.partenze_rend_annuo_mediano)} | {pct(r.partenze_dd_peggiore)} "
              f"| {int(r.partenze_con_chiusura_forzata)}/13 | standard {liv} | {num(eff(s, liv))}x | {pct(s.partenze_rend_annuo_mediano)} "
              f"| {pct(s.partenze_dd_peggiore)} | {int(s.partenze_con_chiusura_forzata)}/13 |")
    w("")
    mc = json.load(open(f"{repo}/risultati/martingala_montecarlo.json"))
    righe.extend(sezione_mc(mc))
    righe.extend(conclusioni_testo(R, dip, mc))
    w("")
    w("## Come riprodurre")
    w("")
    w("```")
    w("python scripts/download_data.py dati/")
    w("python scripts/martingala.py dati/ .     # 36 configurazioni x 15 percorsi")
    w("python scripts/martingala_montecarlo.py dati/ .   # 5.000 ordini casuali dei trade ORB")
    w("python scripts/report_martingala.py .    # questo report")
    w("```")
    w("")
    w("File prodotti in `risultati/`: `martingala.csv`, `martingala_curve.csv.gz`, `martingala_dipendenza_trade.json`, `martingala_montecarlo.json`.")
    open(f"{repo}/MARTINGALA.md", "w").write("\n".join(righe) + "\n")
    print("\n".join(righe))


if __name__ == "__main__":
    main(sys.argv[1])
