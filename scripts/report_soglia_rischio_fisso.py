"""Scrive SOGLIA_RISCHIO_FISSO.md dai risultati di soglia_rischio_fisso.py.

Uso: python scripts/report_soglia_rischio_fisso.py <cartella_repo>
"""
import os, sys
import pandas as pd

sys.path.insert(0, os.path.dirname(__file__))
from report_ottimizzazione import eur, pct  # noqa: E402
from report_anti_martingala import num  # noqa: E402


def main(repo):
    R = pd.read_csv(f"{repo}/risultati/soglia_rischio_fisso.csv")
    r = lambda n: R[R.variante == n].iloc[0]
    st = r("Standard 4x (nessuna soglia)")
    c0 = r("10% del conto fin dall'inizio")
    c100, c150, c250, c500 = (r(f"4x, poi 10% del conto da {s} €") for s in (100, 150, 250, 500))
    f100, f150, f250 = (r(f"4x, poi 10% di {s} € = {s // 10},00 € fissi a trade") for s in (100, 150, 250))
    conto10 = R[R.gruppo == "A. 10% del conto dopo la soglia"]
    basse = R[R.gruppo == "C. Percentuali più basse (confronto)"]
    fisso10 = R[R.gruppo == "B. 10% in euro fisso dopo la soglia"]
    # le affermazioni del testo devono valere sui dati
    raggiunte = conto10[conto10.partenze_che_raggiungono_la_soglia > 0]
    assert (raggiunte.partenze_con_chiusura_forzata == raggiunte.partenze_che_raggiungono_la_soglia).all()
    assert c500.partenze_che_raggiungono_la_soglia == 0 and c500.capitale_finale == st.capitale_finale
    assert (raggiunte.rischio_orb_dopo_pct < 6).all() and (raggiunte.rischio_rsi2_dopo_pct > 8).all()
    assert ((basse.partenze_con_chiusura_forzata == 0) & (basse.partenze_in_perdita == 0)).all()
    assert (basse.partenze_rend_annuo_mediano < st.partenze_rend_annuo_mediano).all()
    assert (fisso10[fisso10.partenze_che_raggiungono_la_soglia > 0].partenze_con_chiusura_forzata > 0).all()
    assert f150.rischio_rsi2_dopo_pct > 15
    fuori = R[(R.variante != st.variante) & (R.partenze_che_raggiungono_la_soglia > 0)]
    assert (fuori.partenze_rend_annuo_mediano < st.partenze_rend_annuo_mediano).all()

    o = []
    a = o.append
    a("# Rischio fisso del 10% dopo una soglia del conto")
    a("")
    a("**Configurazione:** quella del CAGR massimo, cioè RSI(2) + ORB con walk-forward e parametri fissi, livello 4x ([MASSIMIZZA_CAGR.md](MASSIMIZZA_CAGR.md)). **Conto:** 50 € iniziali, micro-lotti, costi, swap, lotti minimi, margine ESMA e chiusura forzata reali. **Periodo:** dall'11/12/2023 al 10/12/2026, più 13 date di partenza (ognuna da 50 €) e l'ultimo anno.")
    a("")
    a("> Non è una consulenza finanziaria: sono risultati passati di un backtest.")
    a("")
    a("**La regola:** si usa la regola normale a 4x finché il conto non arriva a una soglia (100, 150, 250 o 500 €, cioè 2, 3, 5 o 10 volte il capitale iniziale). Da lì in poi ogni trade rischia il 10%, e la soglia resta valida anche se poi il conto scende. Ho provato due versioni:")
    a("")
    a("- **A. 10% del conto:** il 10% del conto del momento, quindi il rischio in euro continua a crescere col conto.")
    a("- **B. 10% in euro fisso:** il 10% del conto al momento della soglia, poi sempre la stessa cifra in euro. Per esempio, con la soglia a 100 € si rischiano 10 € a trade.")
    a("")
    a("Per confronto ci sono anche il 5% e il 2% del conto. Il **rischio** di un trade è quanto si perde se il prezzo arriva allo stop (ORB) o si muove di 1 ATR contro, cioè dell'escursione media giornaliera (RSI(2)).")
    a("")
    a(f"Con la regola normale a 4x ogni trade rischia in media il {pct(st.rischio_rsi2_prima_pct, False)} del conto per RSI(2) e l'{pct(st.rischio_orb_prima_pct, False)} per l'ORB. Il 10% è più del doppio per RSI(2) e circa 7 volte tanto per l'ORB.")
    a("")
    a("## In breve")
    a("")
    a(f"1. **Il 10% del conto fa saltare il conto ogni volta.** In tutte le partenze che arrivano alla soglia scatta la chiusura forzata ESMA. Con la soglia a 100 € il conto sul percorso dal 2023 finisce a {eur(c100.capitale_finale)}, con un calo massimo del {pct(-c100.max_dd_pct, False)}.")
    a(f"2. **Il motivo: il 10% a trade è troppo.** RSI(2) apre su più indici insieme, che spesso si muovono nella stessa direzione: un giorno storto colpisce tutte le posizioni insieme. Per l'ORB il 10% non si riesce nemmeno a raggiungere, perché lo stop è vicino e il margine ESMA blocca la posizione prima: il rischio vero si ferma intorno al {pct(c100.rischio_orb_dopo_pct, False)}. Il 10% è anche oltre il rischio di massima crescita calcolato in [MASSIMIZZA_CAGR.md](MASSIMIZZA_CAGR.md), dove rischiare di più fa crescere il conto più lentamente.")
    a(f"3. **Il 10% fisso in euro è una lotteria.** Con 10 € fissi da 100 € il percorso dal 2023 arriva a {eur(f100.capitale_finale)}, ma la chiusura forzata scatta in {int(f100.partenze_con_chiusura_forzata)} partenze su 13 e l'ultimo anno fa {pct(f100.ultimo_anno_rend_pct)}. Con 15 € fissi da 150 € il conto finisce a {eur(f150.capitale_finale)}. Con un importo fisso, quando il conto scende la percentuale rischiata sale: nella versione da 15 € un trade RSI(2) ha rischiato in media il {pct(f150.rischio_rsi2_dopo_pct, False)} del conto. È lo stesso meccanismo della martingala.")
    a(f"4. **La soglia di 500 € non viene mai raggiunta** in 3 anni da nessuna delle 13 partenze, quindi quella regola è uguale alla normale.")
    a(f"5. **Anche percentuali fisse più basse rendono meno della regola normale.** Il 5% e il 2% non fanno mai saltare il conto, ma il CAGR mediano scende fra {pct(basse.partenze_rend_annuo_mediano.min())} e {pct(basse.partenze_rend_annuo_mediano.max())}, contro {pct(st.partenze_rend_annuo_mediano)}. Una percentuale uguale per tutti i trade dà all'ORB, che è la strategia più debole, tanto rischio quanto a RSI(2). La regola normale invece dà a RSI(2) quasi il triplo del rischio dell'ORB.")
    a("")
    a(f"**Conclusione:** nessuna versione batte la regola normale a 4x (CAGR mediano {pct(st.partenze_rend_annuo_mediano)}, nessuna partenza in perdita né chiusura forzata). Se l'obiettivo è proteggere i guadagni dopo una soglia, ha più senso abbassare il rischio, non portarlo al 10%: vedi la regola decrescente in [RISCHIO_CRESCENTE.md](RISCHIO_CRESCENTE.md).")
    a("")
    a("## Risultati")
    a("")
    a("Il **rischio a trade dopo la soglia** è quello davvero preso in media sul percorso dall'11/12/2023, in % del conto. È più basso del previsto quando il margine non permette posizioni più grandi.")
    a("")
    a("| Regola | Soglia raggiunta il | Rischio a trade dopo la soglia (RSI(2) / ORB) | Capitale finale | CAGR | Calo max | Partenze che arrivano alla soglia | CAGR mediano (13 partenze) | Partenza peggiore | Calo max peggiore | Partenze con chiusura forzata | Ultimo anno |")
    a("|---|---|---|---|---|---|---|---|---|---|---|---|")
    for g in R.gruppo.unique():
        a(f"| *{g}* | | | | | | | | | | | |")
        for _, x in R[R.gruppo == g].iterrows():
            n = f"**{x.variante}**" if x.name == st.name else x.variante
            data = pd.Timestamp(x.data_soglia).strftime("%d/%m/%Y") if isinstance(x.data_soglia, str) and x.data_soglia else "mai"
            ris = (f"{pct(x.rischio_rsi2_dopo_pct, False)} / {pct(x.rischio_orb_dopo_pct, False)}" if pd.notna(x.rischio_rsi2_dopo_pct)
                   else f"({pct(x.rischio_rsi2_prima_pct, False)} / {pct(x.rischio_orb_prima_pct, False)} regola normale)")
            a(f"| {n} | {data} | {ris} | {eur(x.capitale_finale)} | {pct(x.rend_annuo_pct)} | {pct(x.max_dd_pct)} "
              f"| {int(x.partenze_che_raggiungono_la_soglia)}/13 | {pct(x.partenze_rend_annuo_mediano)} | {pct(x.partenze_rend_annuo_peggiore)} "
              f"| {pct(x.partenze_dd_peggiore)} | {int(x.partenze_con_chiusura_forzata)}/13 | {pct(x.ultimo_anno_rend_pct)} |")
    a("")
    a("Le soglie e le percentuali sono state confrontate sugli stessi dati: è un'indicazione, non una regola ottimizzata.")
    a("")
    a("## Come riprodurre")
    a("")
    a("```")
    a("python scripts/soglia_rischio_fisso.py dati/ .        # 13 regole x 15 percorsi")
    a("python scripts/report_soglia_rischio_fisso.py .       # questo report")
    a("```")
    a("")
    a("File: `risultati/soglia_rischio_fisso.csv`.")
    open(f"{repo}/SOGLIA_RISCHIO_FISSO.md", "w").write("\n".join(o) + "\n")
    print("\n".join(o))


if __name__ == "__main__":
    main(sys.argv[1])
