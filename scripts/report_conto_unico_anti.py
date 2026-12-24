"""Scrive CONTO_UNICO_ANTI_MARTINGALA.md. Lo chiama conto_unico_anti.py."""
import pandas as pd


def scrivi(S, dip, repo):
    f = lambda v, d=1: f"{100 * v + 0.0:+.{d}f}%".replace(".", ",").replace("-", "−")
    pc = lambda v, d=0: f(v, d).lstrip("+")
    e = lambda v: f"{v + 0.0:.2f} €".replace(".", ",").replace("-", "−")
    s = lambda r, b: S[(S.regola == r) & (S.base == b)].iloc[0]
    forz = lambda n: " (chiusura forzata)" if n else ""
    vere = [r for r in S.regola.unique() if not r.startswith("Standard pari")]
    spinte = ["Paroli", "Progressiva", "Completa"]
    p, q = dip["2005-2023"]["RSI2"], dip["ultimi 3 anni"]["RSI2"]
    # le frasi del testo valgono solo se restano vere queste condizioni
    assert all(s(r, .01).anno_11 > 2 * s("Standard", .01).anno_11 and s(r, .01).anno_14 < s("Standard", .01).anno_14 for r in spinte)
    assert all(s(r, b).storia_mediano < s("Standard", b).storia_mediano and s(r, b).storia_forzate > s("Standard", b).storia_forzate for r in spinte for b in (.01, .03))
    assert all(s(r, .03).anno_11 < .5 * s("Standard", .03).anno_11 for r in spinte) and s("Standard", .01).storia_forzate == 0
    assert sum(s(r, .03).anno_14 > s('Standard', .03).anno_14 for r in spinte) == 3 and all(s(r, .03).anno_14_forz for r in spinte + ['Standard'])
    assert abs(p["z"]) < 1.96 and abs(q["z"]) < 1.96
    o = ["# Conto unico da 50 € con anti-martingala", "",
         "**Strategia:** RSI(2) sugli 11 CFD di [CONTO_UNICO.md](CONTO_UNICO.md). **Costi:** spread, slippage e swap inclusi, con lotti minimi, margine ESMA e chiusura forzata.", "",
         "> Non è una consulenza finanziaria: sono risultati passati di un backtest.", "", "## In breve", "",
         f"- **Nell'ultimo anno sembra funzionare:** con rischio base 1%, da {e(min(s(r, .01).anno_11 for r in spinte))} a {e(max(s(r, .01).anno_11 for r in spinte))} invece di {e(s('Standard', .01).anno_11)}. Sono però gli strumenti scelti con il senno di poi.",
         f"- **Scegliendo gli strumenti a dicembre 2025, con lo stesso 1%, peggiora:** da {e(min(s(r, .01).anno_14 for r in spinte))} a {e(max(s(r, .01).anno_14 for r in spinte))} invece di {e(s('Standard', .01).anno_14)}. Con base 3% finiscono sopra la standard (che scende a 41 €), ma tutte subiscono la chiusura forzata.",
         f"- **Negli anni passati non aggiunge nulla:** il risultato tipico è più basso e la chiusura forzata passa da 0% a {pc(min(s(r, .01).storia_forzate for r in spinte))}–{pc(max(s(r, .01).storia_forzate for r in spinte))} dei conti.", "",
         "## Regole provate", "", "| Regola | Come funziona |", "|---|---|", "| Standard | rischio sempre uguale, in % del conto |",
         "| Paroli | raddoppia dopo ogni vincita, torna a 1x dopo 3 vincite di fila o dopo una perdita |", "| Progressiva | ×1,5 dopo ogni vincita (max 3x), torna a 1x dopo una perdita |",
         "| Completa | ×1,5 dopo una vincita, ×0,5 dopo una perdita (fra 0,25x e 3x) |", "| Difensiva | dimezza dopo ogni perdita (min 0,25x), torna a 1x dopo una vincita |",
         "| Curva del conto | 1,5x se il conto è sopra la sua media di 20 giorni, 0,5x se è sotto |", "",
         "La serie di vincite è una sola per tutto il conto e conta i trade già chiusi."]
    for b in (.01, .03):
        o += ["", f"## Rischio base {pc(b)} a trade", "", "| Regola | Ultimo anno, 11 CFD (senno di poi) | Calo max | Ultimo anno, 14 CFD scelti a dicembre 2025 | Calo max | 3 anni, 11 CFD | Calo max |", "|" + "---|" * 7]
        for r in vere:
            x = s(r, b)
            o.append(f"| {r} | **{e(x.anno_11)}**{forz(x.anno_11_forz)} | {pc(x.anno_11_dd, 1)} | **{e(x.anno_14)}**{forz(x.anno_14_forz)} | {pc(x.anno_14_dd, 1)} | {e(x.tre_11)}{forz(x.tre_11_forz)} | {pc(x.tre_11_dd, 1)} |")
        o += ["", f"{s('Standard', b).storia_n:.0f} conti da 50 € di un anno, uno ogni 3 mesi dal 2005 al 2022, sugli 11 CFD:", "", "| Regola | Capitale mediano | Medio | Peggiore | Migliore | In perdita | Con chiusura forzata |", "|" + "---|" * 7]
        for r in vere:
            x = s(r, b)
            o.append(f"| {r} | **{e(x.storia_mediano)}** | {e(x.storia_medio)} | {e(x.storia_peggiore)} | {e(x.storia_migliore)} | {pc(x.storia_perdita)} | {pc(x.storia_forzate)} |")
    o += ["", "## È merito della regola o del rischio più alto?", "",
          "RSI(2) vince quasi 7 volte su 10, quindi una regola che alza il rischio dopo le vincite lo tiene alto quasi sempre. Per un confronto giusto ho alzato anche la regola standard allo stesso rischio medio (base 1%, 72 conti dal 2005 al 2022):", "",
          "| Regola | Rischio medio a trade | Capitale mediano | Standard con lo stesso rischio | Forzate | Standard, forzate |", "|" + "---|" * 6]
    for r in spinte:
        x, y = s(r, .01), s(f"Standard pari a {r}", .01)
        assert y.storia_mediano > x.storia_mediano
        o.append(f"| {r} | {pc(x.storia_rischio, 1)} | {e(x.storia_mediano)} | **{e(y.storia_mediano)}** | {pc(x.storia_forzate)} | {pc(y.storia_forzate)} |")
    d = lambda v: f"{v:.1f}%".replace(".", ",")
    o += ["", "A parità di rischio la regola standard ha un risultato tipico migliore in tutti e tre i casi.", "", "## Le vincite seguono le vincite?", "", "L'anti-martingala può aiutare solo se dopo una vincita è più probabile vincere ancora. Sui trade degli 11 CFD:", "",
          "| Periodo | Trade | Vince dopo una vincita | Vince dopo una perdita | Differenza significativa? |", "|---|---|---|---|---|"]
    for n, x in (("2005–2023", p), ("Ultimi 3 anni", q)):
        o.append(f"| {n} | {x['trade']} | {d(x['p_vince_dopo_vincita'])} | {d(x['p_vince_dopo_perdita'])} | no |")
    o += ["", "Il risultato dell'ultimo trade non dice niente sul prossimo.", "", "## Limiti", "", "- Gli 11 CFD sono scelti sapendo che hanno guadagnato nell'ultimo anno.",
          "- Con 50 € i lotti minimi cambiano quali trade si aprono, quindi un singolo risultato (soprattutto a 3 anni) è molto instabile: contano di più i 72 conti.",
          "- RSI(2) non ha stop, e un moltiplicatore alto proprio prima di un crollo è lo scenario peggiore.", "",
          "Per riprodurre: `python scripts/conto_unico_anti.py dati/ .` I numeri completi sono in `risultati/conto_unico_anti.csv`."]
    open(f"{repo}/CONTO_UNICO_ANTI_MARTINGALA.md", "w").write("\n".join(o) + "\n")
