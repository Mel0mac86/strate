"""Scarica lo storico OANDA (prezzi CFD reali) dai dataset pubblici bunqi/OANDA_* su Hugging Face.
Uso: python scripts/download_data.py <cartella_dati>

Giornaliere: tutto lo storico (dal 2002-2003 per indici e valute). A 5 minuti: dal 2023, e per Nasdaq e S&P 500 dal 2003
(servono a verifica_storica.py). In tutto circa 900 file.
"""
import json, os, sys, time, urllib.error, urllib.request
from datetime import datetime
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
    # usati solo da rsi2_tutti.py
    "AU200": "OANDA_AU200AUD_Australia-200", "CH20": "OANDA_CH20CHF_Switzerland-20", "CHINAH": "OANDA_CHINAHHKD_China-H-Shares",
    "CN50": "OANDA_CN50USD_China-A50", "ES35": "OANDA_ESPIXEUR_Spain-35", "EU50": "OANDA_EU50EUR_Europe-50",
    "FR40": "OANDA_FR40EUR_France-40", "HK33": "OANDA_HK33HKD_Hong-Kong-33", "NL25": "OANDA_NL25EUR_Netherlands-25",
    "SG30": "OANDA_SG30SGD_Singapore-30", "US2000": "OANDA_US2000USD_US-Russ-2000", "XPTUSD": "OANDA_XPTUSD_Platinum",
    "JP225Y": "OANDA_JP225YJPY_Japan-225-JPY", "XPDUSD": "OANDA_XPDUSD_Palladium", "XCUUSD": "OANDA_XCUUSD_Copper", "ETHUSD": "OANDA_ETHUSD_Ether",
    "LTCUSD": "OANDA_LTCUSD_Litecoin", "BCHUSD": "OANDA_BCHUSD_Bitcoin-Cash",
    "EURAUD": "OANDA_EURAUD_EURAUD", "EURCHF": "OANDA_EURCHF_EURCHF", "EURHKD": "OANDA_EURHKD_EURHKD", "EURSGD": "OANDA_EURSGD_EURSGD",
}
INTRADAY = ["SPX500", "NAS100", "US30", "DE30", "JP225", "XAUUSD", "EURUSD", "GBPUSD",
            # usati solo da test_ea/prepara_trend.py
            "HK33", "NL25", "EU50", "ES35", "US2000", "CHINAH", "XCUUSD", "JP225Y"]
INTRADAY_STORICO = ["SPX500", "NAS100"]
BASE = "https://huggingface.co"


def leggi(url, tentativi=6):
    """Scarica un URL riprovando se il server chiede di rallentare (429) o la connessione cade."""
    for i in range(tentativi):
        try:
            with urllib.request.urlopen(url, timeout=60) as r:
                return r.read()
        except urllib.error.HTTPError as e:
            if e.code not in (429, 500, 502, 503, 504) or i == tentativi - 1:
                raise
            attesa = e.headers.get("Retry-After") or ""
            time.sleep(min(int(attesa) if attesa.isdigit() else 5 * 2 ** i, 120))
        except (urllib.error.URLError, TimeoutError):
            if i == tentativi - 1:
                raise
            time.sleep(5 * 2 ** i)


def tree(repo, path):
    return [e["path"] for e in json.loads(leggi(f"{BASE}/api/datasets/bunqi/{repo}/tree/main/{path}"))
            if e["path"].endswith(".parquet")]


def get(repo, path, out):
    dst = os.path.join(out, repo, path)
    # un file si riscarica se e' stato preso prima della fine del periodo che copre (mese o decennio in corso)
    fine = datetime.strptime(path.split("_to_")[1][:10], "%Y-%m-%d").timestamp() + 86400
    if os.path.exists(dst) and os.path.getmtime(dst) > fine:
        return
    os.makedirs(os.path.dirname(dst), exist_ok=True)
    # si scrive in un file temporaneo: se la connessione cade non resta un parquet a meta'
    dati = leggi(f"{BASE}/datasets/bunqi/{repo}/resolve/main/{path}")
    with open(dst + ".tmp", "wb") as f:
        f.write(dati)
    os.replace(dst + ".tmp", dst)

def main(out):
    jobs = []
    for sym, repo in REPOS.items():
        jobs += [(repo, p) for p in tree(repo, "D")]
        if sym in INTRADAY:
            dal = "2003" if sym in INTRADAY_STORICO else "2023"
            jobs += [(repo, p) for p in tree(repo, "5") if p.split("_5_")[1][:4] >= dal]
    with ThreadPoolExecutor(8) as ex:
        list(ex.map(lambda j: get(*j, out), jobs))
    print(f"{len(jobs)} file pronti in {out}")

if __name__ == "__main__":
    main(sys.argv[1])
