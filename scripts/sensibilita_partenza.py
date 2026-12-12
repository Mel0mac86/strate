"""Quanto conta la fortuna con 50 EUR? Le configurazioni migliori vengono ripetute partendo in 25 date diverse
(ogni mese da dic-2023 a dic-2025, sempre fino al 10/12/2026). Uso: python scripts/sensibilita_partenza.py <dati> <out>"""
import os, sys
import numpy as np
import pandas as pd
sys.path.insert(0, os.path.dirname(__file__))
import conto_50euro as C  # noqa: E402

def main(data, outdir):
    D, V = C.costruisci(data)
    base = {s: next(iter(v.values())) for s, v in V.items()}
    R = C.RISCHIO_BASE
    tutte = lambda combo, f=1.0: (lambda: [x for s in combo for x in base[s](R[s] * f)])
    tar = pd.read_json(f"{outdir}/conto_50euro_taratura_combinazioni.json", typ="series")
    CONF = {
        "RSI(2) indici - prudente": ("micro", 1, tutte(["S1"])),
        "RSI(2) indici - medio": ("micro", 2, tutte(["S1"])),
        "RSI(2) indici - aggressivo": ("micro", 4, tutte(["S1"])),
        "ORB Nasdaq - prudente": ("micro", 1, tutte(["S2"])),
        "ORB Nasdaq + take profit 1R - aggressivo": ("micro", 4, lambda: V["S2"]["ORB 30 min + take profit 1R"](R["S2"])),
        "Trend oro/argento - medio": ("micro", 2, tutte(["S3"])),
        "Tutte e 4, rischio totale uguale - medio": ("micro", 2, tutte(["S1", "S2", "S3", "S4"], tar[" + ".join(C.NOMI[s] for s in ["S1", "S2", "S3", "S4"])])),
        "Tutte e 4, rischi sommati - prudente": ("micro", 1, tutte(["S1", "S2", "S3", "S4"])),
        "Tutte e 4, rischi sommati - medio": ("micro", 2, tutte(["S1", "S2", "S3", "S4"])),
        "Tutte e 4, rischi sommati - aggressivo": ("micro", 4, tutte(["S1", "S2", "S3", "S4"])),
        "RSI(2)+ORB+Trend, rischi sommati - medio": ("micro", 2, tutte(["S1", "S2", "S3"])),
        "RSI(2)+ORB+Trend, rischi sommati - aggressivo": ("micro", 4, tutte(["S1", "S2", "S3"])),
        "RSI(2)+ORB, rischio totale uguale - aggressivo": ("micro", 4, tutte(["S1", "S2"], tar["RSI(2) indici + ORB Nasdaq"])),
        "Broker standard: RSI(2) solo S&P 500 - aggressivo": ("standard", 4, lambda: V["S1"]["RSI2 solo S&P 500"](R["S1"])),
    }
    partenze = [pd.Timestamp("2023-12-11")] + list(pd.date_range("2024-01-01", "2025-12-01", freq="MS"))
    righe = []
    for nome, (broker, mult, fn) in CONF.items():
        for p in partenze:
            C.INIZIO = p
            conto = C.Conto(D, broker, mult)
            eq = conto.esegui(fn())
            anni = (eq.index[-1] - eq.index[0]).days / 365.25
            righe.append({"configurazione": nome, "partenza": p.date(), "capitale_finale": eq.iloc[-1],
                          "rend_annuo": (eq.iloc[-1] / 50) ** (1 / anni) - 1 if eq.iloc[-1] > 0 else -1,
                          "max_dd": (eq / eq.cummax() - 1).min(), "chiusure_forzate": conto.stat["chiusure_forzate"]})
        print("ok", nome, flush=True)
    X = pd.DataFrame(righe)
    X.to_csv(f"{outdir}/sensibilita_partenza.csv", index=False)
    S = X.groupby("configurazione", sort=False).agg(
        rend_annuo_mediano=("rend_annuo", "median"), rend_annuo_peggiore=("rend_annuo", "min"),
        rend_annuo_migliore=("rend_annuo", "max"), partenze_in_perdita=("rend_annuo", lambda r: int((r < 0).sum())),
        dd_peggiore=("max_dd", "min"), conti_con_chiusura_forzata=("chiusure_forzate", lambda c: int((c > 0).sum())))
    S.to_csv(f"{outdir}/sensibilita_partenza_riassunto.csv")
    pd.set_option("display.width", 220)
    print(S.round(3).to_string())

if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2])
