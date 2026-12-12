"""Tabella unica delle metriche di tutte le regole di gestione del rischio (standard, freno, rischio fisso,
anti-martingala, martingala) sul conto da 50 EUR, configurazione consigliata e precedente, 3 livelli.

Le metriche del conto e dei trade sono calcolate sul periodo 11/12/2023-10/12/2026 (metriche.py); la robustezza
(13 date di partenza, ultimo anno) e' letta dai CSV di ottimizza.py, anti_martingala.py e martingala.py.
Scrive TABELLA_METRICHE.md, risultati/tabella_metriche.csv e risultati/tabella_metriche.xlsx.

Uso: python scripts/tabella_metriche.py <cartella_dati> <cartella_repo>
"""
import os, sys
import numpy as np
import pandas as pd

sys.path.insert(0, os.path.dirname(__file__))
import anti_martingala as A  # noqa: E402
import conto_50euro as C  # noqa: E402
import martingala as M  # noqa: E402
import metriche as MT  # noqa: E402
import ottimizza as O  # noqa: E402

REGOLE = {  # chiave: (famiglia, nome breve, parametri)
    "standard": ("Base", "Standard (% fissa del conto)", None),
    "freno": ("Base", "Freno: rischio dimezzato se −20% dal massimo", {"tipo": "freno", "freno": (0.20, 0.5)}),
    "fisso": ("Base", "Rischio fisso in € (no reinvestimento)", A.VARIANTI["fisso"][1]),
    "semestrale": ("Base", "Rischio in € ricalcolato ogni 6 mesi", A.VARIANTI["semestrale"][1]),
    "paroli": ("Anti-martingala", "Paroli (×2 dopo vincita, max 3 passi)", A.VARIANTI["paroli"][1]),
    "progressiva": ("Anti-martingala", "Progressiva (×1,5 dopo vincita, max 3x)", A.VARIANTI["progressiva"][1]),
    "difensiva": ("Anti-martingala", "Difensiva (×0,5 dopo perdita, min 0,25x)", A.VARIANTI["difensiva"][1]),
    "completa": ("Anti-martingala", "Completa (×1,5 / ×0,5)", A.VARIANTI["completa"][1]),
    "curva": ("Anti-martingala", "Curva del conto (1,5x / 0,5x)", A.VARIANTI["curva"][1]),
    "classica": ("Martingala", "Classica (×2 dopo perdita, max 8x)", M.VARIANTI["classica"][1]),
    "illimitata": ("Martingala", "Senza limite (×2, solo margine)", M.VARIANTI["illimitata"][1]),
    "morbida": ("Martingala", "Morbida (×1,5 dopo perdita, max 3x)", M.VARIANTI["morbida"][1]),
    "dalembert": ("Martingala", "D'Alembert (±0,5x, 1x–3x)", M.VARIANTI["dalembert"][1]),
    "sul_conto": ("Martingala", "Sul conto (×2 se −20% dal massimo)", M.VARIANTI["sul_conto"][1]),
}
LIVELLI = {"prudente": 1, "medio": 2, "aggressivo": 4}
CFG = {"consigliata": "RSI(2) + ORB, walk-forward parametri fissi (consigliata)",
       "precedente": "RSI(2) + ORB + Trend oro/argento (precedente)"}
ROB = ["Rend. annuo mediano (13 partenze)", "Partenza peggiore (rend. annuo)", "Partenze in perdita",
       "Calo max peggiore (13 partenze)", "Partenze con chiusura forzata", "Ultimo anno (dall'11/12/2025)"]


def robustezza(repo):
    """{(cfg, livello, regola): riga con le colonne partenze_* e ultimo_anno_*}"""
    out = {}
    for f in ("anti_martingala", "martingala"):
        for _, r in pd.read_csv(f"{repo}/risultati/{f}.csv").iterrows():
            out[(r.configurazione, r.rischio, r.variante)] = r
    o = pd.read_csv(f"{repo}/risultati/ottimizzazione_conto50.csv")
    for cfg, metodo, combo in (("consigliata", "walk-forward, parametri fissi", "RSI(2) + ORB"),
                               ("precedente", "nessuna ottimizzazione (config. precedente)", "RSI(2) + ORB + Trend")):
        for liv in LIVELLI:
            q = o[(o.metodo == metodo) & (o.combinazione == combo) & (o.rischio == liv) & (o.freno.str.startswith("freno"))]
            out[(cfg, liv, "freno")] = q.iloc[0]
    return out


def main(data, repo):
    D, Dd, L = O.libreria(data)
    confini = O.PERIODI + [O.FINE + pd.Timedelta(days=1)]
    sel = [(confini[i], confini[i + 1], O.seleziona(L, confini[i], fissi=True)) for i in range(len(O.PERIODI))]
    intenti = {"consigliata": O.intenti_da_selezioni(Dd, sel, ["RSI2", "ORB"])}
    _, V = C.costruisci(data)
    base = {s: next(iter(v.values())) for s, v in V.items()}
    intenti["precedente"] = [x for s in ("S1", "S2", "S3") for x in base[s](C.RISCHIO_BASE[s])]
    rob = robustezza(repo)

    righe = []
    for cfg, it in intenti.items():
        for liv, m in LIVELLI.items():
            for k, (fam, nome, par) in REGOLE.items():
                eq, conto = A.esegui(D, it, m, par)
                T = pd.DataFrame(conto.trades)
                T = T[T.motivo != "aperta a fine test"] if len(T) else T
                mc, mt = MT.metriche_conto(eq, 50.0), MT.metriche_trade(T)
                rb = rob[(cfg, liv, k)]
                assert abs(rb.capitale_finale - eq.iloc[-1]) < 0.02, (cfg, liv, k, rb.capitale_finale, eq.iloc[-1])
                righe.append({"Configurazione": cfg, "Livello": liv, "Famiglia": fam, "Regola": nome, **mc, **mt,
                              "Trade saltati (lotto minimo)": conto.stat["saltati_minimo"],
                              "Chiusure forzate ESMA": conto.stat["chiusure_forzate"],
                              "Rischio effettivo medio (x prudente)": float(np.mean(conto.rischio_eff)) * m if conto.rischio_eff else 0.0,
                              ROB[0]: rb.partenze_rend_annuo_mediano / 100, ROB[1]: rb.partenze_rend_annuo_peggiore / 100,
                              ROB[2]: int(rb.partenze_in_perdita), ROB[3]: rb.partenze_dd_peggiore / 100,
                              ROB[4]: int(rb.partenze_con_chiusura_forzata), ROB[5]: rb.ultimo_anno_rend_pct / 100})
                print("ok", cfg, liv, k, round(eq.iloc[-1], 2), flush=True)
    T = pd.DataFrame(righe)
    T.to_csv(f"{repo}/risultati/tabella_metriche.csv", index=False)
    scrivi(T, repo)


def fmt(c, v):
    if c == "Expectancy per trade (% conto)":
        return f"{v * 100:.2f}%".replace(".", ",")
    return MT.fmt(c, v)


def formato_excel(nome, pct_cols):
    return "0.00%" if nome == "Expectancy per trade (% conto)" else "0.0%" if nome in pct_cols else \
        "#,##0.00 €" if "(€)" in str(nome) else "0" if nome in INTERI else "0.00"


INTERI = ("Trade", "Max perdite consecutive", "Durata max drawdown (giorni)", "Trade saltati (lotto minimo)",
          "Chiusure forzate ESMA", ROB[2], ROB[4])


def scrivi(T, repo):
    # Excel: un foglio per configurazione e livello con tutte le metriche, piu' un foglio unico
    pct_cols = [c for c in T.columns if c not in ("Configurazione", "Livello", "Famiglia", "Regola") and
                MT.fmt(c, 0.5).endswith("%")]
    with pd.ExcelWriter(f"{repo}/risultati/tabella_metriche.xlsx", engine="openpyxl") as xw:
        T.to_excel(xw, sheet_name="tutte", index=False)
        for cfg in CFG:
            for liv in LIVELLI:
                q = T[(T.Configurazione == cfg) & (T.Livello == liv)].drop(columns=["Configurazione", "Livello"])
                q = q.set_index("Regola").T
                q.index.name = "Metrica"
                q.to_excel(xw, sheet_name=f"{cfg[:5]} {liv}")
                ws = xw.sheets[f"{cfg[:5]} {liv}"]
                for i in range(2, ws.max_row + 1):
                    f_ = formato_excel(ws.cell(i, 1).value, pct_cols)
                    for j in range(2, ws.max_column + 1):
                        ws.cell(i, j).number_format = f_
        for ws in xw.book.worksheets:
            ws.freeze_panes = "B2"
            for col in ws.columns:
                ws.column_dimensions[col[0].column_letter].width = 16 if col[0].column > 1 else 38
        ws = xw.book["tutte"]
        intest = [c.value for c in ws[1]]
        for j, nomec in enumerate(intest, start=1):
            if j <= 4:
                continue
            f_ = formato_excel(nomec, pct_cols)
            for i in range(2, ws.max_row + 1):
                ws.cell(i, j).number_format = f_

    # Markdown
    SINTESI = ["Capitale finale (€)", "Rendimento annuo composto (CAGR)", "Max drawdown", "Sharpe", "Sortino",
               "Calmar (CAGR / max DD)", "Win rate", "Profit factor", "Expectancy per trade (% conto)", "Trade",
               "Max perdite consecutive", "Rischio effettivo medio (x prudente)"] + ROB
    out = ["# Tabella delle metriche: tutte le regole di gestione del rischio", "",
           "**Conto:** 50 € iniziali, broker con micro-lotti, costi, swap, lotti minimi e margine ESMA reali. "
           "**Periodo:** dall'11/12/2023 al 10/12/2026.", "",
           "Ci sono 14 regole per decidere quanto rischiare in ogni trade: quelle di [OTTIMIZZAZIONE.md](OTTIMIZZAZIONE.md), "
           "[ANTI_MARTINGALA.md](ANTI_MARTINGALA.md) e [MARTINGALA.md](MARTINGALA.md), raccolte qui con le stesse metriche "
           "di [METRICHE.md](METRICHE.md).", "",
           "Le metriche del conto e dei trade sono calcolate sul percorso che parte l'11/12/2023. Le colonne di robustezza "
           "ripetono il test da 13 date di partenza (ogni 2 mesi da dicembre 2023 a dicembre 2025) e sull'ultimo anno.", "",
           f"Le tabelle complete, con tutte le {T.shape[1] - 4} metriche, sono in `risultati/tabella_metriche.xlsx` (un foglio per configurazione e livello) "
           "e in `risultati/tabella_metriche.csv`.", "",
           "> Non è una consulenza finanziaria: sono risultati passati di un backtest. Per martingala e anti-martingala, "
           "leggi anche il test Monte Carlo in [MARTINGALA.md](MARTINGALA.md): i buoni risultati della martingala in questo periodo "
           "dipendono da un ordine dei trade fortunato.", "",
           "**Come leggere le colonne:**",
           "- **CAGR:** rendimento annuo composto;",
           "- **Max DD:** calo massimo dal picco;",
           "- **Calmar:** CAGR diviso per il calo massimo;",
           "- **Expectancy:** guadagno medio per trade, in % del conto;",
           "- **Rischio eff.:** rischio davvero preso in media, in multipli del rischio standard del livello prudente. Tiene conto del lotto minimo e del margine;",
           "- **Mediano / Peggiore:** rendimento annuo mediano e peggiore fra le 13 date di partenza;",
           "- **In perdita / Chius. forzate:** su quante delle 13 partenze il conto chiude in perdita o subisce la chiusura forzata ESMA;",
           "- **DD peggiore:** il calo massimo peggiore fra le 13 partenze.", ""]
    corti = ["Capitale finale", "CAGR", "Max DD", "Sharpe", "Sortino", "Calmar", "Win rate", "Profit factor",
             "Expectancy", "Trade", "Perdite di fila (max)", "Rischio eff.", "Mediano", "Peggiore",
             "In perdita", "DD peggiore", "Chius. forzate", "Ultimo anno"]
    for cfg, titolo in CFG.items():
        out += [f"## {titolo}", ""]
        for liv in LIVELLI:
            q = T[(T.Configurazione == cfg) & (T.Livello == liv)]
            out += [f"### Livello {liv}", "", "| Tipo | Regola | " + " | ".join(corti) + " |",
                    "|---|---|" + "---|" * len(corti)]
            for _, r in q.iterrows():
                cel = []
                for c in SINTESI:
                    v = r[c]
                    if c in (ROB[2], ROB[4]):
                        cel.append(f"{int(v)}/13")
                    elif c == "Rischio effettivo medio (x prudente)":
                        cel.append(f"{v:.2f}x".replace(".", ","))
                    else:
                        cel.append(fmt(c, v))
                nome = f"**{r.Regola}**" if r.Regola.startswith("Standard") else r.Regola
                out.append(f"| {r.Famiglia} | {nome} | " + " | ".join(cel) + " |")
            out.append("")
    out += ["## Come riprodurre", "", "```",
            "python scripts/ottimizza.py dati/ .  &&  python scripts/anti_martingala.py dati/ .  &&  python scripts/martingala.py dati/ .",
            "python scripts/tabella_metriche.py dati/ .", "```"]
    open(f"{repo}/TABELLA_METRICHE.md", "w").write("\n".join(out) + "\n")
    print("scritto TABELLA_METRICHE.md")


if __name__ == "__main__":
    if len(sys.argv) > 3 and sys.argv[3] == "--solo-report":  # rigenera le tabelle dal CSV, senza simulare
        scrivi(pd.read_csv(f"{sys.argv[2]}/risultati/tabella_metriche.csv"), sys.argv[2])
    else:
        main(sys.argv[1], sys.argv[2])
