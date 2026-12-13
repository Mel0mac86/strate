"""Simulazione realistica di un conto CFD da 50 EUR: strategie singole, varianti e combinazioni.

Rispetto a backtest.py (che lavora in percentuale con posizioni frazionarie) qui il conto e' UNICO e reale:
  * capitale iniziale 50 EUR, profitti/perdite convertiti in euro al cambio del giorno
  * lotti discreti con dimensione minima del broker (due profili: micro-lotti e MT4/MT5 standard)
  * margine iniziale ESMA (indici e oro 5% = leva 20, argento e petrolio 10%, forex major 3,33%,
    AUD/USD 5%, crypto 50%): un trade si apre solo se il margine libero basta
  * se la dimensione calcolata e' sotto il minimo si usa il lotto minimo solo se il rischio non supera
    3 volte quello voluto, altrimenti il trade si salta
  * chiusura forzata ESMA: se nel giorno il capitale (al prezzo peggiore) scende sotto il 50% del margine
    usato, tutte le posizioni vengono chiuse; protezione dal saldo negativo (il conto non va sotto zero)
  * stessi spread, slippage e swap di costs.py; stesse regole di ingresso/uscita di backtest.py

Uso: python scripts/conto_50euro.py <cartella_dati> <cartella_output>
"""
import itertools, json, math, os, sys
import numpy as np
import pandas as pd

sys.path.insert(0, os.path.dirname(__file__))
import backtest as B  # noqa: E402
from costs import costo_lato, finanziamento_annuo  # noqa: E402

CAPITALE = 50.0
INIZIO, FINE = pd.Timestamp(B.PERIODO[0]), pd.Timestamp(B.PERIODO[1])
TOLLERANZA_MINIMO = 3.0  # lotto minimo accettato se rischia al massimo 3x il rischio voluto

QUOTA = {s: "USD" for s in B.TUTTI}
QUOTA.update({"DE30": "EUR", "UK100": "GBP", "USDJPY": "JPY"})
MARGINE = {**{s: 0.05 for s in B.INDICI}, "XAUUSD": 0.05, "XAGUSD": 0.10, "WTICO": 0.10,
           "EURUSD": 1 / 30, "GBPUSD": 1 / 30, "USDJPY": 1 / 30, "AUDUSD": 0.05, "BTCUSD": 0.50}
BROKER = {
    "micro": {"nome": "Broker con micro-lotti",
              "min": {**{s: 0.01 for s in B.INDICI}, "XAUUSD": 0.01, "XAGUSD": 0.1, "WTICO": 0.1,
                      **{s: 1 for s in B.FOREX}, "BTCUSD": 0.0001}},
    "standard": {"nome": "Broker MT4/MT5 standard (0,01 lotti)",
                 "min": {**{s: 0.1 for s in B.INDICI}, "XAUUSD": 1, "XAGUSD": 50, "WTICO": 10,
                         **{s: 1000 for s in B.FOREX}, "BTCUSD": 0.01}},
}
# rischio base di ogni strategia = quello che dava volatilita' 15% annua nel report principale
RISCHIO_BASE = {"S1": 0.0075, "S2": 0.008, "S3": 0.0041, "S4": 0.0011}
LIVELLI = {"prudente (vol. 15%)": 1, "medio (vol. 30%)": 2, "aggressivo (vol. 60%)": 4}


# ----------------------------------------------------------------------------- intenti di trade
def intenti_daily(strat, sym, d, sig, rischio):
    o, c, atr, idx = d.open.values, d.close.values, d.atr.values, d.index
    sig = sig.reindex(idx).fillna(0).values
    out, pos, cur = [], 0, None
    i0 = idx.searchsorted(INIZIO)
    ultimo = i0
    for t in range(max(i0, 1), len(d)):
        if idx[t] > FINE:
            break
        ultimo = t
        target = int(sig[t - 1])
        if target != pos:
            if cur:
                cur.update(d_out=idx[t], px_out=o[t]); out.append(cur); cur = None
            if target != 0 and atr[t - 1] > 0:
                cur = dict(strat=strat, sym=sym, dir=target, d_in=idx[t], px_in=o[t], base=atr[t - 1],
                           tipo="D", k_in=1.0, k_out=1.0, rischio=rischio)
            pos = target
    if cur:  # chiusa all'ultima chiusura del periodo
        cur.update(d_out=idx[ultimo] + pd.Timedelta(hours=23), px_out=c[ultimo]); out.append(cur)
    return out


def intenti_orb(strat, sym, trades, rischio):
    out = []
    for g, dirn, ent, stop_hit, uscita, _, dist, _ in trades:
        if not (INIZIO <= g <= FINE):
            continue
        out.append(dict(strat=strat, sym=sym, dir=dirn, d_in=g, px_in=ent, d_out=g, px_out=uscita, base=dist,
                        tipo="I", k_in=1.5, k_out=1.5 if stop_hit else 1.0, stop=ent - dirn * dist, rischio=rischio))
    return out


# ----------------------------------------------------------------------------- simulatore
class Conto:
    def __init__(self, D, broker, mult, capitale=CAPITALE):
        self.D, self.min, self.mult, self.capitale = D, BROKER[broker]["min"], mult, capitale
        # freno sul drawdown (opzionale): (soglia, fattore) -> se il conto e' sotto il picco di oltre `soglia`,
        # il rischio dei nuovi trade viene moltiplicato per `fattore`
        self.freno, self.picco = None, capitale
        # dimensionamento anti-martingala (opzionale), vedi anti_molt(); None = rischio fisso in % del conto
        self.anti, self.stato_anti, self.eq_storia, self.molt_usati, self._differiti = None, {}, [], [], None
        self._rev, self.cap_rif, self.rischio_eff = None, capitale, []
        self._soglia, self.data_soglia, self.rischio_pct = None, None, []
        idx = sorted(set().union(*[d.index for d in D.values()]))
        c = {s: D[s].close.reindex(idx).ffill().bfill() for s in ("EURUSD", "GBPUSD", "USDJPY")}
        fx = {"USD": 1 / c["EURUSD"], "EUR": c["EURUSD"] * 0 + 1, "GBP": c["GBPUSD"] / c["EURUSD"],
              "JPY": 1 / (c["USDJPY"] * c["EURUSD"])}
        self.fx = {k: v.to_dict() for k, v in fx.items()}
        self.fin = {s: finanziamento_annuo(s, D[s].index) for s in D}
        self.stat = dict(eseguiti=0, saltati_minimo=0, saltati_margine=0, forzati_minimo=0, chiusure_forzate=0)

    def eur(self, sym, g):
        return self.fx[QUOTA[sym]][g]

    def dimensiona(self, it, equity, margine_usato, g):
        sym, fx = it["sym"], self.eur(it["sym"], g)
        rischio_eur = it["rischio"] * self.mult * equity
        m_anti = 1.0
        if self.freno and equity < self.picco * (1 - self.freno[0]):
            rischio_eur *= self.freno[1]
            m_anti = self.freno[1]
        if self.anti:
            if self.anti["tipo"] == "fisso":
                rischio_eur = it["rischio"] * self.mult * self.capitale
            elif self.anti["tipo"] == "gradini":
                # rischio fisso in euro, ricalcolato solo quando il conto raddoppia (o si dimezza) rispetto al riferimento
                if equity >= self.cap_rif * self.anti["su"] or equity <= self.cap_rif * self.anti["giu"]:
                    self.cap_rif = equity
                rischio_eur = it["rischio"] * self.mult * self.cap_rif
            elif self.anti["tipo"] == "volatilita":
                # rischio in % del conto, scalato per (volatilita' obiettivo / volatilita' realizzata del conto)
                e = self.eq_storia[-(self.anti["n"] + 1):]
                m_a = 1.0
                if len(e) > self.anti["n"]:
                    r = np.diff(e) / np.maximum(e[:-1], 1e-9)
                    vol = float(np.std(r)) * math.sqrt(252)
                    if vol > 0:
                        m_a = min(max(self.anti["obiettivo"] / vol, self.anti["min"]), self.anti["max"])
                rischio_eur *= m_a
                m_anti *= m_a
            elif self.anti["tipo"] == "soglia":
                # regola normale finche' il conto non arriva a `soglia` volte il capitale iniziale; da li' in poi ogni
                # trade rischia `pct` del conto attuale (modo "conto") o del conto al momento della soglia (modo "fisso"),
                # oppure impegna come margine `pct` del conto attuale (modo "margine")
                if self._soglia is None and equity >= self.anti["soglia"] * self.capitale:
                    self._soglia, self.data_soglia = equity, g
                if self._soglia is not None:
                    if self.anti["modo"] == "margine":
                        # la posizione impegna come margine `pct` del conto: rischio = unita' x distanza di rischio
                        rischio_eur = self.anti["pct"] * equity * it["base"] / (it["px_in"] * MARGINE[sym])
                    else:
                        rischio_eur = self.anti["pct"] * (equity if self.anti["modo"] == "conto" else self._soglia)
            elif self.anti["tipo"] == "periodico":
                # rischio fisso in euro, ricalcolato sul conto a ogni data di revisione
                if self._rev is None:
                    self._rev, self.cap_rif = list(self.anti["date"]), self.capitale
                while self._rev and self._rev[0] <= g:
                    self._rev.pop(0); self.cap_rif = equity
                rischio_eur = it["rischio"] * self.mult * self.cap_rif
            else:
                m_a = self.anti_molt(it["strat"], equity)
                rischio_eur *= m_a
                m_anti *= m_a
        mn = self.min[sym]
        u = math.floor(rischio_eur / (it["base"] * fx) / mn + 1e-9) * mn
        forzato = False
        if u < mn:
            if mn * it["base"] * fx <= TOLLERANZA_MINIMO * rischio_eur:
                u, forzato = mn, True
            else:
                self.stat["saltati_minimo"] += 1; return 0.0
        m_unit = it["px_in"] * fx * MARGINE[sym]
        libero = equity - margine_usato
        if u * m_unit > libero:
            u = math.floor(libero / m_unit / mn + 1e-9) * mn
            if u < mn:
                self.stat["saltati_margine"] += 1; return 0.0
        self.stat["eseguiti"] += 1
        self.stat["forzati_minimo"] += forzato
        self.molt_usati.append(m_anti)
        # rischio davvero preso rispetto a quello standard del livello (include lotto minimo e limite di margine)
        self.rischio_eff.append(u * it["base"] * fx / (it["rischio"] * self.mult * equity))
        self.rischio_pct.append((g, it["strat"], u * it["base"] * fx / equity))  # rischio davvero preso, in % del conto
        return u

    def anti_molt(self, strat, equity):
        """Moltiplicatore del rischio del prossimo trade.
        streak: dopo una vincita m *= su (None = torna a 1), dopo una perdita m *= giu (None = torna a 1), m in [min, max]
        dalembert: m - passo dopo una vincita, m + passo dopo una perdita, m in [min, max]
        paroli: raddoppia dopo ogni vincita, torna a 1 dopo `passi` vincite di fila o dopo una perdita
        equity: `sopra` se il conto e' sopra la sua media degli ultimi n giorni, altrimenti `sotto`
        conto: moltiplicatore che cambia a scalini con la crescita del conto rispetto al capitale iniziale
        Lo stato e' tenuto separato per ogni strategia (chiave `strat`)."""
        a = self.anti
        if a["tipo"] == "conto":
            # moltiplicatore legato alla crescita del conto: scalini = [(multiplo del capitale iniziale, moltiplicatore), ...]
            m = a["scalini"][0][1]
            for soglia, v in a["scalini"]:
                if equity >= soglia * self.capitale:
                    m = v
            return m
        if a["tipo"] == "equity":
            e = self.eq_storia
            if len(e) < a["n"]:
                return 1.0
            return a["sopra"] if equity >= sum(e[-a["n"]:]) / a["n"] else a["sotto"]
        return self.stato_anti.get(strat, {"m": 1.0})["m"]

    def _registra(self, t):
        self.trades.append(t)
        if self._differiti is not None:
            self._differiti.append(t)
        else:
            self._aggiorna_anti(t)

    def _aggiorna_anti(self, t):
        a = self.anti
        if not a or a["tipo"] not in ("streak", "paroli", "dalembert"):
            return
        s = self.stato_anti.setdefault(t["strat"], {"m": 1.0, "w": 0})
        vinto = t["pnl"] > 0
        if a["tipo"] == "paroli":
            s["w"] = (s["w"] + 1) % a["passi"] if vinto else 0
            s["m"] = 2.0 ** s["w"]
        elif a["tipo"] == "dalembert":
            # +passo dopo una perdita, -passo dopo una vincita, fra min e max
            s["m"] = min(max(s["m"] + (-a["passo"] if vinto else a["passo"]), a["min"]), a["max"])
        elif vinto:
            s["m"] = 1.0 if a["su"] is None else min(max(s["m"] * a["su"], a["min"]), a["max"])
        else:
            s["m"] = 1.0 if a["giu"] is None else min(max(s["m"] * a["giu"], a["min"]), a["max"])

    def margine(self, aperte, g):
        return sum(p["u"] * p["mark"] * self.eur(p["sym"], g) * MARGINE[p["sym"]] for p in aperte.values())

    def esegui(self, intenti):
        D = self.D
        simboli = sorted({it["sym"] for it in intenti}) or ["EURUSD"]
        giorni = sorted(set().union(*[D[s].index[(D[s].index >= INIZIO) & (D[s].index <= FINE)] for s in simboli]))
        entrate, uscite, intraday = {}, {}, {}
        for n, it in enumerate(intenti):
            it["id"] = n
            if it["tipo"] == "D":
                entrate.setdefault(it["d_in"], []).append(it)
                uscite.setdefault(it["d_out"].normalize(), []).append(it)
            else:
                intraday.setdefault(it["d_in"], []).append(it)
        cash, aperte, curva = self.capitale, {}, []
        self.trades = []  # registro dei trade chiusi (P&L in euro, costi e swap inclusi)

        def chiudi(p, g, pnl_extra, motivo):
            p["pnl"] += pnl_extra
            self._registra(dict(strat=p["strat"], sym=p["sym"], dir=p["dir"], entrata=p["d_in"], uscita=g,
                                    giorni=(g - p["d_in"]).days, pnl=p["pnl"], costi=p["costi"], swap=p["swap"],
                                    capitale_entrata=p["cap"], motivo=motivo))
        for ig, g in enumerate(giorni):
            # 1) uscite all'apertura
            for it in uscite.get(g, []):
                p = aperte.pop(it["id"], None)
                if p:
                    fx = self.eur(p["sym"], g)
                    k_out = p["u"] * costo_lato(p["sym"], it["px_out"]) * it["k_out"] * fx
                    v = p["u"] * p["dir"] * (it["px_out"] - p["mark"]) * fx - k_out
                    cash += v; p["costi"] += k_out
                    chiudi(p, g, v, "segnale")
            # 2) entrate all'apertura
            for it in entrate.get(g, []):
                if g not in D[it["sym"]].index or cash <= 0:
                    continue
                u = self.dimensiona(it, cash, self.margine(aperte, g), g)
                if u > 0:
                    fx = self.eur(it["sym"], g)
                    k_in = u * costo_lato(it["sym"], it["px_in"]) * it["k_in"] * fx
                    aperte[it["id"]] = dict(sym=it["sym"], dir=it["dir"], u=u, mark=it["px_in"], strat=it["strat"],
                                            d_in=g, pnl=-k_in, costi=k_in, swap=0.0, cap=cash)
                    cash -= k_in
            # 3) prezzo peggiore del giorno per la chiusura forzata ESMA
            peggiore = cash
            for p in aperte.values():
                if g in D[p["sym"]].index:
                    row = D[p["sym"]].loc[g]
                    px = row.low if p["dir"] > 0 else row.high
                    peggiore += p["u"] * p["dir"] * (px - p["mark"]) * self.eur(p["sym"], g)
            marg = self.margine(aperte, g)
            # 4) trade intraday: sono aperti tutti nella stessa sessione, quindi vengono dimensionati con il conto
            #    e lo stato anti-martingala di inizio giornata (il risultato di uno non e' noto quando si apre l'altro)
            cash0, self._differiti, marg_i = cash, [], 0.0
            for it in intraday.get(g, []):
                if cash <= 0:
                    break
                u = self.dimensiona(it, cash0, marg + marg_i, g)
                if u == 0:
                    continue
                fx = self.eur(it["sym"], g)
                m_i = u * it["px_in"] * fx * MARGINE[it["sym"]]
                peg_i = peggiore + u * it["dir"] * (it["stop"] - it["px_in"]) * fx
                if peg_i < 0.5 * (marg + marg_i + m_i):
                    peggiore, marg = peg_i, marg + marg_i + m_i  # gestito dalla chiusura forzata sotto
                    break
                marg_i += m_i
                k = costo_lato(it["sym"], it["px_in"])
                ki = u * k * (it["k_in"] + it["k_out"]) * fx
                pnl = u * it["dir"] * (it["px_out"] - it["px_in"]) * fx - ki
                self._registra(dict(strat=it["strat"], sym=it["sym"], dir=it["dir"], entrata=g, uscita=g, giorni=0,
                                        pnl=pnl, costi=ki, swap=0.0, capitale_entrata=cash0,
                                        motivo="stop" if it["k_out"] > 1 else "uscita/target"))
                cash += pnl; peggiore += pnl
            differiti, self._differiti = self._differiti, None
            for t in differiti:
                self._aggiorna_anti(t)
            if marg > 0 and peggiore < 0.5 * marg:
                costo = sum(p["u"] * costo_lato(p["sym"], p["mark"]) * self.eur(p["sym"], g) for p in aperte.values())
                nuovo = max(0.5 * marg - costo, 0.0)
                tot_m = self.margine(aperte, g) or 1.0
                for p in aperte.values():
                    quota = p["u"] * p["mark"] * self.eur(p["sym"], g) * MARGINE[p["sym"]] / tot_m
                    chiudi(p, g, (nuovo - cash) * quota, "chiusura forzata ESMA")
                cash = nuovo
                aperte.clear(); self.stat["chiusure_forzate"] += 1
            # 5) valutazione alla chiusura e swap per le notti fino al prossimo giorno
            notti = (giorni[ig + 1] - g).days if ig + 1 < len(giorni) else 1
            for p in aperte.values():
                if g in D[p["sym"]].index:
                    c = D[p["sym"]].close.loc[g]
                    fx = self.eur(p["sym"], g)
                    v = p["u"] * p["dir"] * (c - p["mark"]) * fx
                    p["mark"] = c
                    fl, fs = self.fin[p["sym"]]
                    tasso = (fl if p["dir"] > 0 else fs).asof(g)
                    sw = p["u"] * c * fx * tasso / 100 / 365 * notti
                    cash += v - sw; p["pnl"] += v - sw; p["swap"] += sw
            cash = max(cash, 0.0)
            if cash == 0:
                for p in aperte.values():
                    chiudi(p, g, 0.0, "conto azzerato")
                aperte.clear()
            curva.append((g, cash))
            self.eq_storia.append(cash)
            self.picco = max(self.picco, cash)
        for p in aperte.values():  # posizioni ancora aperte alla fine: valutate all'ultima chiusura
            chiudi(p, giorni[-1], 0.0, "aperta a fine test")
        self.aperte_fine = len(aperte)
        return pd.Series(dict(curva))


def riassunto(curva, stat, capitale=CAPITALE):
    eq = curva
    r = eq.pct_change().fillna(0)
    return {"capitale_iniziale": capitale, "capitale_finale": round(float(eq.iloc[-1]), 2),
            "guadagno_pct": round(float(eq.iloc[-1] / capitale - 1) * 100, 1),
            "volatilita_pct": round(float(r.std() * np.sqrt(252)) * 100, 1),
            "max_drawdown_pct": round(float((eq / eq.cummax() - 1).min()) * 100, 1),
            "minimo_toccato": round(float(eq.min()), 2), **stat}


# ----------------------------------------------------------------------------- strategie e varianti
def costruisci(data):
    D = {s: B.carica_daily(data, s) for s in B.TUTTI}
    Dd = {s: d[d.index >= "2020-01-01"] for s, d in D.items()}
    nas = B.carica_5m(data, "NAS100", "America/New_York")

    def daily(strat, univ, fn):
        return lambda r: [x for s in univ for x in intenti_daily(strat, s, Dd[s], fn(Dd[s]), r)]

    orb = {}
    def orb_v(minuti, target=None):
        key = (minuti, target)
        if key not in orb:
            orb[key] = B.trades_orb(nas, D["NAS100"], "09:30", minuti, "16:00", target)
        return lambda r: intenti_orb("S2", "NAS100", orb[key], r)

    varianti = {
        "S1": {
            "RSI2 base: 6 indici, soglia 10, uscita SMA5": daily("S1", B.INDICI, B.sig_rsi2),
            "RSI2 soglia 5, uscita SMA3": daily("S1", B.INDICI, lambda d: B.sig_rsi2(d, 5, 200, 3)),
            "RSI2 soglia 20, uscita SMA10": daily("S1", B.INDICI, lambda d: B.sig_rsi2(d, 20, 200, 10)),
            "RSI2 solo indici USA (SPX, NAS, Dow)": daily("S1", ["SPX500", "NAS100", "US30"], B.sig_rsi2),
            "RSI2 solo S&P 500": daily("S1", ["SPX500"], B.sig_rsi2),
        },
        "S2": {
            "ORB base: range 30 min, uscita 16:00": orb_v(30),
            "ORB range 15 min": orb_v(15),
            "ORB range 45 min": orb_v(45),
            "ORB range 60 min": orb_v(60),
            "ORB 30 min + take profit 1R": orb_v(30, 1.0),
            "ORB 30 min + take profit 2R": orb_v(30, 2.0),
        },
        "S3": {
            "Donchian base: 55/20 oro+argento": daily("S3", ["XAUUSD", "XAGUSD"], lambda d: B.sig_donchian(d, 55, 20, True)),
            "Donchian 20/10 oro+argento": daily("S3", ["XAUUSD", "XAGUSD"], lambda d: B.sig_donchian(d, 20, 10, True)),
            "Donchian 100/50 oro+argento": daily("S3", ["XAUUSD", "XAGUSD"], lambda d: B.sig_donchian(d, 100, 50, True)),
            "Donchian 55/20 solo oro": daily("S3", ["XAUUSD"], lambda d: B.sig_donchian(d, 55, 20, True)),
        },
        "S4": {
            "Momentum base: 12 mesi, 14 CFD": daily("S4", B.TUTTI, lambda d: B.sig_tsmom(d, 252, True)),
            "Momentum 6 mesi, 14 CFD": daily("S4", B.TUTTI, lambda d: B.sig_tsmom(d, 126, True)),
            "Momentum 3 mesi, 14 CFD": daily("S4", B.TUTTI, lambda d: B.sig_tsmom(d, 63, True)),
            "Momentum 12 mesi solo indici + oro": daily("S4", B.INDICI + ["XAUUSD"], lambda d: B.sig_tsmom(d, 252, True)),
        },
    }
    return D, varianti


NOMI = {"S1": "RSI(2) indici", "S2": "ORB Nasdaq", "S3": "Trend oro/argento", "S4": "Momentum 12m"}


def main(data, outdir):
    os.makedirs(outdir, exist_ok=True)
    D, varianti = costruisci(data)
    righe, curve = [], {}

    def gira(etichetta, gruppo, intenti_fn, broker, livello, mult, capitale=CAPITALE, salva=True):
        conto = Conto(D, broker, mult, capitale)
        curva = conto.esegui(intenti_fn())
        r = {"test": gruppo, "configurazione": etichetta, "broker": BROKER[broker]["nome"], "rischio": livello,
             **riassunto(curva, conto.stat, capitale)}
        if salva:
            righe.append(r)
            curve[f"{gruppo} | {etichetta} | {broker} | {livello} | {capitale}"] = curva
        return r

    base = {s: next(iter(vs.values())) for s, vs in varianti.items()}
    combo_fn, taratura = {}, {}
    for n in (2, 3, 4):
        for combo in itertools.combinations(base, n):
            nome = " + ".join(NOMI[s] for s in combo)
            combo_fn[nome] = (n, lambda f=1.0, combo=combo: [x for s in combo for x in base[s](RISCHIO_BASE[s] * f)])
            # taratura: fattore che riporta la combinazione alla volatilita' di una strategia singola (15%)
            v = gira(nome, "", combo_fn[nome][1], "micro", "", 1, salva=False)["volatilita_pct"]
            taratura[nome] = 15.0 / v if v > 0 else 1.0

    for broker in BROKER:
        for livello, mult in LIVELLI.items():
            # A) ogni strategia da sola, con tutte le varianti
            for s, vs in varianti.items():
                for nome, fn in vs.items():
                    gira(nome, f"singola {NOMI[s]}", lambda fn=fn, s=s: fn(RISCHIO_BASE[s]), broker, livello, mult)
            # B) tutte le combinazioni delle 4 strategie base, sullo stesso conto
            for nome, (n, fn) in combo_fn.items():
                gira(nome, f"combinazione di {n}, rischi sommati", fn, broker, livello, mult)
                f = taratura[nome]
                gira(nome, f"combinazione di {n}, rischio totale uguale", lambda fn=fn, f=f: fn(f), broker, livello, mult)
        print("ok", broker, flush=True)

    # C) quanto capitale serve con un broker standard? (strategie base, rischio prudente)
    for cap in (50, 200, 500, 1000, 2000, 5000):
        for s, fn in base.items():
            gira(NOMI[s], "capitale minimo (broker standard)", lambda fn=fn, s=s: fn(RISCHIO_BASE[s]), "standard",
                 "prudente (vol. 15%)", 1, cap)

    R = pd.DataFrame(righe)
    R.to_csv(f"{outdir}/conto_50euro.csv", index=False)
    pd.DataFrame(curve).to_csv(f"{outdir}/conto_50euro_curve.csv.gz")
    json.dump(taratura, open(f"{outdir}/conto_50euro_taratura_combinazioni.json", "w"), indent=1, ensure_ascii=False)
    pd.set_option("display.width", 250, "display.max_rows", 400, "display.max_colwidth", 60)
    cols = ["test", "configurazione", "rischio", "capitale_iniziale", "capitale_finale", "volatilita_pct",
            "max_drawdown_pct", "eseguiti", "saltati_minimo", "saltati_margine", "forzati_minimo", "chiusure_forzate"]
    for b in R.broker.unique():
        print("\n=====", b)
        print(R[R.broker == b].sort_values("capitale_finale", ascending=False)[cols].to_string(index=False))


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2])
