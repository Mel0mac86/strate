"""Costi reali dei CFD usati nel backtest.

Spread e slippage: valori tipici di un conto retail standard (senza commissioni)
presso broker regolamentati UE (IG, OANDA, Pepperstone, IC Markets...), in unita' di prezzo.
COSTO_LATO = meta' spread + slippage medio, pagato sia in entrata sia in uscita.

Finanziamento overnight (swap): formula usata da IG e dalla maggior parte dei broker CFD:
  indici / materie prime:  long paga (tasso benchmark + 3%) / 365 per notte,
                           short riceve (tasso benchmark - 3%) / 365 (se negativo paga)
  forex:                   differenziale dei tassi delle due valute - 1% di markup
  crypto:                  long paga 18% annuo, short paga 13% annuo (tariffe tipiche CFD crypto)
Il venerdi' vale 3 notti (si conta la distanza in giorni di calendario fra le barre).
"""
import pandas as pd

# meta' spread + slippage, per lato, in punti di prezzo
COSTO_LATO = {
    "SPX500": 0.40,   # spread 0.5 pt
    "NAS100": 1.10,   # spread 1.5 pt
    "US30": 1.80,     # spread 2.5 pt
    "DE30": 0.90,     # spread 1.2 pt
    "UK100": 0.75,    # spread 1.0 pt
    "JP225": 6.0,     # spread 8 pt
    "XAUUSD": 0.30,   # spread 0.40 $
    "XAGUSD": 0.020,  # spread 0.025 $
    "WTICO": 0.030,   # spread 0.04 $
    "EURUSD": 0.00008,  # spread 1.0 pip
    "GBPUSD": 0.00011,  # spread 1.4 pip
    "USDJPY": 0.011,    # spread 1.4 pip
    "AUDUSD": 0.00008,  # spread 1.0 pip
}
COSTO_LATO_PCT = {"BTCUSD": 0.0006}  # spread ~0.10% del prezzo

VALUTA = {
    "SPX500": "USD", "NAS100": "USD", "US30": "USD", "JP225": "USD",
    "DE30": "EUR", "UK100": "GBP",
    "XAUUSD": "USD", "XAGUSD": "USD", "WTICO": "USD", "BTCUSD": "CRYPTO",
}
FX = {"EURUSD": ("EUR", "USD"), "GBPUSD": ("GBP", "USD"),
      "USDJPY": ("USD", "JPY"), "AUDUSD": ("AUD", "USD")}

# tassi ufficiali (decisioni delle banche centrali), % annuo, valido dalla data indicata
_TASSI = {
    "USD": [("2020-01-01", 1.55), ("2020-03-16", 0.08), ("2022-03-17", 0.33), ("2022-05-05", 0.83),
            ("2022-06-16", 1.58), ("2022-07-28", 2.33), ("2022-09-22", 3.08), ("2022-11-03", 3.83),
            ("2022-12-15", 4.33), ("2023-02-02", 4.58), ("2023-03-23", 4.83), ("2023-05-04", 5.08),
            ("2023-07-27", 5.33), ("2024-09-19", 4.83), ("2024-11-08", 4.58), ("2024-12-19", 4.33),
            ("2025-09-18", 4.08), ("2025-10-30", 3.83), ("2025-12-11", 3.58),
            # 2026: due rialzi; il secondo il 9/12/2026 porta il range a 4.00-4.25%
            ("2026-07-30", 3.83), ("2026-12-10", 4.08)],
    "EUR": [("2020-01-01", -0.50), ("2022-07-27", 0.00), ("2022-09-14", 0.75), ("2022-11-02", 1.50),
            ("2022-12-21", 2.00), ("2023-02-08", 2.50), ("2023-03-22", 3.00), ("2023-05-10", 3.25),
            ("2023-06-21", 3.50), ("2023-08-02", 3.75), ("2023-09-20", 4.00), ("2024-06-12", 3.75),
            ("2024-09-18", 3.50), ("2024-10-23", 3.25), ("2024-12-18", 3.00), ("2025-02-05", 2.75),
            ("2025-03-12", 2.50), ("2025-04-23", 2.25), ("2025-06-11", 2.00),
            ("2026-07-29", 2.25), ("2026-09-16", 2.50)],
    "GBP": [("2020-01-01", 0.75), ("2020-03-19", 0.10), ("2021-12-16", 0.25), ("2022-05-05", 1.00),
            ("2022-08-04", 1.75), ("2022-11-03", 3.00), ("2023-02-02", 4.00), ("2023-05-11", 4.50),
            ("2023-08-03", 5.25), ("2024-08-01", 5.00), ("2024-11-07", 4.75), ("2025-02-06", 4.50),
            ("2025-05-08", 4.25), ("2025-08-07", 4.00), ("2025-12-18", 3.75)],
    "JPY": [("2020-01-01", -0.10), ("2024-03-19", 0.10), ("2024-07-31", 0.25), ("2025-01-24", 0.50),
            ("2025-12-19", 0.75)],
    "AUD": [("2020-01-01", 0.75), ("2020-03-19", 0.25), ("2020-11-03", 0.10), ("2022-05-03", 0.35),
            ("2022-06-07", 0.85), ("2022-07-05", 1.35), ("2022-08-02", 1.85), ("2022-09-06", 2.35),
            ("2022-10-04", 2.60), ("2022-11-01", 2.85), ("2022-12-06", 3.10), ("2023-02-07", 3.35),
            ("2023-03-07", 3.60), ("2023-05-02", 3.85), ("2023-06-06", 4.10), ("2023-11-07", 4.35),
            ("2025-02-18", 4.10), ("2025-05-20", 3.85), ("2025-08-12", 3.60)],
}
MARKUP_INDICI = 3.0
MARKUP_FX = 1.0
CRYPTO_LONG, CRYPTO_SHORT = 18.0, 13.0


def serie_tassi(ccy, date_index):
    s = pd.Series({pd.Timestamp(d): v for d, v in _TASSI[ccy]}).sort_index()
    return s.reindex(s.index.union(date_index)).ffill().reindex(date_index)


def finanziamento_annuo(sym, date_index):
    """Ritorna (costo_long, costo_short) annuo in % del nozionale, >0 = pagato dal trader."""
    if sym in FX:
        base, quote = FX[sym]
        rb, rq = serie_tassi(base, date_index), serie_tassi(quote, date_index)
        return (rq - rb + MARKUP_FX), (rb - rq + MARKUP_FX)
    ccy = VALUTA[sym]
    if ccy == "CRYPTO":
        idx = date_index
        return pd.Series(CRYPTO_LONG, idx), pd.Series(CRYPTO_SHORT, idx)
    r = serie_tassi(ccy, date_index)
    return (r + MARKUP_INDICI), (MARKUP_INDICI - r)


def costo_lato(sym, prezzo):
    if sym in COSTO_LATO_PCT:
        return COSTO_LATO_PCT[sym] * prezzo
    return COSTO_LATO[sym]
