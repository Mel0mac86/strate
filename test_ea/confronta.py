"""Confronta i trade dell'EA (emulatore) con quelli del backtest Python, a parita' di strumenti e rischi fissi.
Uso: python test_ea/confronta.py <cartella_dati> <cartella_repo> <cartella_lavoro> [scenario]"""
import sys
import pandas as pd
data, repo, out = sys.argv[1:4]
scen = sys.argv[4] if len(sys.argv) > 4 else "base"
sys.path.insert(0, f"{repo}/scripts")
import backtest as B, conto_50euro as C
RSI, ORB = ["DE30", "JP225", "NAS100", "SPX500", "US30"], ["NAS100"] + (["SPX500"] if scen == "orb2" else [])
D = {s: B.carica_daily(data, s) for s in RSI + ["EURUSD", "GBPUSD", "USDJPY"]}
it = []
for s in RSI:
    d = D[s][D[s].index >= "2020-01-01"]
    it += C.intenti_daily("RSI2", s, d, B.sig_rsi2(d), 0.00905)
for s in ORB:
    it += C.intenti_orb("ORB", s, B.trades_orb(B.carica_5m(data, s, "America/New_York"), D[s], "09:30", 30, "16:00"), 0.00784)
P = pd.DataFrame(it).drop(columns="tipo")
P["d_out"] = pd.to_datetime(P.d_out).dt.normalize()
E = pd.read_csv(f"{out}/trade_{scen}.csv")
for c in ("apertura", "chiusura"):
    E[c + "_d"] = pd.to_datetime(E[c], unit="s").dt.normalize()
errori = 0
for st in ("RSI2", "ORB"):
    p, e = P[P.strat == st], E[E.strat == st]
    m = p.merge(e, left_on=["sym", "d_in"], right_on=["sym", "apertura_d"], how="outer", indicator=True)
    both = m[m._merge == "both"]
    aperti = both.aperto == 1
    dif_dir = (both.dir != both.tipo).sum()
    fine = (~aperti) & (both.d_out != both.chiusura_d)
    dx = ((both.px_in - both.prezzo).abs() / both.px_in * 1e4)
    dy = ((both.px_out - both.prezzo_chiusura).abs() / both.px_out * 1e4)[~aperti]
    dop = e.duplicated(["sym", "apertura_d"]).sum()
    print(f"{scen:9s} {st}: Python {len(p)}, EA {len(e)}, in comune {len(both)}, solo Python {(m._merge == 'left_only').sum()}, solo EA "
          f"{(m._merge == 'right_only').sum()}, doppi {dop}; direzione diversa {dif_dir}, giorno di uscita diverso {fine.sum()}, "
          f"prezzo entrata/uscita diverso (>0,5 bp) {(dx > .5).sum()}/{(dy > .5).sum()}, max {dx.max():.1f}/{dy.max():.1f} bp")
    if scen == "base" and "-v" in sys.argv:
        print(m[m._merge != "both"][["sym", "d_in", "apertura_d", "dir", "tipo", "_merge"]].to_string())
        print(both[(both.dir != both.tipo) | fine | (dx > .5) | (dy.reindex(both.index) > .5)][["sym", "d_in", "d_out", "chiusura_d", "dir", "tipo", "px_in", "prezzo", "px_out", "prezzo_chiusura"]].head(40).to_string())
    # posizioni ORB rimaste aperte oltre la giornata
    if st == "ORB":
        print("          posizioni ORB tenute oltre la giornata:", int((e.apertura_d != e.chiusura_d).sum()), "| chiuse dopo le 16:00 NY:",
              int(((e.chiusura % 86400) >= 23 * 3600).sum()))
