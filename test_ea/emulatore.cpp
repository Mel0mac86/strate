// Emulatore minimo di MetaTrader 4: compila il VERO file mql4/RSI2_ORB_4x.mq4 o, con -DEA_TREND, mql4/RSI2_TREND.mq4 o, con -DEA_ZONA, mql4/B_ZONA_RUMORE.mq4 (incluso come membri di una struct, un'istanza
// per grafico) e lo fa girare su piu' strumenti con un unico conto. Non sostituisce la compilazione in MetaEditor.
// Ogni candela a 5 minuti diventa 4 prezzi: apertura, i due estremi, chiusura.
// Uso: emulatore <cartella_csv> <capitale> <livello> <spread 0/1> <scenario> [chiave=valore ...]
// Chiavi: simboli=SPX500+NAS100  rsi=2 (RischioRSI2Base)  orb=0 (AttivaORB)  minuti=60 (MinutiDopoApertura)  stop=3 (StopEmergenzaATR)  minlot=0.1
//         solo con -DEA_ZONA: rsi = RischioB, zona=4 (RischioZona), stopb=0 e stopz=0 (stop di emergenza), media=0 (UscitaPrezzoMedio), ue=1 (ServerOraLegaleUE), offset=7, maxspread=0.03
//         inizio=2021.12.11 (prima giornata)  veloce=1 (chiama l'EA solo all'apertura e alla chiusura di ogni candela M5)  trend=2 (RischioTrend, solo con -DEA_TREND)  lista=simboli_std.csv (altro elenco di strumenti)
#include <algorithm>
#include <cmath>
#include <cstdarg>
#include <cstdio>
#include <cstdlib>
#include <ctime>
#include <fstream>
#include <iostream>
#include <map>
#include <sstream>
#include <string>
#include <vector>
using std::string;
typedef long long datetime;
typedef int color;
typedef unsigned short ushort_;
enum { PERIOD_M5 = 5, PERIOD_D1 = 1440 };
enum { OP_BUY, OP_SELL, OP_BUYLIMIT, OP_SELLLIMIT, OP_BUYSTOP, OP_SELLSTOP };
enum { SELECT_BY_POS, SELECT_BY_TICKET };
enum { MODE_TRADES, MODE_HISTORY };
enum { MODE_SMA, PRICE_CLOSE };
enum { MODE_TICKVALUE = 16, MODE_TICKSIZE, MODE_LOTSTEP, MODE_MINLOT, MODE_MAXLOT, MODE_MARGINREQUIRED, MODE_STOPLEVEL };
enum { INIT_SUCCEEDED = 0, INIT_PARAMETERS_INCORRECT = 1 };
const color clrRed = 0, clrGreen = 0, clrBlue = 0, clrOrange = 0;

struct Barra { datetime t; double o, h, l, c; };
struct Simbolo {
  string nome; double spread; int digits; double contratto; double marg = 0.05; string valuta = "USD"; const std::map<datetime, double> *cambio = nullptr;   // spread = meta' spread + slippage, in punti di prezzo
  std::vector<Barra> m5, d1;
  size_t i5 = 0, id = 0;      // barra corrente (in formazione) M5; numero di giornaliere chiuse
  Barra cur5{}, curD{}; bool ha5 = false, haD = false;
  double bid = 0, ask = 0; bool gap = false;
  std::map<datetime, double> swapL, swapS;  // costo % del nozionale fino al giorno dopo
};
struct Ordine {
  int ticket, tipo, magic; string sym; double lotti, prezzo, sl, chiusura = 0, pnl = 0, swap = 0; datetime t0, t1 = 0; string comm;
  datetime scattato = 0;
};
std::vector<Simbolo> S; std::vector<Ordine> O; int CUR = 0, SEL = -1; double CASH = 0; datetime ORA = 0;
std::map<string, std::map<datetime, double>> CAMBI; std::map<string, double> GV;   // CAMBI[valuta] = unita' di valuta per 1 euro
 bool SENZA_EU = false; int STAMPE = 0, FORZATE = 0, AVVISI = 0; double MINLOT = 0.01;
bool TRADE_OK = true; int LASTERR = 0; double STOPLEV = 0; bool LOG = false;
#define Bid (S[CUR].bid)
#define Ask (S[CUR].ask)
#define Digits (S[CUR].digits)
#define Point (std::pow(10.0, -S[CUR].digits))

double fx(const Simbolo &s) { if (!s.cambio) return 1.0; auto it = s.cambio->upper_bound(ORA); --it; return 1.0 / it->second; }
Simbolo &sim(const string &n) { for (auto &s : S) if (s.nome == n) return s; abort(); }
bool aperto(const Ordine &o) { return o.t1 == 0 && o.tipo <= OP_SELL; }
double valore(const Ordine &o) { auto &s = sim(o.sym); double p = o.tipo == OP_BUY ? s.bid - o.prezzo : o.prezzo - s.ask; return p * o.lotti * s.contratto * fx(s); }
double AccountEquity() { double e = CASH; for (auto &o : O) if (aperto(o)) e += valore(o) - o.swap; return e; }
double margine(const Simbolo &s) { return (s.bid + s.ask) / 2 * s.contratto * fx(s) * s.marg; }
double usato() { double m = 0; for (auto &o : O) if (aperto(o)) m += o.lotti * margine(sim(o.sym)); return m; }
double AccountMargin() { return usato(); }
double AccountFreeMargin() { return AccountEquity() - usato(); }
string AccountCurrency() { return "EUR"; }
string Symbol() { return S[CUR].nome; }
datetime TimeCurrent() { return ORA; }
datetime TimeGMT();
bool VIVO = false;   // true = come su un conto dal vivo (la memoria del terminale resta fra un avvio e l'altro)
bool IsTesting() { return !VIVO; }
bool IsDemo() { return true; }
bool IsTradeAllowed() { return TRADE_OK; }
void RefreshRates() {}
void EventSetTimer(int) {}
void EventKillTimer() {}
int GetLastError() { int e = LASTERR; LASTERR = 0; return e; }
double MathFloor(double x) { return std::floor(x); } double MathCeil(double x) { return std::ceil(x); }
double MathRound(double x) { return std::round(x); } double MathAbs(double x) { return std::fabs(x); }
double MathLog10(double x) { return std::log10(x); }
double MathMax(double a, double b) { return a > b ? a : b; } double MathMin(double a, double b) { return a < b ? a : b; }
double NormalizeDouble(double x, int d) { double k = std::pow(10.0, d); return std::round(x * k) / k; }
// stringhe
string DoubleToString(double x, int d) { char b[64]; snprintf(b, 64, "%.*f", d, x); return b; }
string IntegerToString(long long x) { return std::to_string(x); }
long long StringToInteger(const string &s) { return atoll(s.c_str()); }
string StringSubstr(const string &s, int a, int n) { return s.substr(a, n); }
int StringLen(const string &s) { return (int)s.size(); }
int StringFind(const string &s, const string &x) { auto p = s.find(x); return p == string::npos ? -1 : (int)p; }
bool StringToUpper(string &s) { for (auto &c : s) c = toupper(c); return true; }
int StringSplit(const string &s, char sep, std::vector<string> &out) { out.clear(); std::stringstream ss(s); string x; while (std::getline(ss, x, sep)) out.push_back(x); return (int)out.size(); }
inline const char *cs(const string &s) { return s.c_str(); } inline const char *cs(const char *s) { return s; }
inline int cs(int x) { return x; } inline double cs(double x) { return x; }
template <class... A> string StringFormat(const char *f, const A &...a) { char b[512]; snprintf(b, 512, f, cs(a)...); return b; }
template <class... A> void Print(const A &...a) { STAMPE++; if (!LOG) return; std::ostringstream o; (o << ... << a); struct tm t; time_t x = ORA; gmtime_r(&x, &t); char b[32]; strftime(b, 32, "%Y-%m-%d %H:%M", &t); std::cerr << b << " " << o.str() << "\n"; }
template <class... A> void Comment(const A &...) {}
// date
struct tm tmv(datetime t) { time_t x = t; struct tm r; gmtime_r(&x, &r); return r; }
int TimeHour(datetime t) { return tmv(t).tm_hour; } int TimeMinute(datetime t) { return tmv(t).tm_min; }
int TimeYear(datetime t) { return tmv(t).tm_year + 1900; } int TimeDayOfWeek(datetime t) { return tmv(t).tm_wday; }
datetime StringToTime(const string &s) { struct tm t{}; sscanf(s.c_str(), "%d.%d.%d %d:%d", &t.tm_year, &t.tm_mon, &t.tm_mday, &t.tm_hour, &t.tm_min); t.tm_year -= 1900; t.tm_mon--; return timegm(&t); }
datetime TimeGMT() {   // il server e' New York + 7: GMT = New York + 5 (ora solare) o + 4 (ora legale USA)
  datetime ny = ORA - 7 * 3600; int y = TimeYear(ny);
  auto dom = [&](int mese, int n) { datetime p = StringToTime(std::to_string(y) + "." + std::to_string(mese) + ".01 02:00"); return p + ((7 - TimeDayOfWeek(p)) % 7 + 7 * (n - 1)) * 86400; };
  return ny + ((ny >= dom(3, 2) && ny < dom(11, 1)) ? 4 : 5) * 3600;
}
// serie storiche
const Barra *barra(int per, int i) {
  Simbolo &s = S[CUR];
  if (per == PERIOD_M5) { if (!s.ha5) return nullptr; if (i == 0) return &s.cur5; long k = (long)s.i5 - i; return k >= 0 ? &s.m5[k] : nullptr; }
  if (!s.haD) return nullptr; if (i == 0) return &s.curD; long k = (long)s.id - i; return k >= 0 ? &s.d1[k] : nullptr;
}
#define SERIE(N, F) auto N(const void *, int per, int i) -> decltype(Barra::F) { auto b = barra(per, i); return b ? b->F : 0; }
template <size_t N> void ArrayInitialize(double (&a)[N], double v) { std::fill(a, a + N, v); }
template <size_t N> void ArrayInitialize(int (&a)[N], int v) { std::fill(a, a + N, v); }
SERIE(iTime, t) SERIE(iOpen, o) SERIE(iHigh, h) SERIE(iLow, l) SERIE(iClose, c)
int iBars(const void *, int) { return (int)S[CUR].id + 1; }
double iMA(const void *, int per, int n, int, int, int, int sh) { double x = 0; for (int i = sh; i < sh + n; i++) x += iClose(nullptr, per, i); return x / n; }
double MarketInfo(const string &n, int m) {
  Simbolo &s = sim(n);
  switch (m) { case MODE_TICKSIZE: return std::pow(10.0, -s.digits); case MODE_TICKVALUE: return std::pow(10.0, -s.digits) * s.contratto * fx(s);
    case MODE_LOTSTEP: case MODE_MINLOT: return MINLOT; case MODE_MAXLOT: return 1e6; case MODE_MARGINREQUIRED: return margine(s); case MODE_STOPLEVEL: return STOPLEV; }
  abort();
}
// variabili globali del terminale
bool GlobalVariableCheck(const string &n) { return GV.count(n) > 0; } double GlobalVariableGet(const string &n) { return GV.count(n) ? GV[n] : 0; }
datetime GlobalVariableSet(const string &n, double v) { GV[n] = v; return ORA; } bool GlobalVariableDel(const string &n) { return GV.erase(n) > 0; }
// ordini
int OrdersTotal() { int n = 0; for (auto &o : O) n += o.t1 == 0; return n; }
bool OrderSelect(int i, int modo, int = MODE_TRADES) {
  if (modo == SELECT_BY_TICKET) { if (i < 1 || i > (int)O.size()) return false; SEL = i - 1; return true; }
  int k = 0; for (size_t j = 0; j < O.size(); j++) if (O[j].t1 == 0 && k++ == i) { SEL = (int)j; return true; } return false;
}
string OrderSymbol() { return O[SEL].sym; } int OrderMagicNumber() { return O[SEL].magic; } int OrderType() { return O[SEL].tipo; }
int OrderTicket() { return O[SEL].ticket; } double OrderLots() { return O[SEL].lotti; }
datetime OrderOpenTime() { return O[SEL].scattato ? O[SEL].scattato : O[SEL].t0; } datetime OrderCloseTime() { return O[SEL].t1; }
void chiudi(Ordine &o, double p) { auto &s = sim(o.sym); o.chiusura = p; o.t1 = ORA; o.pnl = (o.tipo == OP_BUY ? p - o.prezzo : o.prezzo - p) * o.lotti * s.contratto * fx(s) - o.swap; CASH += o.pnl; }
int OrderSend(const string &n, int tipo, double lotti, double p, int, double sl, double, const string &c, int magic, datetime, color) {
  Simbolo &s = sim(n);
  auto no = [&](int e) { LASTERR = e; return -1; };
  if (lotti < MINLOT - 1e-12 || std::fabs(lotti / MINLOT - std::round(lotti / MINLOT)) > 1e-6) return no(131);
  double sl_min = STOPLEV * std::pow(10.0, -s.digits);
  if (tipo == OP_BUYSTOP && p - s.ask <= sl_min) return no(130); if (tipo == OP_SELLSTOP && s.bid - p <= sl_min) return no(130);
  if (tipo == OP_BUY && std::fabs(p - s.ask) > 1e-9) return no(138); if (tipo == OP_SELL && std::fabs(p - s.bid) > 1e-9) return no(138);
  if (sl > 0 && (tipo == OP_BUY ? sl >= s.bid : tipo == OP_SELL ? sl <= s.ask : false)) return no(130);
  if (tipo <= OP_SELL && lotti * margine(s) > AccountFreeMargin() + 1e-9) return no(134);
  Ordine o; o.ticket = (int)O.size() + 1; o.tipo = tipo; o.magic = magic; o.sym = n; o.lotti = lotti; o.prezzo = p; o.sl = sl; o.t0 = ORA; o.comm = c;
  if (tipo <= OP_SELL) o.scattato = ORA;
  O.push_back(o); return o.ticket;
}
bool OrderClose(int t, double, double p, int, color) { Ordine &o = O[t - 1]; auto &s = sim(o.sym); if (!aperto(o) || std::fabs(p - (o.tipo == OP_BUY ? s.bid : s.ask)) > 1e-9) { LASTERR = 4108; return false; } chiudi(o, p); return true; }
bool OrderDelete(int t) { Ordine &o = O[t - 1]; if (o.t1 || o.tipo <= OP_SELL) { LASTERR = 4108; return false; } o.t1 = ORA; return true; }

struct EA {
#include "ea.inc"
};

void motore(int k) {  // ordini pendenti e stop loss sul prezzo corrente dello strumento k
  Simbolo &s = S[k];
  for (auto &o : O) {
    if (o.t1 || o.sym != s.nome) continue;
    if (o.tipo == OP_BUYSTOP && s.ask >= o.prezzo - 1e-9) { o.tipo = OP_BUY; o.prezzo = s.gap ? s.ask : o.prezzo; o.scattato = ORA; }
    else if (o.tipo == OP_SELLSTOP && s.bid <= o.prezzo + 1e-9) { o.tipo = OP_SELL; o.prezzo = s.gap ? s.bid : o.prezzo; o.scattato = ORA; }
    if (o.sl > 0 && o.tipo == OP_BUY && s.bid <= o.sl + 1e-9) chiudi(o, s.gap ? s.bid : o.sl);
    else if (o.sl > 0 && o.tipo == OP_SELL && s.ask >= o.sl - 1e-9) chiudi(o, s.gap ? s.ask : o.sl);
  }
}
std::vector<Barra> leggi(const string &f) { std::vector<Barra> v; std::ifstream i(f); if (!i) { std::cerr << "manca " << f << "\n"; exit(1); } string r; Barra b; while (std::getline(i, r)) if (sscanf(r.c_str(), "%lld,%lf,%lf,%lf,%lf", &b.t, &b.o, &b.h, &b.l, &b.c) == 5) v.push_back(b); return v; }

int main(int argc, char **argv) {
  string dir = argv[1]; CASH = atof(argv[2]); double livello = atof(argv[3]); bool sp = atoi(argv[4]); string scen = argc > 5 ? argv[5] : "base";
  LOG = getenv("LOG") != nullptr;
  std::map<string, string> op;   // impostazioni dell'EA diverse da quelle predefinite
  for (int i = 6; i < argc; i++) { string a = argv[i]; size_t u = a.find('='); if (u == string::npos) return 1; op[a.substr(0, u)] = a.substr(u + 1); }
  for (auto &x : op) if (x.first != "simboli" && x.first != "rsi" && x.first != "orb" && x.first != "minuti" && x.first != "stop" && x.first != "trend" && x.first != "lista" && x.first != "minlot" && x.first != "zona" && x.first != "stopb" && x.first != "stopz" && x.first != "media" && x.first != "ue" && x.first != "offset" && x.first != "maxspread" && x.first != "inizio" && x.first != "veloce") { fprintf(stderr, "chiave sconosciuta: %s\n", x.first.c_str()); return 1; }
  if (op.count("minlot")) MINLOT = atof(op["minlot"].c_str());
  auto imposta = [&](EA &e) {
#ifdef EA_TREND
    e.RischioRSI2 = (op.count("rsi") ? atof(op["rsi"].c_str()) : 2.0) * livello;
    e.RischioTrend = (op.count("trend") ? atof(op["trend"].c_str()) : 2.0) * livello;
    e.AttivaRSI2 = e.RischioRSI2 > 0; e.AttivaTrend = e.RischioTrend > 0;
    if (op.count("minuti")) e.MinutiDopoApertura = atoi(op["minuti"].c_str());
#elif defined(EA_ZONA)
    e.RischioB = (op.count("rsi") ? atof(op["rsi"].c_str()) : 2.0) * livello;
    e.RischioZona = (op.count("zona") ? atof(op["zona"].c_str()) : 4.0) * livello;
    e.AttivaB = e.RischioB > 0; e.AttivaZona = e.RischioZona > 0;
    if (op.count("minuti")) e.MinutiDopoApertura = atoi(op["minuti"].c_str());
    if (op.count("stopb")) e.StopEmergenzaB = atof(op["stopb"].c_str());
    if (op.count("stopz")) e.StopEmergenzaZona = atof(op["stopz"].c_str());
    if (op.count("media")) e.UscitaPrezzoMedio = atoi(op["media"].c_str()) != 0;
    if (op.count("ue")) e.ServerOraLegaleUE = atoi(op["ue"].c_str()) != 0;
    if (op.count("offset")) e.OffsetServerNY = atoi(op["offset"].c_str());
    if (op.count("maxspread")) e.MaxSpreadZona = atof(op["maxspread"].c_str());
#else
    e.Livello = livello;
    if (op.count("rsi")) e.RischioRSI2Base = atof(op["rsi"].c_str());
    if (op.count("orb")) e.AttivaORB = atoi(op["orb"].c_str()) != 0;
    if (op.count("minuti")) e.MinutiDopoApertura = atoi(op["minuti"].c_str());
    if (op.count("stop")) e.StopEmergenzaATR = atof(op["stop"].c_str());
#endif
  };
  VIVO = (scen == "riavvii" || scen == "vivo");
  if (scen == "stoplevel") STOPLEV = 200;
  { std::ifstream i(dir + "/" + (op.count("lista") ? op["lista"] : string("simboli.csv"))); string r; while (std::getline(i, r)) { Simbolo s; char n[32], v[8] = ""; double c, mg = 0.05, ct = 1; int d; sscanf(r.c_str(), "%31[^,],%lf,%d,%lf,%lf,%7s", n, &c, &d, &mg, &ct, v); s.nome = n; if (op.count("simboli") && ("+" + op["simboli"] + "+").find("+" + s.nome + "+") == string::npos) continue; s.spread = sp ? c : 0; s.digits = d; s.marg = mg; s.contratto = ct; s.valuta = v[0] ? v : s.nome == "DE30" ? "EUR" : "USD"; s.m5 = leggi(dir + "/" + n + "_5.csv"); s.d1 = leggi(dir + "/" + n + "_D.csv");
      std::ifstream w(dir + "/" + n + "_swap.csv"); while (std::getline(w, r)) { long long t; double l, h; sscanf(r.c_str(), "%lld,%lf,%lf", &t, &l, &h); s.swapL[t] = l; s.swapS[t] = h; } S.push_back(s); } }
  { std::ifstream i(dir + "/eurusd.csv"); string r; while (std::getline(i, r)) { long long t; double x; sscanf(r.c_str(), "%lld,%lf", &t, &x); CAMBI["USD"][t] = x; } }
  { std::ifstream i(dir + "/cambi.csv"); string r; while (std::getline(i, r)) { char v[8]; long long t; double x; sscanf(r.c_str(), "%7[^,],%lld,%lf", v, &t, &x); CAMBI[v][t] = x; } }
  for (auto &s : S) if (s.valuta != "EUR") { if (!CAMBI.count(s.valuta)) { std::cerr << "manca il cambio " << s.valuta << "\n"; return 1; } s.cambio = &CAMBI[s.valuta]; }
  datetime inizio = StringToTime((op.count("inizio") ? op["inizio"] : string("2023.12.11")) + " 00:00");
  std::vector<EA> ea(S.size()); const bool veloce = op.count("veloce");
  struct Ev { datetime t; int k; size_t i; int f; };
  std::vector<Ev> ev;
  for (size_t k = 0; k < S.size(); k++) for (size_t i = 0; i < S[k].m5.size(); i++) for (int f = 0; f < 4; f++) { const int sec[4] = {0, 100, 200, 299}; ev.push_back({S[k].m5[i].t + sec[f], (int)k, i, f}); }
  std::sort(ev.begin(), ev.end(), [](const Ev &a, const Ev &b) { return a.t != b.t ? a.t < b.t : a.k != b.k ? a.k < b.k : a.f < b.f; });
  std::vector<bool> avviato(S.size(), false);
  datetime giornoEq = 0; std::ofstream curva(dir + "/curva_" + scen + ".csv");
  for (auto &e : ev) {
    Simbolo &s = S[e.k]; const Barra &b = s.m5[e.i]; ORA = e.t; CUR = e.k;
    double p = e.f == 0 ? b.o : e.f == 3 ? b.c : ((b.c >= b.o) == (e.f == 1) ? b.l : b.h);
    datetime g = ORA - ORA % 86400;
    if (g != giornoEq) { if (giornoEq && ORA >= inizio) { curva << giornoEq << "," << AccountEquity() << "\n"; } giornoEq = g; }
    if (e.f == 0) {
      s.i5 = e.i; s.ha5 = true; s.cur5 = {b.t, p, p, p, p};
      if (!s.haD || s.curD.t != g) {   // nuova giornata per questo strumento: swap della notte e giornaliere chiuse
        if (s.haD) for (auto &o : O) if (aperto(o) && o.sym == s.nome) { auto &m = o.tipo == OP_BUY ? s.swapL : s.swapS; auto it = m.find(s.curD.t); if (it != m.end()) o.swap += it->second * o.lotti * s.contratto * s.curD.c * fx(s); }
        s.curD = {g, p, p, p, p}; s.haD = true;
        while (s.id < s.d1.size() && s.d1[s.id].t < g) s.id++;
      }
      s.gap = true;
    } else s.gap = false;
    s.cur5.h = std::max(s.cur5.h, p); s.cur5.l = std::min(s.cur5.l, p); s.cur5.c = p; s.curD.h = std::max(s.curD.h, p); s.curD.l = std::min(s.curD.l, p); s.curD.c = p;
    // il grafico (e i dati storici) sono il prezzo medio; con lo spread attivo bid/ask stanno ai due lati
    s.bid = p - s.spread; s.ask = p + s.spread;
    if (ORA < inizio) continue;
    motore(e.k);
    double m = usato();
    if (m > 0 && AccountEquity() < 0.5 * m) { FORZATE++; for (auto &o : O) if (aperto(o)) { auto &q = sim(o.sym); chiudi(o, o.tipo == OP_BUY ? q.bid : q.ask); }
      struct tm t = tmv(ORA); printf("chiusura forzata il %04d-%02d-%02d %02d:%02d (ora del server), conto %.2f\n", t.tm_year + 1900, t.tm_mon + 1, t.tm_mday, t.tm_hour, t.tm_min, AccountEquity()); }
    if (scen == "riavvii" && avviato[e.k] && (e.i * 7 + e.f) % 97 == 0) { ea[e.k] = EA(); imposta(ea[e.k]); ea[e.k].OnInit(); }
    if (scen == "tardi" && TimeHour(ORA) < 19 && !(TimeHour(ORA) < 17)) continue;  // EA spento fra le 10:00 e le 12:00 di New York
    if (!avviato[e.k]) { imposta(ea[e.k]); 
#if !defined(EA_TREND) && !defined(EA_ZONA)
      if (scen == "orb2") ea[e.k].SimboliORB = "NAS,SPX";
#endif
      if (ea[e.k].OnInit() != 0) return 1; avviato[e.k] = true; }
    TRADE_OK = !(scen == "occupato" && (e.i + e.f) % 3);
    if (veloce && (e.f == 1 || e.f == 2)) continue;   // stop e chiusure forzate vengono comunque controllati a ogni prezzo
    ea[e.k].OnTick();
#ifndef EA_TREND
    if (!ea[e.k].g_avvisoOra.empty()) AVVISI++;
#endif
  }
  curva << giornoEq << "," << AccountEquity() << "\n";
  std::ofstream f(dir + "/trade_" + scen + ".csv"); f.precision(12);
  f << "ticket,strat,sym,tipo,lotti,apertura,prezzo,chiusura,prezzo_chiusura,pnl,swap,aperto\n";
  for (auto &o : O) if (o.tipo <= OP_SELL) f << o.ticket << "," << o.comm << "," << o.sym << "," << (o.tipo == OP_BUY ? 1 : -1) << "," << o.lotti << "," << (o.scattato ? o.scattato : o.t0) << "," << o.prezzo << "," << (o.t1 ? o.t1 : ORA) << "," << (o.t1 ? o.chiusura : 0) << "," << (o.t1 ? o.pnl : valore(o) - o.swap) << "," << o.swap << "," << (o.t1 == 0) << "\n";
  printf("scenario=%s livello=%g spread=%d finale=%.2f chiusure_forzate=%d righe_di_log=%d avvisi_offset=%d\n", scen.c_str(), livello, sp, AccountEquity(), FORZATE, STAMPE, AVVISI);
}
