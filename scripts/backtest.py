"""Backtest di strategie CFD su prezzi OANDA reali con costi reali (spread, slippage, swap).

Uso: python scripts/backtest.py <cartella_dati> <cartella_output>

Regole comuni (nessuna ottimizzazione: parametri "da manuale" fissati prima del test):
  * segnale calcolato sulla chiusura, eseguito all'apertura successiva (nessun look-ahead)
  * dimensione posizione fissata all'ingresso: 0.5% del capitale per ATR(20) (strategie daily)
    oppure 0.5% del capitale fra entrata e stop (strategie intraday)
  * ogni strumento e' un sotto-conto; il portafoglio della strategia e' la media dei sotto-conti
  * costi: costs.py (spread+slippage per lato; stop/breakout pagano 1.5x; swap ogni notte)
"""
import glob, json, os, sys
import numpy as np
import pandas as pd

sys.path.insert(0, os.path.dirname(__file__))
from costs import costo_lato, finanziamento_annuo  # noqa: E402

REPO = {
    "XAUUSD": "OANDA_XAUUSD_Gold", "XAGUSD": "OANDA_XAGUSD_Silver", "WTICO": "OANDA_WTICOUSD_West-Texas-Oil",
    "SPX500": "OANDA_SPX500USD_US-SPX-500", "NAS100": "OANDA_NAS100USD_US-Nas-100",
    "US30": "OANDA_US30USD_US-Wall-St-30", "DE30": "OANDA_DE30EUR_Germany-30", "UK100": "OANDA_UK100GBP_UK-100",
    "JP225": "OANDA_JP225USD_Japan-225", "EURUSD": "OANDA_EURUSD_EURUSD", "GBPUSD": "OANDA_GBPUSD_GBPUSD",
    "USDJPY": "OANDA_USDJPY_USDJPY", "AUDUSD": "OANDA_AUDUSD_AUDUSD", "BTCUSD": "OANDA_BTCUSD_Bitcoin",
    # usati solo da rsi2_tutti.py
    "AU200": "OANDA_AU200AUD_Australia-200", "CH20": "OANDA_CH20CHF_Switzerland-20", "CHINAH": "OANDA_CHINAHHKD_China-H-Shares",
    "CN50": "OANDA_CN50USD_China-A50", "ES35": "OANDA_ESPIXEUR_Spain-35", "EU50": "OANDA_EU50EUR_Europe-50",
    "FR40": "OANDA_FR40EUR_France-40", "HK33": "OANDA_HK33HKD_Hong-Kong-33", "NL25": "OANDA_NL25EUR_Netherlands-25",
    "SG30": "OANDA_SG30SGD_Singapore-30", "US2000": "OANDA_US2000USD_US-Russ-2000", "XPTUSD": "OANDA_XPTUSD_Platinum",
    "JP225Y": "OANDA_JP225YJPY_Japan-225-JPY", "XPDUSD": "OANDA_XPDUSD_Palladium", "XCUUSD": "OANDA_XCUUSD_Copper", "ETHUSD": "OANDA_ETHUSD_Ether",
    "LTCUSD": "OANDA_LTCUSD_Litecoin", "BCHUSD": "OANDA_BCHUSD_Bitcoin-Cash",
    "EURAUD": "OANDA_EURAUD_EURAUD", "EURCHF": "OANDA_EURCHF_EURCHF", "EURHKD": "OANDA_EURHKD_EURHKD", "EURSGD": "OANDA_EURSGD_EURSGD",
}
INDICI = ["SPX500", "NAS100", "US30", "DE30", "UK100", "JP225"]
METALLI_ENERGIA = ["XAUUSD", "XAGUSD", "WTICO"]
FOREX = ["EURUSD", "GBPUSD", "USDJPY", "AUDUSD"]
TUTTI = INDICI + METALLI_ENERGIA + FOREX + ["BTCUSD"]

PERIODO = ("2023-12-11", "2026-12-10")      # ultimi 3 anni
PERIODO_PRE = ("2021-01-04", "2023-12-08")  # 3 anni precedenti: verifica fuori campione
RISK = 0.005
AMBIGUE_SALTATE = False  # True = comportamento della prima versione (solo per misurare l'effetto della correzione)


# ----------------------------------------------------------------------------- dati
def carica_daily(data, sym):
    f = sorted(glob.glob(f"{data}/{REPO[sym]}/D/*.parquet"))
    d = pd.concat(pd.read_parquet(x) for x in f).drop_duplicates("time")
    # la candela giornaliera OANDA inizia alle 17:00 New York: +4h da' la data di trading
    d.index = (pd.to_datetime(d.time, unit="s") + pd.Timedelta(hours=4)).dt.normalize()
    d = d[["open", "high", "low", "close"]].sort_index()
    d = d[d.index.dayofweek < 5]
    tr = pd.concat([d.high - d.low, (d.high - d.close.shift()).abs(), (d.low - d.close.shift()).abs()], axis=1).max(axis=1)
    d["atr"] = tr.rolling(20).mean()
    return d


def carica_5m(data, sym, tz, dal="2023"):
    """Candele a 5 minuti dall'anno `dal` (verifica_storica.py usa lo storico dal 2003)."""
    f = [x for x in sorted(glob.glob(f"{data}/{REPO[sym]}/5/*.parquet")) if os.path.basename(x).split("_5_")[1][:4] >= dal]
    d = pd.concat(pd.read_parquet(x) for x in f).drop_duplicates("time").sort_values("time")
    d.index = pd.to_datetime(d.time, unit="s", utc=True).dt.tz_convert(tz)
    return d[["open", "high", "low", "close"]]


# ----------------------------------------------------------------------------- motori
def simula_daily(d, sym, segnale):
    """segnale[t] in {-1,0,1} deciso alla chiusura di t -> posizione dall'apertura di t+1."""
    fin_l, fin_s = finanziamento_annuo(sym, d.index)
    o, c, atr = d.open.values, d.close.values, d.atr.values
    sig = segnale.reindex(d.index).fillna(0).values
    giorni = d.index.values
    eq, dirn, units, entry_px, entry_eq = 1.0, 0, 0.0, 0.0, 1.0
    rets, trades = np.zeros(len(d)), []
    costi = swap = 0.0
    for t in range(1, len(d)):
        eq0 = eq
        notti = int((giorni[t] - giorni[t - 1]) / np.timedelta64(1, "D"))
        # swap della notte appena trascorsa sulla posizione tenuta dalla chiusura precedente
        if dirn != 0:
            tasso = fin_l.iloc[t - 1] if dirn > 0 else fin_s.iloc[t - 1]
            f = units * c[t - 1] * tasso / 100 / 365 * notti
            eq -= f; swap += f
        mark = c[t - 1]
        target = int(sig[t - 1])
        if target != dirn:
            if dirn != 0:  # chiusura all'apertura
                k = costo_lato(sym, o[t])
                eq += units * dirn * (o[t] - mark) - units * k
                costi += units * k
                trades.append(eq / entry_eq - 1)
            dirn = target
            if dirn != 0 and atr[t - 1] > 0:
                units = RISK * eq / atr[t - 1]
                k = costo_lato(sym, o[t])
                eq -= units * k; costi += units * k
                entry_eq = eq0
                mark = o[t]
            else:
                units = 0.0
        if dirn != 0:
            eq += units * dirn * (c[t] - mark)
        rets[t] = eq / eq0 - 1
    return pd.Series(rets, d.index), trades, costi, swap


def simula_intraday(giorni_trade, d1, sym):
    """giorni_trade: lista di (data, dir, entry, stop, exit, n_notti, risk_dist) gia' calcolati.
    Ritorna rendimenti giornalieri (in % del capitale) al rischio RISK per trade."""
    fin_l, fin_s = finanziamento_annuo(sym, d1.index)
    rets, trades, costi, swap = {}, [], 0.0, 0.0
    for g, dirn, ent, stop_hit, uscita, notti, dist, tipo_entrata in giorni_trade:
        k = costo_lato(sym, ent)
        k_in = k * (1.5 if tipo_entrata == "stop" else 1.0)
        k_out = k * (1.5 if stop_hit else 1.0)
        units = RISK / dist  # per unita' di capitale
        pnl = units * (dirn * (uscita - ent) - k_in - k_out)
        f = 0.0
        if notti:
            tasso = fin_l.asof(g) if dirn > 0 else fin_s.asof(g)
            f = units * ent * tasso / 100 / 365 * notti
        r = pnl - f
        rets[g] = rets.get(g, 0.0) + r
        trades.append(r)
        costi += units * (k_in + k_out); swap += f
    s = pd.Series(rets, dtype=float)
    s.index = pd.DatetimeIndex(s.index)
    return s.sort_index(), trades, costi, swap


# ----------------------------------------------------------------------------- strategie daily
def rsi(c, n):
    delta = c.diff()
    up = delta.clip(lower=0).ewm(alpha=1 / n, adjust=False).mean()
    dn = (-delta.clip(upper=0)).ewm(alpha=1 / n, adjust=False).mean()
    return 100 - 100 / (1 + up / dn)


def sig_donchian(d, n_in=55, n_out=20, solo_long=False):
    hi_in, lo_in = d.high.rolling(n_in).max().shift(), d.low.rolling(n_in).min().shift()
    hi_out, lo_out = d.high.rolling(n_out).max().shift(), d.low.rolling(n_out).min().shift()
    s, pos = [], 0
    for c, a, b, x, y in zip(d.close, hi_in, lo_in, hi_out, lo_out):
        if pos == 1 and c < y: pos = 0
        elif pos == -1 and c > x: pos = 0
        if pos == 0:
            if c > a: pos = 1
            elif c < b and not solo_long: pos = -1
        s.append(pos)
    return pd.Series(s, d.index)


def sig_ma_cross(d, fast=50, slow=200, solo_long=False):
    f, s = d.close.rolling(fast).mean(), d.close.rolling(slow).mean()
    sig = np.where(f > s, 1, -1 if not solo_long else 0)
    return pd.Series(sig, d.index).where(s.notna(), 0)


def sig_sma_filtro(d, n=200):
    m = d.close.rolling(n).mean()
    return pd.Series(np.where(d.close > m, 1, 0), d.index).where(m.notna(), 0)


def sig_tsmom(d, n=252, solo_long=False):
    r = d.close / d.close.shift(n) - 1
    fine_mese = d.index.to_series().dt.month != d.index.to_series().shift(-1).dt.month
    s = np.sign(r).where(fine_mese).ffill().fillna(0)
    if solo_long:
        s = s.clip(lower=0)
    return s.astype(int)


def sig_rsi2(d, soglia=10, n_trend=200, n_uscita=5):
    r2, trend, exitm = rsi(d.close, 2), d.close.rolling(n_trend).mean(), d.close.rolling(n_uscita).mean()
    s, pos = [], 0
    for c, r, t, e in zip(d.close, r2, trend, exitm):
        if pos == 1 and c > e: pos = 0
        elif pos == 0 and r < soglia and c > t: pos = 1
        s.append(pos)
    return pd.Series(s, d.index)


def sig_bollinger(d, n=20, k=2.0):
    m, sd = d.close.rolling(n).mean(), d.close.rolling(n).std()
    s, pos = [], 0
    for c, mm, ss in zip(d.close, m, sd):
        if pos == 1 and c >= mm: pos = 0
        elif pos == -1 and c <= mm: pos = 0
        if pos == 0 and not np.isnan(ss):
            if c < mm - k * ss: pos = 1
            elif c > mm + k * ss: pos = -1
        s.append(pos)
    return pd.Series(s, d.index)


def sig_buy_hold(d):
    return pd.Series(1, d.index)


# ----------------------------------------------------------------------------- strategie intraday
def trades_orb(m5, d1, t_open, minuti, t_close, target_r=None):
    """Opening Range Breakout: range dei primi `minuti`, ingresso stop sul breakout, stop al lato opposto,
    uscita a fine sessione. Un solo trade al giorno; se entrambi i lati sono toccati nella stessa barra il trade
    entra su un lato e viene stoppato sull'altro (vedi _breakout)."""
    out = []
    t0 = pd.Timestamp(t_open).time()
    t_fine_range = (pd.Timestamp(t_open) + pd.Timedelta(minutes=minuti)).time()
    t_last = (pd.Timestamp(t_close) - pd.Timedelta(minutes=5)).time()
    for g, day in m5.groupby(m5.index.date):
        tt = day.index.time
        rng = day[(tt >= t0) & (tt < t_fine_range)]
        sess = day[(tt >= t_fine_range) & (tt <= t_last)]
        if len(rng) < minuti // 5 or len(sess) < 10 or sess.index[-1].time() != t_last:
            continue
        hi, lo = rng.high.max(), rng.low.min()
        dist = hi - lo
        if dist <= 0:
            continue
        t = _breakout(g, sess, hi, lo, dist, len(sess), target_r)
        if t:
            out.append(t)
    return out


def _breakout(g, sess, hi, lo, dist, n_entrate, target_r=None):
    """Primo breakout del range con ordine stop; fill all'apertura della barra se c'e' un gap oltre il livello.
    Stop al lato opposto (anch'esso con fill realistico sui gap), altrimenti uscita all'ultima chiusura.
    Se la prima barra di rottura tocca entrambi i lati, l'ordine e' scattato e lo stop e' stato colpito nella stessa
    barra, qualunque sia stato l'ordine dei prezzi: e' una perdita di 1R (la direzione si assume long se la barra non
    apre gia' sotto il minimo). Nella prima versione questi giorni venivano saltati, il che gonfiava i risultati."""
    o, h, l = sess.open.values, sess.high.values, sess.low.values
    for i in range(min(n_entrate, len(sess))):
        if h[i] >= hi and l[i] <= lo:
            if AMBIGUE_SALTATE:
                return None
            if o[i] <= lo:
                return (pd.Timestamp(g), -1, o[i], True, hi, 0, dist, "stop")
            return (pd.Timestamp(g), 1, max(o[i], hi), True, lo, 0, dist, "stop")
        if h[i] >= hi:
            pos, ent, stop = 1, max(o[i], hi), lo
        elif l[i] <= lo:
            pos, ent, stop = -1, min(o[i], lo), hi
        else:
            continue
        tgt = ent + pos * target_r * dist if target_r else None
        for j in range(i + 1, len(sess)):
            if pos == 1 and l[j] <= stop:
                return (pd.Timestamp(g), pos, ent, True, min(o[j], stop), 0, dist, "stop")
            if pos == -1 and h[j] >= stop:
                return (pd.Timestamp(g), pos, ent, True, max(o[j], stop), 0, dist, "stop")
            # take profit con ordine limite (controllato dopo lo stop: ipotesi prudente)
            if tgt is not None and pos == 1 and h[j] >= tgt:
                return (pd.Timestamp(g), pos, ent, False, max(o[j], tgt), 0, dist, "stop")
            if tgt is not None and pos == -1 and l[j] <= tgt:
                return (pd.Timestamp(g), pos, ent, False, min(o[j], tgt), 0, dist, "stop")
        return (pd.Timestamp(g), pos, ent, False, sess.close.values[-1], 0, dist, "stop")
    return None


def trades_london(m5, fine_entrate="10:00", uscita="16:00"):
    """London Breakout: range asiatico 00:00-07:00 Londra, ingressi stop 07:00-10:00, stop lato opposto, uscita 16:00."""
    out = []
    t7, t_e = pd.Timestamp("07:00").time(), pd.Timestamp(fine_entrate).time()
    t_last = (pd.Timestamp(uscita) - pd.Timedelta(minutes=5)).time()
    for g, day in m5.groupby(m5.index.date):
        if pd.Timestamp(g).dayofweek >= 5:
            continue
        tt = day.index.time
        rng = day[tt < t7]
        sess = day[(tt >= t7) & (tt <= t_last)]
        if len(rng) < 60 or len(sess) < 50 or sess.index[-1].time() != t_last:
            continue
        hi, lo = rng.high.max(), rng.low.min()
        dist = hi - lo
        if dist <= 0:
            continue
        t = _breakout(g, sess, hi, lo, dist, int((sess.index.time < t_e).sum()))
        if t:
            out.append(t)
    return out


def trades_overnight(m5, d1, t_close="15:55", t_open="09:30"):
    """Overnight drift: compra alla chiusura del cash (16:00 NY), vende all'apertura successiva (09:30)."""
    tc, to = pd.Timestamp(t_close).time(), pd.Timestamp(t_open).time()
    closes = m5[m5.index.time == tc].close
    opens = m5[m5.index.time == to].open
    closes.index = pd.DatetimeIndex(closes.index.date)
    opens.index = pd.DatetimeIndex(opens.index.date)
    out = []
    od = opens.index
    for g, c in closes.items():
        nxt = od[od > g]
        if len(nxt) == 0 or (nxt[0] - g).days > 4:
            continue
        g2 = nxt[0]
        atr = d1.atr.asof(g)
        if not atr or np.isnan(atr):
            continue
        out.append((g2, 1, c, False, opens[g2], (g2 - g).days, atr, "market"))
    return out


# ----------------------------------------------------------------------------- metriche
def metriche(r, trades=None):
    r = r.fillna(0)
    eq = (1 + r).cumprod()
    anni = (r.index[-1] - r.index[0]).days / 365.25
    tot = eq.iloc[-1] - 1
    vol = r.std() * np.sqrt(252)
    out = {
        "rend_totale": tot, "cagr": (1 + tot) ** (1 / anni) - 1 if tot > -1 else -1,
        "vol": vol, "sharpe": r.mean() / r.std() * np.sqrt(252) if r.std() > 0 else 0,
        "max_dd": (eq / eq.cummax() - 1).min(),
    }
    if trades is not None:
        t = np.array(trades)
        out.update({"n_trade": len(t), "win_rate": float((t > 0).mean()) if len(t) else 0,
                    "profit_factor": float(t[t > 0].sum() / -t[t < 0].sum()) if (t < 0).any() else np.inf})
    return out


def scala(r, vol_target=0.15):
    v = r.std() * np.sqrt(252)
    return r * (vol_target / v) if v > 0 else r, (vol_target / v if v > 0 else 0)


# ----------------------------------------------------------------------------- main
def main(data, outdir):
    os.makedirs(outdir, exist_ok=True)
    D = {s: carica_daily(data, s) for s in TUTTI}

    daily = {
        "Trend Donchian 55/20 (L/S)": (TUTTI, lambda d: sig_donchian(d, 55, 20)),
        "Trend Donchian 55/20 solo long": (TUTTI, lambda d: sig_donchian(d, 55, 20, True)),
        "Trend Donchian 20/10 (L/S)": (TUTTI, lambda d: sig_donchian(d, 20, 10)),
        "Incrocio medie 50/200 (L/S)": (TUTTI, lambda d: sig_ma_cross(d, 50, 200)),
        "Filtro SMA200 solo long": (TUTTI, sig_sma_filtro),
        "Momentum 12 mesi (L/S)": (TUTTI, lambda d: sig_tsmom(d, 252)),
        "Momentum 12 mesi solo long": (TUTTI, lambda d: sig_tsmom(d, 252, True)),
        "RSI(2) mean reversion (Connors)": (INDICI + ["XAUUSD"], sig_rsi2),
        "Bollinger 20/2 mean reversion": (TUTTI, sig_bollinger),
        "Buy & hold CFD (riferimento)": (TUTTI, sig_buy_hold),
    }
    righe, serie = [], {}

    def registra(nome, sym, r, trades, costi, swap):
        for etichetta, (a, b) in (("3y", PERIODO), ("pre", PERIODO_PRE)):
            rr = r[(r.index >= a) & (r.index <= b)]
            if len(rr) < 50:
                continue
            tr = [x for x in trades] if etichetta == "3y" else None
            m = metriche(rr, tr)
            righe.append({"strategia": nome, "strumento": sym, "periodo": etichetta, **m,
                          "costi_spread": costi if etichetta == "3y" else np.nan,
                          "costi_swap": swap if etichetta == "3y" else np.nan})
        serie[(nome, sym)] = r

    for nome, (univ, fn) in daily.items():
        for sym in univ:
            d = D[sym]
            # trade e costi conteggiati solo nel periodo di 3 anni
            dd = d[d.index >= "2020-01-01"]
            r_all, _, _, _ = simula_daily(dd, sym, fn(dd))
            d3 = dd[dd.index >= pd.Timestamp(PERIODO[0]) - pd.Timedelta(days=1)]
            r3, trades, costi, swap = simula_daily(d3, sym, fn(dd).reindex(d3.index))
            r = pd.concat([r_all[r_all.index < PERIODO[0]], r3[r3.index >= PERIODO[0]]])
            registra(nome, sym, r, trades, costi, swap)
        print("ok", nome, flush=True)

    intraday = {}
    NY, LON, FRA = "America/New_York", "Europe/London", "Europe/Berlin"
    m5 = {}
    for sym in ["SPX500", "NAS100", "US30"]:
        m5[sym] = carica_5m(data, sym, NY)
        intraday.setdefault("Opening Range Breakout 30m (USA)", []).append((sym, trades_orb(m5[sym], D[sym], "09:30", 30, "16:00")))
        intraday.setdefault("Opening Range Breakout 15m (USA)", []).append((sym, trades_orb(m5[sym], D[sym], "09:30", 15, "16:00")))
        intraday.setdefault("Overnight drift (USA)", []).append((sym, trades_overnight(m5[sym], D[sym])))
    m5["DE30"] = carica_5m(data, "DE30", FRA)
    intraday["Opening Range Breakout 30m (DAX)"] = [("DE30", trades_orb(m5["DE30"], D["DE30"], "09:00", 30, "17:30"))]
    for sym in ["GBPUSD", "EURUSD", "XAUUSD"]:
        m5[sym] = carica_5m(data, sym, LON)
        intraday.setdefault("London Breakout", []).append((sym, trades_london(m5[sym])))
    for nome, lst in intraday.items():
        for sym, tl in lst:
            r, trades, costi, swap = simula_intraday(tl, D[sym], sym)
            r = r.reindex(D[sym].index).fillna(0)
            r = r[r.index >= "2023-01-03"]
            in3 = [x for (g, *_), x in zip(tl, trades) if g >= pd.Timestamp(PERIODO[0])]
            registra(nome, sym, r, in3, costi, swap)
        print("ok", nome, flush=True)

    det = pd.DataFrame(righe)
    det.to_csv(f"{outdir}/dettaglio_strumenti.csv", index=False)

    # portafogli per strategia
    port = []
    curve = {}
    for nome in dict.fromkeys(k[0] for k in serie):
        rs = pd.concat({s: r for (n, s), r in serie.items() if n == nome}, axis=1, sort=True).fillna(0)
        p = rs.mean(axis=1)
        for etichetta, (a, b) in (("3y", PERIODO), ("pre", PERIODO_PRE)):
            pp = p[(p.index >= a) & (p.index <= b)]
            if len(pp) < 200:
                continue
            ps, k = scala(pp)
            m = metriche(pp); ms = metriche(ps)
            port.append({"strategia": nome, "periodo": etichetta, "n_strumenti": rs.shape[1],
                         "sharpe": m["sharpe"], "rend_base": m["rend_totale"], "maxdd_base": m["max_dd"],
                         "fattore_scala_15vol": k, "rend_15vol": ms["rend_totale"], "cagr_15vol": ms["cagr"],
                         "maxdd_15vol": ms["max_dd"]})
            if etichetta == "3y":
                curve[nome] = (1 + ps).cumprod()
    P = pd.DataFrame(port).sort_values(["periodo", "sharpe"], ascending=[True, False])
    P.to_csv(f"{outdir}/portafogli_strategie.csv", index=False)
    pd.DataFrame(curve).to_csv(f"{outdir}/curve_equity_15vol.csv")
    pd.concat({f"{n}|{s}": r for (n, s), r in serie.items()}, axis=1, sort=True).to_csv(f"{outdir}/rendimenti_giornalieri.csv.gz")
    pd.set_option("display.width", 250, "display.max_columns", 20, "display.max_rows", 200)
    print(P.round(3).to_string(index=False))


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2])
