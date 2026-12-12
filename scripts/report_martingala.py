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
    righe.extend(conclusioni(R, dip) if conclusioni else [])
    w("")
    w("## Come riprodurre")
    w("")
    w("```")
    w("python scripts/download_data.py dati/")
    w("python scripts/martingala.py dati/ .     # 36 configurazioni x 15 percorsi")
    w("python scripts/report_martingala.py .    # questo report")
    w("```")
    w("")
    w("File prodotti in `risultati/`: `martingala.csv`, `martingala_curve.csv.gz`, `martingala_dipendenza_trade.json`.")
    open(f"{repo}/MARTINGALA.md", "w").write("\n".join(righe) + "\n")
    print("\n".join(righe))


if __name__ == "__main__":
    main(sys.argv[1])
