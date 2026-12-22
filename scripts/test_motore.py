"""Test veloci del motore su dati sintetici (nessun download). Uso: python scripts/test_motore.py"""
import os, sys
import numpy as np
import pandas as pd

sys.path.insert(0, os.path.dirname(__file__))
import backtest as B  # noqa: E402
import doppia_posizione as DP  # noqa: E402

G = "2025-03-04"


def sessione(barre, fine="15:55"):
    """Range 9:30-10:00 fra 99 e 101, poi le barre indicate, poi prezzo fermo sull'ultima chiusura."""
    idx = pd.date_range(f"{G} 09:30", f"{G} {fine}", freq="5min", tz="America/New_York")
    r = [(100, 101, 99, 100)] * 6 + list(barre)
    r += [(r[-1][3],) * 4] * (len(idx) - len(r))
    return pd.DataFrame(r, index=idx, columns=["open", "high", "low", "close"], dtype=float)


def orb(barre, **k):
    return B.trades_orb(sessione(barre, **k), None, "09:30", 30, "16:00")


def test_rottura_long():
    (t,) = orb([(100, 102, 100, 101.5)])
    assert t[1:5] == (1, 101, False, 101.5)


def test_stop():
    (t,) = orb([(100, 102, 100, 101), (101, 101, 98, 98)])
    assert t[1:5] == (1, 101, True, 99)


def test_gap_oltre_lo_stop():
    (t,) = orb([(100, 102, 100, 101), (97, 98, 96, 97)])
    assert t[1:5] == (1, 101, True, 97)


def test_barra_ambigua_e_una_perdita():
    (t,) = orb([(100, 102, 98, 100)])
    g, dirn, ent, stop, usc, _, dist, _ = t
    assert stop and dirn * (usc - ent) == -dist == -2


def test_barra_ambigua_doppia_posizione():
    s = DP.sessioni(sessione([(100, 102, 98, 100)]))[pd.Timestamp(G)]
    for regola, par in ((None, {}), ("copia", {}), ("tp", {"r": 1.0}), ("media", {"r": .5}), ("piramide", {"r": .5})):
        g1, g2 = DP.gambe_orb(s, regola, par)
        assert g1[:2] == (101, 99) and (g2 is None or g2[1] == 99)


def test_seduta_corta_saltata():
    assert orb([(100, 102, 100, 101)], fine="12:55") == []


def test_daily_nessuno_sguardo_al_futuro():
    n = 60
    d = pd.DataFrame({"open": 100.0, "high": 101.0, "low": 99.0, "close": 100.0, "atr": 2.0}, index=pd.bdate_range("2025-01-01", periods=n))
    d.iloc[30, 0:4] = [100, 111, 99, 110]      # il balzo avviene nel giorno 30
    d.iloc[31:, 0:4] = [110, 111, 109, 110]
    sig = pd.Series(0, d.index); sig.iloc[30:] = 1  # segnale sulla chiusura del giorno 30: il balzo non va incassato
    r = B.simula_daily(d, "SPX500", sig)[0]
    assert (r.iloc[:31] == 0).all() and r.sum() < 0


def test_rsi():
    c = pd.Series(np.r_[np.linspace(100, 110, 20), 100.0])
    x = B.rsi(c, 2)
    assert x.iloc[-1] < 10 < 90 < x.iloc[-2]


if __name__ == "__main__":
    prove = [(n, f) for n, f in list(globals().items()) if n.startswith("test_")]
    for n, f in prove:
        f(); print("ok", n)
    print(f"{len(prove)} test superati")
