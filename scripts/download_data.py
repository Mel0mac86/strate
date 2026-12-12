"""Scarica lo storico OANDA (prezzi CFD reali) dai dataset pubblici bunqi/OANDA_* su Hugging Face.
Uso: python scripts/download_data.py <cartella_dati>
"""
import json, os, sys, urllib.request
from concurrent.futures import ThreadPoolExecutor

REPOS = {
    "XAUUSD": "OANDA_XAUUSD_Gold", "XAGUSD": "OANDA_XAGUSD_Silver",
    "WTICO": "OANDA_WTICOUSD_West-Texas-Oil",
    "SPX500": "OANDA_SPX500USD_US-SPX-500", "NAS100": "OANDA_NAS100USD_US-Nas-100",
    "US30": "OANDA_US30USD_US-Wall-St-30", "DE30": "OANDA_DE30EUR_Germany-30",
    "UK100": "OANDA_UK100GBP_UK-100", "JP225": "OANDA_JP225USD_Japan-225",
    "EURUSD": "OANDA_EURUSD_EURUSD", "GBPUSD": "OANDA_GBPUSD_GBPUSD",
    "USDJPY": "OANDA_USDJPY_USDJPY", "AUDUSD": "OANDA_AUDUSD_AUDUSD",
    "BTCUSD": "OANDA_BTCUSD_Bitcoin",
}
INTRADAY = ["SPX500", "NAS100", "US30", "DE30", "XAUUSD", "EURUSD", "GBPUSD"]
BASE = "https://huggingface.co"

def tree(repo, path):
    with urllib.request.urlopen(f"{BASE}/api/datasets/bunqi/{repo}/tree/main/{path}") as r:
        return [e["path"] for e in json.load(r) if e["path"].endswith(".parquet")]

def get(repo, path, out):
    dst = os.path.join(out, repo, path)
    if os.path.exists(dst):
        return
    os.makedirs(os.path.dirname(dst), exist_ok=True)
    urllib.request.urlretrieve(f"{BASE}/datasets/bunqi/{repo}/resolve/main/{path}", dst)

def main(out):
    jobs = []
    for sym, repo in REPOS.items():
        jobs += [(repo, p) for p in tree(repo, "D") if "2020-01-01" in p or "2010-01-01" in p]
        if sym in INTRADAY:
            jobs += [(repo, p) for p in tree(repo, "5") if p.split("_5_")[1][:4] in ("2023", "2024", "2025", "2026")]
    with ThreadPoolExecutor(8) as ex:
        list(ex.map(lambda j: get(*j, out), jobs))
    print(f"{len(jobs)} file pronti in {out}")

if __name__ == "__main__":
    main(sys.argv[1])
