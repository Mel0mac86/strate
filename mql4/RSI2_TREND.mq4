//+------------------------------------------------------------------+
//|                                                 RSI2_TREND.mq4   |
//|  RSI(2) su 11 indici, oro e rame + trend Donchian 55/20 su oro e  |
//|  rame. Solo acquisti, rischio in % del conto a ogni trade         |
//+------------------------------------------------------------------+
//| ATTENZIONE: con il 2% di rischio su 13 strumenti il conto usa     |
//| quasi tutto il margine. Nel backtest il 07/04/2025 scatta una     |
//| chiusura forzata (vedi RSI2_TREND.md). Usarlo solo su conto demo. |
//|                                                                  |
//| Attaccare l'EA, con le stesse impostazioni, a un grafico di:      |
//|   S&P 500, Nasdaq 100, Dow Jones, Russell 2000, DAX,              |
//|   Euro Stoxx 50, IBEX 35, AEX, Nikkei 225, Hong Kong 33,          |
//|   China H-Shares, oro e rame                                      |
//| RSI(2) lavora su tutti, il trend solo su oro e rame.              |
//+------------------------------------------------------------------+
#property copyright "strate - backtest CFD"
#property version   "1.00"
#property strict
#property description "RSI(2) su indici, oro e rame + trend Donchian 55/20 su oro e rame"
#property description "Rischio in % del conto. Solo conto demo: vedi RSI2_TREND.md"

//--- rischio
input string   _Rischio              = "===== Rischio =====";
input double   RischioRSI2           = 2.0;     // RSI(2): rischio a trade su 1 ATR (% del conto)
input double   RischioTrend          = 2.0;     // Trend: rischio a trade su 1 ATR (% del conto)
input double   TolleranzaLottoMinimo = 3.0;     // Lotto minimo accettato se rischia al massimo N volte il previsto
input int      PeriodoATR            = 20;      // ATR (media semplice del true range) per il dimensionamento

//--- RSI(2)
input string   _RSI2                 = "===== RSI(2) mean reversion (giornaliero) =====";
input bool     AttivaRSI2            = true;    // Attiva RSI(2) su questo grafico
input int      PeriodoRSI            = 2;       // Periodo RSI (Wilder)
input double   SogliaRSI             = 10.0;    // Entra se RSI < soglia
input int      SMATrend              = 200;     // ...e chiusura sopra la SMA trend
input int      SMAUscita             = 5;       // Esce quando la chiusura supera questa SMA
input int      MagicRSI2             = 2231201; // Magic number RSI(2)

//--- trend
input string   _Trend                = "===== Trend Donchian (giornaliero) =====";
input bool     AttivaTrend           = true;    // Attiva il trend (solo sui simboli qui sotto)
input string   SimboliTrend          = "XAU,GOLD,XCU,COPPER"; // Il trend lavora solo se il nome del simbolo contiene uno di questi
input int      GiorniIngresso        = 55;      // Entra se la chiusura supera il massimo degli N giorni prima
input int      GiorniUscita          = 20;      // Esce se la chiusura scende sotto il minimo degli N giorni prima
input int      MagicTrend            = 2231202; // Magic number trend

//--- esecuzione
input string   _Esecuzione           = "===== Esecuzione =====";
input int      MinutiDopoApertura    = 0;       // Attesa dopo l'apertura della candela giornaliera prima di agire
input int      MaxRitardoIngresso    = 180;     // Non entrare se sono passati piu' di N minuti dal primo prezzo del giorno
input int      Slippage              = 30;      // Slippage massimo in punti

datetime g_ultimoD1    = 0;       // apertura dell'ultima candela giornaliera vista
bool     g_rsiDaFare   = false;   // segnale della nuova giornata ancora da eseguire
bool     g_trendDaFare = false;
bool     g_segnaleOk   = false;   // segnali calcolati per la giornata in corso
int      g_rsiIeri     = 0;
int      g_rsiOggi     = 0;
int      g_trendIeri   = 0;
int      g_trendOggi   = 0;
double   g_rsi         = 50;
bool     g_trendQui    = false;   // il trend lavora su questo simbolo
string   g_stato       = "";
string   g_ultimoMsg   = "";
datetime g_oraMsg      = 0;

//+------------------------------------------------------------------+
int OnInit()
  {
   if(RischioRSI2 < 0 || RischioTrend < 0 || PeriodoATR < 1 || PeriodoRSI < 1 || SMATrend < 1 || SMAUscita < 1
      || GiorniIngresso < 1 || GiorniUscita < 1 || MagicRSI2 == MagicTrend)
     {
      Print("Parametri non validi");
      return(INIT_PARAMETERS_INCORRECT);
     }
   g_trendQui = AttivaTrend && SimboloInLista(SimboliTrend);
   if(!IsTesting() && !IsDemo())
      Print("ATTENZIONE: conto reale. Nel backtest questa configurazione ha avuto cali di circa l'80% (RSI2_TREND.md)");
   if(CandeleDomenicali())
      Print(Symbol(), " ATTENZIONE: il broker ha candele giornaliere di domenica, i segnali saranno diversi dal backtest");
   EventSetTimer(5);
   Logica();
   return(INIT_SUCCEEDED);
  }

void OnDeinit(const int reason)
  {
   EventKillTimer();
   Comment("");
  }

void OnTick()  { Logica(); }
void OnTimer() { RefreshRates(); Logica(); }

//+------------------------------------------------------------------+
void Logica()
  {
   g_stato = "";
   GestisciGiornata();
   string margine = (AccountMargin() > 0) ? DoubleToString(100.0 * AccountEquity() / AccountMargin(), 0) + "% (al 50% il broker chiude tutto)" : "nessuna posizione";
   Comment("RSI2_TREND  |  rischio a trade: RSI(2) ", DoubleToString(AttivaRSI2 ? RischioRSI2 : 0, 2), "%   trend ",
           DoubleToString(g_trendQui ? RischioTrend : 0, 2), "%",
           "\nConto: ", DoubleToString(AccountEquity(), 2), " ", AccountCurrency(), "   livello di margine: ", margine,
           g_stato);
  }

// lo stesso messaggio si scrive al massimo una volta ogni 5 minuti (gli ordini vengono ritentati a ogni tick)
void Messaggio(string testo)
  {
   if(testo == g_ultimoMsg && TimeCurrent() - g_oraMsg < 300) return;
   g_ultimoMsg = testo;
   g_oraMsg = TimeCurrent();
   Print(Symbol(), " ", testo);
  }

bool SimboloInLista(string lista)
  {
   string nome = Symbol(), pezzi[];
   StringToUpper(nome);
   StringToUpper(lista);
   int n = StringSplit(lista, ',', pezzi);
   for(int i = 0; i < n; i++)
      if(StringLen(pezzi[i]) > 0 && StringFind(nome, pezzi[i]) >= 0) return(true);
   return(false);
  }

//+------------------------------------------------------------------+
//| Dimensionamento: rischio in denaro / perdita per lotto            |
//+------------------------------------------------------------------+
double CalcolaLotti(double rischioSoldi, double distanza)
  {
   if(rischioSoldi <= 0 || distanza <= 0) return(0);
   double tv   = MarketInfo(Symbol(), MODE_TICKVALUE);
   double ts   = MarketInfo(Symbol(), MODE_TICKSIZE);
   double step = MarketInfo(Symbol(), MODE_LOTSTEP);
   double minL = MarketInfo(Symbol(), MODE_MINLOT);
   double maxL = MarketInfo(Symbol(), MODE_MAXLOT);
   if(tv <= 0 || ts <= 0 || step <= 0) return(0);
   double perditaLotto = distanza / ts * tv;
   double lotti = MathFloor(rischioSoldi / perditaLotto / step + 1e-9) * step;
   if(lotti < minL)
     {
      // come nel backtest: il lotto minimo si usa solo se rischia al massimo N volte il previsto
      if(minL * perditaLotto <= TolleranzaLottoMinimo * rischioSoldi)
         lotti = minL;
      else
        {
         Print(Symbol(), ": trade saltato, il lotto minimo rischierebbe ",
               DoubleToString(minL * perditaLotto, 2), " invece di ", DoubleToString(rischioSoldi, 2));
         return(0);
        }
     }
   double margLotto = MarketInfo(Symbol(), MODE_MARGINREQUIRED);
   if(margLotto > 0 && lotti * margLotto > AccountFreeMargin())
     {
      lotti = MathFloor(AccountFreeMargin() / margLotto / step + 1e-9) * step;
      if(lotti < minL)
        {
         Print(Symbol(), ": trade saltato, margine libero insufficiente");
         return(0);
        }
     }
   lotti = MathMin(lotti, maxL);
   int dec = (int)MathMax(0, MathCeil(-MathLog10(step) - 1e-9));
   return(NormalizeDouble(lotti, dec));
  }

//+------------------------------------------------------------------+
//| RSI(2)                                                            |
//+------------------------------------------------------------------+
// ATR come nel backtest: media semplice del true range degli ultimi n giorni chiusi
double ATRSemplice(int shift, int n)
  {
   double s = 0;
   for(int i = shift; i < shift + n; i++)
     {
      double h = iHigh(NULL, PERIOD_D1, i), l = iLow(NULL, PERIOD_D1, i), cp = iClose(NULL, PERIOD_D1, i + 1);
      s += MathMax(h - l, MathMax(MathAbs(h - cp), MathAbs(l - cp)));
     }
   return(s / n);
  }

// Ricostruisce lo stato del segnale (0 = fuori, 1 = dentro) rigiocando la regola sugli ultimi giorni chiusi,
// esattamente come il backtest: se un ingresso viene saltato, non si rientra finche' il segnale non esce e rientra.
// statoIeri = stato dopo la candela 2, statoOggi = stato dopo la candela 1 (l'ultima chiusa).
bool StatoRSI2(int &statoIeri, int &statoOggi, double &rsiUltimo)
  {
   int disponibili = iBars(NULL, PERIOD_D1);
   int n = (int)MathMin(300, disponibili - SMATrend - 2);
   if(n < 50) return(false);
   double up = 0, dn = 0;
   bool init = false;
   int pos = 0;
   statoIeri = 0;
   rsiUltimo = 50;
   for(int i = n; i >= 1; i--)
     {
      double c  = iClose(NULL, PERIOD_D1, i);
      double d  = c - iClose(NULL, PERIOD_D1, i + 1);
      double u  = MathMax(d, 0), w = MathMax(-d, 0);
      if(!init) { up = u; dn = w; init = true; }
      else      { up += (u - up) / PeriodoRSI; dn += (w - dn) / PeriodoRSI; }
      double r  = (dn == 0) ? ((up == 0) ? 50.0 : 100.0) : 100.0 - 100.0 / (1.0 + up / dn);
      double tr = iMA(NULL, PERIOD_D1, SMATrend, 0, MODE_SMA, PRICE_CLOSE, i);
      double ex = iMA(NULL, PERIOD_D1, SMAUscita, 0, MODE_SMA, PRICE_CLOSE, i);
      if(i == 1) statoIeri = pos;
      if(pos == 1 && c > ex)                      pos = 0;
      else if(pos == 0 && r < SogliaRSI && c > tr) pos = 1;
      rsiUltimo = r;
     }
   statoOggi = pos;
   return(true);
  }

// ora del primo prezzo della giornata: la candela D1 e' datata 00:00 anche se lo strumento apre ore dopo (es. il DAX)
datetime PrimoPrezzo(datetime t0)
  {
   datetime primo = 0;
   for(int i = 0; i < 300; i++)
     {
      datetime bt = iTime(NULL, PERIOD_M5, i);
      if(bt == 0 || bt < t0) break;
      primo = bt;
     }
   return(primo > 0 ? primo : t0);
  }

//+------------------------------------------------------------------+
//| Trend Donchian, solo acquisti                                     |
//+------------------------------------------------------------------+
// Come per RSI(2) lo stato si ricostruisce rigiocando la regola sugli ultimi giorni chiusi. Ogni ingresso o uscita
// riallinea lo stato, quindi 300 giorni bastano anche se si parte a trend gia' in corso.
bool StatoTrend(int &statoIeri, int &statoOggi)
  {
   int canale = (int)MathMax(GiorniIngresso, GiorniUscita);
   int n = (int)MathMin(300, iBars(NULL, PERIOD_D1) - canale - 2);
   if(n < 100) return(false);
   int pos = 0;
   statoIeri = 0;
   for(int i = n; i >= 1; i--)
     {
      double c = iClose(NULL, PERIOD_D1, i);
      double massimo = 0, minimo = 0;
      for(int j = i + 1; j <= i + GiorniIngresso; j++)
         massimo = MathMax(massimo, iHigh(NULL, PERIOD_D1, j));
      for(int j = i + 1; j <= i + GiorniUscita; j++)
        {
         double l = iLow(NULL, PERIOD_D1, j);
         if(minimo == 0 || l < minimo) minimo = l;
        }
      if(i == 1) statoIeri = pos;
      if(pos == 1 && c < minimo)  pos = 0;
      if(pos == 0 && c > massimo) pos = 1;
     }
   statoOggi = pos;
   return(true);
  }

//+------------------------------------------------------------------+
//| Esecuzione, uguale per le due strategie                           |
//+------------------------------------------------------------------+
int TicketAperto(int magic)
  {
   for(int i = OrdersTotal() - 1; i >= 0; i--)
      if(OrderSelect(i, SELECT_BY_POS, MODE_TRADES) && OrderSymbol() == Symbol()
         && OrderMagicNumber() == magic && OrderType() == OP_BUY)
         return(OrderTicket());
   return(-1);
  }

// Esegue il segnale della giornata. Ritorna true se per oggi non c'e' piu' niente da fare, false per riprovare al prossimo tick.
bool Esegui(string nome, int magic, double rischioPct, int ieri, int oggi, int minuti)
  {
   int ticket = TicketAperto(magic);
   if(ticket >= 0 && oggi == 0)
     {
      if(!OrderSelect(ticket, SELECT_BY_TICKET)) return(false);
      if(!OrderClose(ticket, OrderLots(), Bid, Slippage, clrRed))
        { Messaggio(nome + ": chiusura fallita, errore " + IntegerToString(GetLastError())); return(false); }
      Print(Symbol(), " ", nome, ": uscita");
      return(true);
     }
   // ingresso solo quando il segnale e' appena passato da fuori a dentro
   if(ticket >= 0 || oggi != 1 || ieri != 0) return(true);
   if(minuti > MaxRitardoIngresso)
     {
      Print(Symbol(), " ", nome, ": ingresso saltato, troppo tempo dall'apertura (", minuti, " minuti)");
      return(true);
     }
   double atr = ATRSemplice(1, PeriodoATR);
   double rischio = AccountEquity() * rischioPct / 100.0;
   double lotti = CalcolaLotti(rischio, atr);
   if(lotti <= 0) return(true);
   int tk = OrderSend(Symbol(), OP_BUY, lotti, Ask, Slippage, 0, 0, nome, magic, 0, clrGreen);
   if(tk < 0) { Messaggio(nome + ": ingresso fallito, errore " + IntegerToString(GetLastError())); return(false); }
   Print(Symbol(), " ", nome, ": acquisto di ", DoubleToString(lotti, 2), " lotti, rischio ", DoubleToString(rischio, 2), " ",
         AccountCurrency(), " su 1 ATR = ", DoubleToString(atr, Digits));
   return(true);
  }

// candele giornaliere di domenica: il broker non usa la chiusura delle 17:00 di New York
bool CandeleDomenicali()
  {
   for(int i = 0; i < 10; i++)
     {
      datetime t = iTime(NULL, PERIOD_D1, i);
      if(t > 0 && TimeDayOfWeek(t) == 0) return(true);
     }
   return(false);
  }

void GestisciGiornata()
  {
   datetime t0 = iTime(NULL, PERIOD_D1, 0);
   if(t0 == 0) return;
   if(t0 != g_ultimoD1) { g_ultimoD1 = t0; g_rsiDaFare = AttivaRSI2; g_trendDaFare = g_trendQui; g_segnaleOk = false; }
   if(!g_segnaleOk)
      g_segnaleOk = (!AttivaRSI2 || StatoRSI2(g_rsiIeri, g_rsiOggi, g_rsi)) && (!g_trendQui || StatoTrend(g_trendIeri, g_trendOggi));
   if(!g_segnaleOk)
     {
      g_stato += "\nStorico giornaliero insufficiente: scorrere indietro il grafico D1";
      return;
     }
   if(AttivaRSI2)
      g_stato += StringFormat("\nRSI(2): RSI %.1f  segnale %s  posizione %s", g_rsi, (g_rsiOggi == 1 ? "dentro" : "fuori"),
                              (TicketAperto(MagicRSI2) >= 0 ? "aperta" : "nessuna"));
   if(g_trendQui)
      g_stato += StringFormat("\nTrend: segnale %s  posizione %s", (g_trendOggi == 1 ? "dentro" : "fuori"),
                              (TicketAperto(MagicTrend) >= 0 ? "aperta" : "nessuna"));
   if(CandeleDomenicali()) g_stato += "\n!!! Candele giornaliere di domenica: segnali diversi dal backtest !!!";
   if(!g_rsiDaFare && !g_trendDaFare) return;
   int minuti = (int)((TimeCurrent() - PrimoPrezzo(t0)) / 60);
   if(minuti < MinutiDopoApertura || !IsTradeAllowed()) return;
   if(g_rsiDaFare)   g_rsiDaFare   = !Esegui("RSI2", MagicRSI2, RischioRSI2, g_rsiIeri, g_rsiOggi, minuti);
   if(g_trendDaFare) g_trendDaFare = !Esegui("TREND", MagicTrend, RischioTrend, g_trendIeri, g_trendOggi, minuti);
  }
//+------------------------------------------------------------------+
