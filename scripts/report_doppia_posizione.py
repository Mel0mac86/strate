"""Scrive DOPPIA_POSIZIONE.md dai risultati di doppia_posizione.py (e di massimizza_cagr.py per il confronto).

Uso: python scripts/report_doppia_posizione.py <cartella_repo>
"""
import os, sys
import pandas as pd

sys.path.insert(0, os.path.dirname(__file__))
from report_ottimizzazione import eur, pct  # noqa: E402
from report_anti_martingala import num  # noqa: E402


def riga(R, nome):
    q = R[R.variante == nome]
    assert len(q) == 1, nome
    return q.iloc[0]


INTEST = ("| Variante | Rischio previsto per segnale | Rischio effettivo per segnale | Capitale finale | CAGR | Calo max "
          "| CAGR mediano (13 partenze) | Partenza peggiore | Partenze in perdita | Calo max peggiore "
          "| Partenze con chiusura forzata | Ultimo anno |")
SEP = "|---|---|---|---|---|---|---|---|---|---|---|---|"


def cella(r, grassetto=False):
    n = f"**{r.variante}**" if grassetto else r.variante
    return (f"| {n} | {r.rischio_max_per_segnale} | {num(r.rischio_effettivo_per_segnale)}x | {eur(r.capitale_finale)} "
            f"| {pct(r.rend_annuo_pct)} | {pct(r.max_dd_pct)} | {pct(r.partenze_rend_annuo_mediano)} "
            f"| {pct(r.partenze_rend_annuo_peggiore)} | {int(r.partenze_in_perdita)}/13 | {pct(r.partenze_dd_peggiore)} "
            f"| {int(r.partenze_con_chiusura_forzata)}/13 | {pct(r.ultimo_anno_rend_pct)} |")


def main(repo):
    R = pd.read_csv(f"{repo}/risultati/doppia_posizione.csv")
    M = pd.read_csv(f"{repo}/risultati/massimizza_cagr.csv")
    st = riga(R, "1 posizione da 4x (standard)")
    d4, d3, d2 = (riga(R, f"2 × {m}x") for m in (4, 3, 2))
    orb2 = riga(R, "2 × 4x solo sull'ORB")
    rsi2 = riga(R, "2 × 4x solo su RSI(2)")
    tp1, tp2 = riga(R, "2 × 2x, la 2ª chiude a +0,5 ATR / +1R"), riga(R, "2 × 2x, la 2ª chiude a +1 ATR / +2R")
    tp4, tpp = riga(R, "2 × 4x, la 2ª chiude a +0,5 ATR / +1R"), riga(R, "2 × 4x, la 2ª chiude a +0,5 ATR / +1R, poi stop a pareggio (ORB)")
    pi4, pip, pi2 = (riga(R, "4x + 2ª da 4x se in guadagno (ORB a +0,5R)"),
                     riga(R, "4x + 2ª da 4x se in guadagno (ORB a +1R, stop a pareggio)"),
                     riga(R, "2x + 2ª da 2x se in guadagno (ORB a +0,5R)"))
    me4, me2 = riga(R, "4x + 2ª da 4x se in perdita (ORB a −0,5R)"), riga(R, "2x + 2ª da 2x se in perdita (ORB a −0,5R)")
    s8, s5, s6 = (riga(M, f"Standard {m}x") for m in (8, 5, 6))
    # le affermazioni del testo devono valere sui dati
    assert d2.rischio_effettivo_per_segnale > st.rischio_effettivo_per_segnale
    assert d2.partenze_rend_annuo_peggiore < st.partenze_rend_annuo_peggiore
    assert abs(tpp.orb_r_medio_per_segnale - tp4.orb_r_medio_per_segnale) < 0.01 and pip.orb_r_medio_per_segnale < pi4.orb_r_medio_per_segnale
    assert max(tp1.orb_r_medio_per_segnale, tp2.orb_r_medio_per_segnale) < st.orb_r_medio_per_segnale
    assert max(tp1.rsi2_atr_medio_per_segnale, tp2.rsi2_atr_medio_per_segnale) < st.rsi2_atr_medio_per_segnale
    assert pi2.partenze_dd_peggiore == R.partenze_dd_peggiore.max()
    robuste = R[(R.partenze_in_perdita == 0) & (R.partenze_con_chiusura_forzata == 0)]
    assert list(robuste.index) == [st.name]

    o = []
    a = o.append
    a("# Aprire ogni operazione due volte")
    a("")
    a("**Configurazione:** quella del CAGR massimo di [MASSIMIZZA_CAGR.md](MASSIMIZZA_CAGR.md): RSI(2) + ORB con walk-forward e parametri fissi, rischio standard 4x il livello prudente. **Conto:** 50 € iniziali, micro-lotti, costi, swap, lotti minimi, margine ESMA e chiusura forzata reali. **Periodo:** dall'11/12/2023 al 10/12/2026, più 13 date di partenza (ogni 2 mesi da dicembre 2023 a dicembre 2025) e l'ultimo anno.")
    a("")
    a("> Non è una consulenza finanziaria: sono risultati passati di un backtest. Con rischi così alti il conto può perdere quasi tutto.")
    a("")
    a("Ogni volta che una strategia dà un segnale si aprono **due posizioni** invece di una. Ho provato quattro modi di farlo:")
    a("")
    a("- **A. Due posizioni uguali:** stessa entrata e stessa uscita. Due da 4x raddoppiano il rischio; due da 2x lo dividono in due pezzi.")
    a("- **B. Uscita divisa:** la seconda posizione incassa prima con un take profit, la prima segue la regola normale.")
    a("- **C. Piramide:** la seconda si apre solo se il trade va in guadagno.")
    a("- **D. Media:** la seconda si apre solo se il trade va in perdita, a un prezzo migliore.")
    a("")
    a("Unità di misura: per l'ORB **R** è la distanza fra ingresso e stop; per RSI(2) **ATR** è l'escursione media giornaliera dello strumento. Il **rischio effettivo per segnale** è il rischio davvero preso da tutte le posizioni del segnale, in multipli del livello prudente. Tiene conto del lotto minimo e del margine.")
    a("")
    a("## In breve")
    a("")
    a(f"1. **Nessuna variante batte la posizione singola da 4x.** È l'unica che resta in guadagno da tutte le 13 date di partenza senza chiusure forzate (CAGR mediano {pct(st.partenze_rend_annuo_mediano)}). Le varianti con un CAGR più alto lo ottengono rischiando di più, e hanno partenze in perdita.")
    a(f"2. **Due posizioni uguali da 4x vogliono dire rischiare 8x.** CAGR mediano {pct(d4.partenze_rend_annuo_mediano)}, chiusura forzata ESMA in {int(d4.partenze_con_chiusura_forzata)} partenze su 13, partenza peggiore {pct(d4.partenze_rend_annuo_peggiore)} l'anno. È simile allo standard 8x di [MASSIMIZZA_CAGR.md](MASSIMIZZA_CAGR.md) (CAGR mediano {pct(s8.partenze_rend_annuo_mediano)}, chiusura forzata in {int(s8.partenze_con_chiusura_forzata)} partenze su 13): rischiare di più non fa crescere il conto.")
    a(f"3. **Dividere i 4x in due posizioni da 2x sembra rendere di più, ma è un effetto del lotto minimo.** Dal 2023 fa {eur(d2.capitale_finale)} invece di {eur(st.capitale_finale)}. Ogni posizione piccola viene arrotondata al lotto minimo più spesso ({pct(d2.posizioni_al_lotto_minimo_pct, False)} delle posizioni contro {pct(st.posizioni_al_lotto_minimo_pct, False)}), quindi il rischio effettivo sale da {num(st.rischio_effettivo_per_segnale)}x a {num(d2.rischio_effettivo_per_segnale)}x. Il prezzo: la partenza peggiore passa da {pct(st.partenze_rend_annuo_peggiore)} a {pct(d2.partenze_rend_annuo_peggiore)} l'anno e compaiono {int(d2.partenze_con_chiusura_forzata)} partenze con chiusura forzata.")
    a(f"4. **Il CAGR più alto sul percorso dal 2023 è di due posizioni da 3x:** {pct(d3.rend_annuo_pct)} ({eur(d3.capitale_finale)}), CAGR mediano {pct(d3.partenze_rend_annuo_mediano)}. Ma il rischio effettivo è {num(d3.rischio_effettivo_per_segnale)}x, la partenza peggiore fa {pct(d3.partenze_rend_annuo_peggiore)} l'anno e il calo peggiore è {pct(d3.partenze_dd_peggiore)}. È come lo standard 5–6x: a volte va meglio, a volte molto peggio.")
    a(f"5. **Il take profit sulla seconda posizione toglie guadagno.** Il guadagno medio per segnale scende per l'ORB da {num(st.orb_r_medio_per_segnale, 3)} R a {num(tp1.orb_r_medio_per_segnale, 3)} R e per RSI(2) da {num(st.rsi2_atr_medio_per_segnale, 3)} ATR a {num(tp1.rsi2_atr_medio_per_segnale, 3)}–{num(tp2.rsi2_atr_medio_per_segnale, 3)} ATR. Il take profit taglia proprio i trade migliori, quelli che portano gran parte del guadagno.")
    a(f"6. **La piramide con 2x + 2x ha il calo peggiore più piccolo**, ma cresce poco. Partenza peggiore {pct(pi2.partenze_rend_annuo_peggiore)}, calo peggiore {pct(pi2.partenze_dd_peggiore)} (contro {pct(st.partenze_dd_peggiore)}), nessuna chiusura forzata. Il CAGR mediano però è solo {pct(pi2.partenze_rend_annuo_mediano)}.")
    a(f"7. **A 8x il risultato è una lotteria.** Con 2 × 4x e take profit, spostare o no lo stop a pareggio lascia quasi uguale il guadagno medio dell'ORB ({num(tp4.orb_r_medio_per_segnale, 3)} R contro {num(tpp.orb_r_medio_per_segnale, 3)} R). Eppure dal 2023 una versione finisce a {eur(tp4.capitale_finale)} e l'altra a {eur(tpp.capitale_finale)}: a quel rischio basta una sequenza diversa di trade per far scattare la chiusura forzata. Anche la media al ribasso con 4x + 4x ha chiusure forzate in {int(me4.partenze_con_chiusura_forzata)} partenze su 13.")
    a("")
    a("## 1. Risultati sul conto da 50 €")
    a("")
    for g in R.gruppo.unique():
        a(f"### {g}")
        a("")
        a(INTEST)
        a(SEP)
        for _, r in R[R.gruppo == g].iterrows():
            a(cella(r, r.name == st.name))
        a("")
    a(f"Per confronto, da [MASSIMIZZA_CAGR.md](MASSIMIZZA_CAGR.md) con una sola posizione: standard 5x CAGR mediano {pct(s5.partenze_rend_annuo_mediano)} e partenza peggiore {pct(s5.partenze_rend_annuo_peggiore)}; 6x {pct(s6.partenze_rend_annuo_mediano)} e {pct(s6.partenze_rend_annuo_peggiore)}; 8x {pct(s8.partenze_rend_annuo_mediano)} e {pct(s8.partenze_rend_annuo_peggiore)}.")
    a("")
    a(f"Raddoppiare solo l'ORB regge meglio che raddoppiare tutto: nessuna chiusura forzata, ma CAGR mediano {pct(orb2.partenze_rend_annuo_mediano)}, sotto lo standard. Raddoppiare RSI(2) invece fa saltare il conto ({int(rsi2.partenze_con_chiusura_forzata)} partenze su 13 con chiusura forzata). RSI(2) apre su più indici insieme e nei giorni di crollo il margine non basta, come già visto in [MASSIMIZZA_CAGR.md](MASSIMIZZA_CAGR.md).")
    a("")
    a("## 2. Il vantaggio di ogni struttura, prima dei costi")
    a("")
    a("Questa tabella non dipende dal conto da 50 €: somma il risultato di tutte le posizioni di ogni segnale, pesate per la loro dimensione, in multipli del rischio di una posizione standard. Così si vede se la seconda posizione aggiunge davvero vantaggio o solo rischio.")
    a("")
    a("| Variante | Seconde posizioni aperte | ORB: guadagno medio per segnale | RSI(2): guadagno medio per segnale | Posizioni arrotondate al lotto minimo |")
    a("|---|---|---|---|---|")
    for _, r in R.iterrows():
        a(f"| {r.variante} | {int(r.seconde_posizioni)} su {int(r.segnali)} | {num(r.orb_r_medio_per_segnale, 3)} R | {num(r.rsi2_atr_medio_per_segnale, 3)} ATR | {pct(r.posizioni_al_lotto_minimo_pct, False)} |")
    a("")
    a("Come leggerla:")
    a("")
    a(f"- **Due posizioni uguali** raddoppiano esattamente guadagno e rischio: il vantaggio per unità di rischio non cambia.")
    a(f"- **Uscita divisa:** a parità di rischio (2 × 2x) il guadagno medio scende sotto quello della posizione singola, per entrambe le strategie.")
    a(f"- **Piramide e media:** la seconda posizione si apre solo in circa {int(round(pi2.seconde_posizioni / pi2.segnali * 100))}% e {int(round(me2.seconde_posizioni / me2.segnali * 100))}% dei segnali, quindi in media si rischia meno di 4x. Con 2x + 2x il guadagno per segnale resta sotto quello della posizione singola da 4x (ORB {num(pi2.orb_r_medio_per_segnale, 3)} e {num(me2.orb_r_medio_per_segnale, 3)} R contro {num(st.orb_r_medio_per_segnale, 3)} R).")
    a("")
    a("## 3. Cosa usare")
    a("")
    a("| Obiettivo | Regola | Perché |")
    a("|---|---|---|")
    a(f"| CAGR massimo con rischio controllato | **Una posizione da 4x** | CAGR mediano {pct(st.partenze_rend_annuo_mediano)}, nessuna partenza in perdita né chiusura forzata. |")
    a(f"| Se si vogliono comunque due posizioni | 2 × 2x (stesso rischio previsto) | Stesso segnale e stessa uscita; rende di più solo perché il lotto minimo alza il rischio a {num(d2.rischio_effettivo_per_segnale)}x, con partenza peggiore {pct(d2.partenze_rend_annuo_peggiore)}. |")
    a(f"| Meno cali | Piramide 2x + 2x | Calo peggiore {pct(pi2.partenze_dd_peggiore)} e nessuna chiusura forzata, ma CAGR mediano solo {pct(pi2.partenze_rend_annuo_mediano)}. |")
    a("| Da evitare | 2 × 4x, raddoppio di RSI(2), media al ribasso, stop a pareggio | Più rischio senza più crescita, e chiusure forzate frequenti. |")
    a("")
    a("**Ipotesi del test.** Le barre a 5 minuti dell'ORB non dicono l'ordine dei prezzi dentro la barra. Se nella stessa barra sono toccati sia lo stop sia un altro livello, il test assume il caso peggiore: la seconda posizione si apre e poi lo stop scatta. Il take profit di RSI(2) usa il massimo del giorno, con chiusura al livello o all'apertura se c'è un gap oltre il livello. Le varianti sono state scelte guardando questi stessi dati: nel futuro conviene aspettarsi risultati più bassi.")
    a("")
    a("## Come riprodurre")
    a("")
    a("```")
    a("python scripts/doppia_posizione.py dati/ .        # 15 varianti x 15 percorsi")
    a("python scripts/report_doppia_posizione.py .       # questo report")
    a("```")
    a("")
    a("File: `risultati/doppia_posizione.csv`.")
    open(f"{repo}/DOPPIA_POSIZIONE.md", "w").write("\n".join(o) + "\n")
    print("\n".join(o))


if __name__ == "__main__":
    main(sys.argv[1])
