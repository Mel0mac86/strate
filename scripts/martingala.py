"""Test della martingala sul conto da 50 EUR (broker con micro-lotti).

Martingala = aumentare la posizione dopo una perdita per recuperare con la vincita successiva.
Stesso banco di prova di anti_martingala.py: configurazione consigliata (RSI(2) + ORB, walk-forward parametri fissi)
e precedente (RSI(2) + ORB + Trend), livelli prudente/medio/aggressivo, 13 date di partenza e ultimo anno.
Le perdite e le vincite si contano separatamente per ogni strategia; i trade intraday dello stesso giorno sono
dimensionati con lo stato di inizio sessione (il risultato di uno non e' noto quando si apre l'altro).

Uso: python scripts/martingala.py <cartella_dati> <cartella_repo>
"""
import os, sys

sys.path.insert(0, os.path.dirname(__file__))
import anti_martingala as A  # noqa: E402

VARIANTI = {
    "standard": ("Standard: rischio fisso in % del conto", None),
    "classica": ("Martingala classica: raddoppia dopo ogni perdita (max 8x), torna a 1x dopo una vincita",
                 {"tipo": "streak", "su": None, "giu": 2.0, "min": 1.0, "max": 8.0}),
    "illimitata": ("Martingala senza limite: raddoppia dopo ogni perdita (limite solo dal margine), torna a 1x dopo una vincita",
                   {"tipo": "streak", "su": None, "giu": 2.0, "min": 1.0, "max": 1024.0}),
    "morbida": ("Martingala morbida: ×1,5 dopo ogni perdita (max 3x), torna a 1x dopo una vincita",
                {"tipo": "streak", "su": None, "giu": 1.5, "min": 1.0, "max": 3.0}),
    "dalembert": ("D'Alembert: +0,5x dopo ogni perdita, −0,5x dopo ogni vincita (fra 1x e 3x)",
                  {"tipo": "dalembert", "passo": 0.5, "min": 1.0, "max": 3.0}),
    "sul_conto": ("Martingala sul conto: rischio doppio quando il conto è sotto più del 20% dal suo massimo",
                  {"tipo": "freno", "freno": (0.20, 2.0)}),
}

if __name__ == "__main__":
    A.main(sys.argv[1], sys.argv[2], VARIANTI, "martingala")
