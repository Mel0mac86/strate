"""Revisione semestrale: strumenti e rischi per i prossimi 6 mesi, con i valori da scrivere nell'EA (circa 20 secondi).
Stessa regola di ottimizza.seleziona (parametri fissi), usando solo i dati precedenti alla data indicata.
Prima scaricare i dati aggiornati con download_data.py.

Uso: python scripts/prossime_scelte.py <cartella_dati> <AAAA-MM-GG>"""
import os, sys
import pandas as pd

sys.path.insert(0, os.path.dirname(__file__))
import backtest as B  # noqa: E402
import ottimizza as O  # noqa: E402


def scelte(data, giorno):
    giorno = pd.Timestamp(giorno)
    L, ultimi = [], {}
    for s in B.INDICI + ["XAUUSD", "XAGUSD"]:
        d = B.carica_daily(data, s)
        ultimi[s] = d.index[-1]
        d = d[d.index >= "2020-01-01"]
        L.append(dict(fam="RSI2", sym=s, param=O.FISSI["RSI2"], tipo="daily", ret=B.simula_daily(d, s, B.sig_rsi2(d))[0]))
    for s in ("NAS100", "SPX500"):
        d = B.carica_daily(data, s)
        r = B.simula_intraday(B.trades_orb(B.carica_5m(data, s, "America/New_York"), d, "09:30", 30, "16:00"), d, s)[0]
        r = r.reindex(d.index).fillna(0)
        L.append(dict(fam="ORB", sym=s, param=O.FISSI["ORB"], tipo="orb", ret=r[r.index >= "2023-01-03"]))
    vecchi = [s for s, u in ultimi.items() if (giorno - u).days > 5]
    return O.seleziona(L, giorno, fissi=True), vecchi


if __name__ == "__main__":
    sel, vecchi = scelte(sys.argv[1], sys.argv[2])
    if vecchi:
        sys.exit(f"Dati non aggiornati a ridosso del {sys.argv[2]} per: {', '.join(vecchi)}. Scaricarli prima di scegliere.")
    for fam, inp in (("RSI2", "RischioRSI2Base"), ("ORB", "RischioORBBase")):
        if fam not in sel:
            print(f"{O.FAM[fam]}: nessuno strumento supera la soglia -> disattivare nell'EA"); continue
        n = len(sel[fam]["scelte"])
        print(f"{O.FAM[fam]}: " + ", ".join(f"{x['sym']} (Sharpe {s:.2f})" for x, s in sel[fam]["scelte"]))
        print(f"  {inp} = {B.RISK * sel[fam]['k'] / n * 100:.3f}")
    print("ScadenzaSelezione =", (pd.Timestamp(sys.argv[2]) + pd.DateOffset(months=6)).strftime("%Y.%m.%d 00:00"))
