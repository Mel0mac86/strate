"""Scrive ANTI_MARTINGALA.md dai risultati di anti_martingala.py.

Uso: python scripts/report_anti_martingala.py <cartella_repo>
"""
import json, sys
import pandas as pd

sys.path.insert(0, __import__("os").path.dirname(__file__))
from anti_martingala import VARIANTI, CONFIG  # noqa: E402
from report_ottimizzazione import eur, pct  # noqa: E402

LIV = ["prudente", "medio", "aggressivo"]
MOLT_LIV = {"prudente": 1, "medio": 2, "aggressivo": 4}
CORTO = {"standard": "Standard (% fissa del conto)", "fisso": "Rischio fisso in €", "semestrale": "Rischio in € ricalcolato ogni 6 mesi", "paroli": "Paroli",
         "progressiva": "Progressiva", "difensiva": "Difensiva", "completa": "Completa", "curva": "Curva del conto"}


def num(x, d=2):
    return f"{x:.{d}f}".replace(".", ",").replace("-", "−")


def efficienza(r):
    return r.partenze_rend_annuo_mediano / abs(r.partenze_dd_peggiore) if r.partenze_dd_peggiore < 0 else float("nan")


def tabella(R, cfg, w):
    w("| Livello | Regola | Capitale finale | Calo max | Rischio medio usato | Rend. annuo mediano (13 partenze) "
      "| Partenza peggiore | Partenze in perdita | Calo max peggiore | Rendimento / calo | Chiusure forzate | Ultimo anno |")
    w("|---|---|---|---|---|---|---|---|---|---|---|---|")
    for liv in LIV:
        for v in VARIANTI:
            r = R[(R.configurazione == cfg) & (R.rischio == liv) & (R.variante == v)].iloc[0]
            nome = f"**{CORTO[v]}**" if v == "standard" else CORTO[v]
            w(f"| {liv} | {nome} | {eur(r.capitale_finale)} | {pct(r.max_dd_pct)} | {num(r.moltiplicatore_medio)}x "
              f"| {pct(r.partenze_rend_annuo_mediano)} | {pct(r.partenze_rend_annuo_peggiore)} | {int(r.partenze_in_perdita)}/13 "
              f"| {pct(r.partenze_dd_peggiore)} | {num(efficienza(r))} | {int(r.partenze_con_chiusura_forzata)} "
              f"| {eur(r.ultimo_anno_capitale_finale)} ({pct(r.ultimo_anno_rend_pct)}) |")


def r_(R, cfg, liv, v):
    return R[(R.configurazione == cfg) & (R.rischio == liv) & (R.variante == v)].iloc[0]


def conclusioni(R, dip):
    out = []
    w = out.append
    sc, pp = r_(R, "consigliata", "medio", "standard"), r_(R, "consigliata", "prudente", "paroli")
    fa = [r_(R, c, "aggressivo", v) for c in CONFIG for v in ("paroli", "progressiva", "completa")]
    fx = r_(R, "consigliata", "medio", "fisso")
    orb = dip["consigliata"]["ORB"]
    w("## 5. Conclusioni")
    w("")
    w(f"1. **Le vincite non seguono le vincite.** In nessuna strategia la probabilità di vincere dopo una vincita è significativamente più alta che dopo una perdita. Per l'ORB è anzi un po' più bassa ({pct(orb['p_vince_dopo_vincita'], False)} contro {pct(orb['p_vince_dopo_perdita'], False)}). Senza questa dipendenza l'anti-martingala non ha nulla da sfruttare.")
    w(f"2. **Aumentare dopo le vincite (Paroli, progressiva) fa guadagnare di più solo perché si rischia di più.** A parità di rischio medio fa peggio. Il Paroli al livello prudente rischia in media {num(pp.moltiplicatore_medio)} volte di più e ha un rendimento mediano di {pct(pp.partenze_rend_annuo_mediano)} con un calo fino al {pct(-pp.partenze_dd_peggiore, False)}. La regola standard al livello medio rischia 2 volte di più, ma rende {pct(sc.partenze_rend_annuo_mediano)} con un calo fino al {pct(-sc.partenze_dd_peggiore, False)}.")
    w(f"3. **Al livello aggressivo l'anti-martingala porta alla rovina.** Con Paroli, progressiva e completa, la chiusura forzata ESMA scatta in {min(int(x.partenze_con_chiusura_forzata) for x in fa)}–{max(int(x.partenze_con_chiusura_forzata) for x in fa)} partenze su 13. Dopo 2–3 vincite di fila il rischio arriva a 2–4 volte il normale, e la perdita che segue colpisce proprio la posizione più grande.")
    dc, dp = r_(R, "consigliata", "medio", "difensiva"), r_(R, "precedente", "medio", "difensiva")
    w(f"4. **Ridurre dopo le perdite (difensiva) o seguire la curva del conto dà risultati che cambiano da una configurazione all'altra.** Nella configurazione precedente la difensiva al livello medio va meglio della standard: {pct(dp.partenze_rend_annuo_mediano)} mediano, nessuna partenza in perdita. Nella consigliata, invece, rende meno della standard ({pct(dc.partenze_rend_annuo_mediano)} contro {pct(sc.partenze_rend_annuo_mediano)}) con un calo simile. La curva del conto va peggio della standard nella configurazione consigliata. Con 50 € il rischio dimezzato finisce spesso sotto il lotto minimo, e molti trade vengono saltati: parte di queste differenze dipende da quali trade si saltano, non dalla regola.")
    w(f"5. **La sorpresa è il contrario dell'anti-martingala: il rischio fisso in €, senza reinvestire.** Al livello medio della configurazione consigliata non perde da nessuna partenza: la peggiore fa {pct(fx.partenze_rend_annuo_peggiore)} l'anno, con un calo massimo del {pct(-fx.partenze_dd_peggiore, False)}. Il motivo è che, quando il conto cresce, lo stesso rischio in € diventa una percentuale sempre più piccola: il conto si \"protegge\" da solo. Il prezzo è che cresce più piano, perché i guadagni non vengono reinvestiti. Al livello aggressivo il vantaggio sparisce: quando il conto scende sotto i 50 €, la stessa cifra in € diventa un rischio troppo alto. La versione che ricalcola il rischio ogni 6 mesi perde gran parte del vantaggio.")
    w("")
    w("**In pratica:** l'anti-martingala non migliora queste strategie, quindi resta la regola standard (rischio in % fissa del conto) della configurazione consigliata in [OTTIMIZZAZIONE.md](OTTIMIZZAZIONE.md). Chi vuole un conto più stabile può rischiare una cifra fissa in € al livello medio e alzarla solo di rado, per esempio quando il conto è raddoppiato. Questa regola esatta non è stata testata: ricalcolarla ogni 6 mesi ha già tolto buona parte della stabilità.")
    w("")
    w("> **Attenzione a un errore comune nei backtest dell'anti-martingala.** Nella prima versione di questo test il Paroli portava 50 € a oltre 2.000 € al livello medio. Il simulatore, però, dimensionava il trade ORB sull'S&P 500 conoscendo già il risultato del trade sul Nasdaq dello stesso giorno, che va quasi sempre nella stessa direzione. Corretto l'errore, il vantaggio è sparito. Se un'anti-martingala sembra miracolosa, quasi sempre usa un'informazione che nella realtà non si ha ancora.")
    return out


def main(repo, testo_conclusioni=None):
    R = pd.read_csv(f"{repo}/risultati/anti_martingala.csv")
    dip = json.load(open(f"{repo}/risultati/anti_martingala_dipendenza_trade.json"))
    righe = []
    w = righe.append
    w("# Anti-martingala sul conto da 50 €")
    w("")
    w("**Conto:** 50 € iniziali, broker con micro-lotti. Valgono le stesse regole di [CONTO_50_EURO.md](CONTO_50_EURO.md): lotti minimi, margine ESMA, chiusura forzata, swap e cambio reali.")
    w("**Periodo:** dall'11/12/2023 al 10/12/2026. Ogni regola è provata anche da 13 date di partenza (ogni 2 mesi da dicembre 2023 a dicembre 2025) e sull'ultimo anno.")
    w("")
    w("> Non è una consulenza finanziaria: sono risultati passati di un backtest.")
    w("")
    w("L'**anti-martingala** fa il contrario della martingala: **aumenta la posizione dopo una vincita e la riduce dopo una perdita**. L'idea è sfruttare le serie fortunate e rischiare poco in quelle sfortunate.")
    w("")
    w("Funziona solo se le vincite tendono davvero a seguire altre vincite. Se i trade sono indipendenti, cambiare la dimensione in base all'ultimo risultato non aumenta il guadagno atteso: sposta solo il rischio.")
    w("")
    w("## Regole provate")
    w("")
    w("Il moltiplicatore si applica al rischio per trade del livello scelto (prudente, medio o aggressivo). Le vincite e le perdite si contano **separatamente per ogni strategia**: una perdita dell'ORB non riduce i trade di RSI(2).")
    w("")
    w("| Regola | Come funziona |")
    w("|---|---|")
    for v, (desc, _) in VARIANTI.items():
        w(f"| {CORTO[v]} | {desc.split(': ', 1)[-1] if ': ' in desc else desc} |")
    w("")
    w("La regola **standard** è già una forma di anti-martingala, ma sul capitale: il rischio è una percentuale fissa del conto, quindi in euro cresce quando il conto sale e scende quando il conto cala. La regola **rischio fisso in €** serve come confronto: rischia sempre la stessa cifra, calcolata sui 50 € iniziali, e quindi non reinveste i guadagni.")
    w("")
    w("Tutte le operazioni intraday dello stesso giorno (ORB su Nasdaq e S&P 500) sono dimensionate con il conto e la serie di vincite di inizio sessione. Il risultato di una non è noto quando si apre l'altra.")
    w("")
    w("## 1. Le vincite seguono le vincite?")
    w("")
    w("Trade della regola standard al livello medio, in ordine di chiusura, separati per strategia:")
    w("")
    w("| Configurazione | Strategia | Trade | Win rate | Vince dopo una vincita | Vince dopo una perdita | Differenza significativa? | Rend. medio dopo vincita | Rend. medio dopo perdita | Autocorrelazione |")
    w("|---|---|---|---|---|---|---|---|---|---|")
    for cfg, d in dip.items():
        for strat, x in d.items():
            sig = "sì" if abs(x["z"]) >= 1.96 else "no"
            w(f"| {cfg} | {strat} | {x['trade']} | {pct(x['win_rate'], False)} | {pct(x['p_vince_dopo_vincita'], False)} "
              f"| {pct(x['p_vince_dopo_perdita'], False)} | {sig} (z = {num(x['z'])}) | {num(x['rend_medio_dopo_vincita_pct'], 3)}% "
              f"| {num(x['rend_medio_dopo_perdita_pct'], 3)}% | {num(x['autocorrelazione_rend'], 3)} |")
    w("")
    w("\"Differenza significativa\" vuol dire che |z| ≥ 1,96, cioè che la differenza fra le due probabilità difficilmente è dovuta al caso, al 95%. Il rendimento è in % del conto al momento dell'ingresso.")
    w("")
    w("## 2. Configurazione consigliata: RSI(2) + ORB, walk-forward con parametri fissi")
    w("")
    tabella(R, "consigliata", w)
    w("")
    w("\"Rischio medio usato\" è la media del moltiplicatore sui trade eseguiti: sopra 1x la regola rischia in media più della standard. \"Rendimento / calo\" è il rendimento annuo mediano diviso per il calo massimo peggiore. Più è alto, più guadagno si ottiene per ogni punto di calo sopportato.")
    w("")
    w("## 3. Configurazione precedente: RSI(2) + ORB + Trend oro/argento")
    w("")
    tabella(R, "precedente", w)
    w("")
    w("## 4. Confronto a parità di rischio")
    w("")
    w("Una regola che rischia in media 1,8 volte di più guadagna di più quasi per forza. La domanda giusta è se guadagna di più **rispetto a rischiare semplicemente di più in modo costante**. Per ogni regola qui sotto c'è la regola standard al livello con rischio medio più vicino. Il calcolo è fatto al livello prudente della configurazione consigliata.")
    w("")
    w("| Regola (livello prudente) | Rischio medio | Rend. annuo mediano | Calo max peggiore | Rendimento / calo | Standard con rischio simile | Rend. annuo mediano | Calo max peggiore | Rendimento / calo |")
    w("|---|---|---|---|---|---|---|---|---|")
    for v in VARIANTI:
        if v in ("standard", "fisso", "semestrale"):
            continue
        r = R[(R.configurazione == "consigliata") & (R.rischio == "prudente") & (R.variante == v)].iloc[0]
        liv = min(LIV, key=lambda l: abs(MOLT_LIV[l] - r.moltiplicatore_medio))
        s = R[(R.configurazione == "consigliata") & (R.rischio == liv) & (R.variante == "standard")].iloc[0]
        w(f"| {CORTO[v]} | {num(r.moltiplicatore_medio)}x | {pct(r.partenze_rend_annuo_mediano)} | {pct(r.partenze_dd_peggiore)} "
          f"| {num(efficienza(r))} | standard {liv} ({MOLT_LIV[liv]}x) | {pct(s.partenze_rend_annuo_mediano)} "
          f"| {pct(s.partenze_dd_peggiore)} | {num(efficienza(s))} |")
    w("")
    righe.extend(testo_conclusioni or conclusioni(R, dip))
    w("")
    w("## Come riprodurre")
    w("")
    w("```")
    w("python scripts/download_data.py dati/")
    w("python scripts/anti_martingala.py dati/ .     # 48 configurazioni x 15 percorsi")
    w("python scripts/report_anti_martingala.py .    # questo report")
    w("```")
    w("")
    w("File prodotti in `risultati/`:")
    w("- `anti_martingala.csv`: tutte le configurazioni;")
    w("- `anti_martingala_curve.csv.gz`: le curve del conto;")
    w("- `anti_martingala_dipendenza_trade.json`: le statistiche sulla sequenza dei trade.")
    open(f"{repo}/ANTI_MARTINGALA.md", "w").write("\n".join(righe) + "\n")
    print("\n".join(righe))


if __name__ == "__main__":
    main(sys.argv[1])
