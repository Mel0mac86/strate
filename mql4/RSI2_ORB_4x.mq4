//+------------------------------------------------------------------+
//|                                                 RSI2_ORB_4x.mq4  |
//|  RSI(2) + ORB 30 minuti, rischio fisso in % del conto, livello 4 |
//+------------------------------------------------------------------+
//| Traduzione in MQL4 della configurazione "CAGR massimo" dei        |
//| backtest del repository (vedi MASSIMIZZA_CAGR.md e MQL4.md).      |
//|                                                                  |
//| Attaccare l'EA al grafico di ogni strumento selezionato:          |
//|   RSI(2): DE30, JP225, NAS100, SPX500, US30                       |
//|   ORB:    NAS100, SPX500                                          |
//| (selezione walk-forward valida dall'11/12/2026 al 10/06/2027)     |
//|                                                                  |
//| Non e' una consulenza finanziaria: risultati passati di un        |
//| backtest. Provare prima su conto demo.                            |
//+------------------------------------------------------------------+
#property copyright "strate - backtest CFD"
#property version   "1.00"
#property strict
#property description "RSI(2) + Opening Range Breakout 30 minuti"
#property description "Rischio fisso in % del conto, livello 4x il prudente"

//--- rischio
input string   _Rischio              = "===== Rischio =====";
input double   Livello               = 4.0;     // Livello di rischio (1 = prudente, 2 = medio, 4 = aggressivo)
input double   RischioRSI2Base       = 0.905;   // RSI(2): rischio a trade a livello 1x (% del conto)
input double   RischioORBBase        = 0.394;   // ORB: rischio a trade a livello 1x (% del conto)
input double   TolleranzaLottoMinimo = 3.0;     // Lotto minimo accettato se rischia al massimo N volte il previsto
input datetime ScadenzaSelezione     = D'2027.06.11 00:00'; // Dopo questa data aggiornare strumenti e rischi

//--- RSI(2)
input string   _RSI2                 = "===== RSI(2) mean reversion (giornaliero) =====";
input bool     AttivaRSI2            = true;    // Attiva RSI(2) su questo grafico
input int      PeriodoRSI            = 2;       // Periodo RSI (Wilder)
input double   SogliaRSI             = 10.0;    // Entra se RSI < soglia
input int      SMATrend              = 200;     // ...e chiusura sopra la SMA trend
input int      SMAUscita             = 5;       // Esce quando la chiusura supera questa SMA
input int      PeriodoATR            = 20;      // ATR (media semplice del true range) per il dimensionamento
input double   StopEmergenzaATR      = 0.0;     // Stop di emergenza in ATR (0 = nessuno, come nel backtest)
input int      MinutiDopoApertura    = 0;       // Attesa dopo l'apertura della candela giornaliera prima di agire
input int      MaxRitardoIngresso    = 180;     // Non entrare se sono passati piu' di N minuti dall'apertura
input int      MagicRSI2             = 2231101; // Magic number RSI(2)

//--- ORB
input string   _ORB                  = "===== Opening Range Breakout (solo Nasdaq 100 e S&P 500) =====";
input bool     AttivaORB             = true;    // Attiva ORB su questo grafico
input int      OffsetServerNY        = 7;       // Ore: ora del server meno ora di New York
input string   InizioRange           = "09:30"; // Inizio del range (ora di New York)
input int      MinutiRange           = 30;      // Durata del range in minuti
input string   OraUscita             = "15:59"; // Chiusura della posizione (ora di New York)
input int      MagicORB              = 2231102; // Magic number ORB

//--- esecuzione
input string   _Esecuzione           = "===== Esecuzione =====";
input int      Slippage              = 30;      // Slippage massimo in punti

datetime g_ultimoD1      = 0;     // apertura dell'ultima candela giornaliera vista
bool     g_rsiDaFare     = false; // segnale RSI(2) della nuova giornata ancora da eseguire
double   g_lottiORB      = 0;     // lotti ORB della giornata (calcolati con il conto di inizio sessione)
datetime g_giornoLotti   = 0;
string   g_stato         = "";

//+------------------------------------------------------------------+
int OnInit()
  {
   if(Livello <= 0 || RischioRSI2Base < 0 || RischioORBBase < 0)
     {
      Print("Parametri di rischio non validi");
      return(INIT_PARAMETERS_INCORRECT);
     }
   if(MinutiRange <= 0 || MinutiRange % 5 != 0)
     {
      Print("MinutiRange deve essere un multiplo di 5");
      return(INIT_PARAMETERS_INCORRECT);
     }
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
   if(AttivaRSI2) GestisciRSI2();
   if(AttivaORB)  GestisciORB();
   string avviso = (TimeCurrent() >= ScadenzaSelezione) ?
                   "\n!!! Selezione scaduta: aggiornare strumenti e rischi (vedi MQL4.md) !!!" : "";
   Comment("RSI2_ORB_4x  |  livello ", DoubleToString(Livello, 1), "x",
           "\nRischio a trade: RSI(2) ", DoubleToString(RischioRSI2Base * Livello, 2), "%   ORB ",
           DoubleToString(RischioORBBase * Livello, 2), "%   (del conto)",
           "\nConto: ", DoubleToString(AccountEquity(), 2), " ", AccountCurrency(),
           g_stato, avviso);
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

double Prezzo(double p)
  {
   double ts = MarketInfo(Symbol(), MODE_TICKSIZE);
   if(ts > 0) p = MathRound(p / ts) * ts;
   return(NormalizeDouble(p, Digits));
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

int TicketRSI2()
  {
   for(int i = OrdersTotal() - 1; i >= 0; i--)
      if(OrderSelect(i, SELECT_BY_POS, MODE_TRADES) && OrderSymbol() == Symbol()
         && OrderMagicNumber() == MagicRSI2 && OrderType() == OP_BUY)
         return(OrderTicket());
   return(-1);
  }

void GestisciRSI2()
  {
   datetime t0 = iTime(NULL, PERIOD_D1, 0);
   if(t0 == 0) return;
   if(t0 != g_ultimoD1) { g_ultimoD1 = t0; g_rsiDaFare = true; }

   int ieri = 0, oggi = 0;
   double r = 0;
   if(!StatoRSI2(ieri, oggi, r))
     {
      g_stato += "\nRSI(2): storico giornaliero insufficiente";
      return;
     }
   int ticket = TicketRSI2();
   g_stato += StringFormat("\nRSI(2): RSI %.1f  segnale %s  posizione %s", r, (oggi == 1 ? "dentro" : "fuori"),
                           (ticket >= 0 ? "aperta" : "nessuna"));
   if(!g_rsiDaFare) return;
   int minuti = (int)((TimeCurrent() - t0) / 60);
   if(minuti < MinutiDopoApertura) return;
   if(!IsTradeAllowed()) return;

   // uscita: chiusura di ieri sopra la SMA di uscita
   if(ticket >= 0 && oggi == 0)
     {
      if(OrderSelect(ticket, SELECT_BY_TICKET))
        {
         if(!OrderClose(ticket, OrderLots(), Bid, Slippage, clrRed))
           { Print("RSI(2): chiusura fallita, errore ", GetLastError()); return; }
         Print("RSI(2): uscita, chiusura sopra la SMA", SMAUscita);
        }
      g_rsiDaFare = false;
      return;
     }
   // ingresso: il segnale e' appena passato da fuori a dentro
   if(ticket < 0 && oggi == 1 && ieri == 0)
     {
      if(minuti > MaxRitardoIngresso)
        {
         Print("RSI(2): ingresso saltato, troppo tempo dall'apertura (", minuti, " minuti)");
         g_rsiDaFare = false;
         return;
        }
      double atr = ATRSemplice(1, PeriodoATR);
      double rischio = AccountEquity() * RischioRSI2Base * Livello / 100.0;
      double lotti = CalcolaLotti(rischio, atr);
      if(lotti > 0)
        {
         double sl = (StopEmergenzaATR > 0) ? Prezzo(Ask - StopEmergenzaATR * atr) : 0;
         int tk = OrderSend(Symbol(), OP_BUY, lotti, Ask, Slippage, sl, 0, "RSI2", MagicRSI2, 0, clrGreen);
         if(tk < 0) { Print("RSI(2): ingresso fallito, errore ", GetLastError()); return; }
         Print("RSI(2): ingresso long ", DoubleToString(lotti, 2), " lotti, RSI ", DoubleToString(r, 1),
               ", rischio ", DoubleToString(rischio, 2), " ", AccountCurrency(), " su 1 ATR = ", DoubleToString(atr, Digits));
        }
     }
   g_rsiDaFare = false;
  }

//+------------------------------------------------------------------+
//| ORB                                                               |
//+------------------------------------------------------------------+
int HHMM(string s) { return((int)StringToInteger(StringSubstr(s, 0, 2)) * 60 + (int)StringToInteger(StringSubstr(s, 3, 2))); }
datetime OraNY(datetime t)   { return(t - OffsetServerNY * 3600); }
int MinutiNY(datetime t)     { datetime ny = OraNY(t); return(TimeHour(ny) * 60 + TimeMinute(ny)); }
datetime GiornoNY(datetime t){ long ny = (long)OraNY(t); return((datetime)(ny - ny % 86400)); }
string NomeGV()              { return("RSI2ORB_" + Symbol() + "_" + IntegerToString(MagicORB)); }

// range della giornata: candele a 5 minuti con ora di New York in [inizio, inizio + MinutiRange)
bool RangeOggi(datetime giorno, int inizio, double &hi, double &lo)
  {
   hi = -1; lo = -1;
   int conta = 0;
   for(int i = 0; i < 300; i++)
     {
      datetime bt = iTime(NULL, PERIOD_M5, i);
      if(bt == 0) break;
      if(GiornoNY(bt) < giorno) break;
      if(GiornoNY(bt) != giorno) continue;
      int m = MinutiNY(bt);
      if(m < inizio || m >= inizio + MinutiRange) continue;
      double h = iHigh(NULL, PERIOD_M5, i), l = iLow(NULL, PERIOD_M5, i);
      if(hi < 0 || h > hi) hi = h;
      if(lo < 0 || l < lo) lo = l;
      conta++;
     }
   return(conta >= MinutiRange / 5 && hi > lo);
  }

void ContaORB(int &pos, int &buyStop, int &sellStop)
  {
   pos = 0; buyStop = 0; sellStop = 0;
   for(int i = OrdersTotal() - 1; i >= 0; i--)
     {
      if(!OrderSelect(i, SELECT_BY_POS, MODE_TRADES)) continue;
      if(OrderSymbol() != Symbol() || OrderMagicNumber() != MagicORB) continue;
      if(OrderType() == OP_BUY || OrderType() == OP_SELL) pos++;
      else if(OrderType() == OP_BUYSTOP) buyStop++;
      else if(OrderType() == OP_SELLSTOP) sellStop++;
     }
  }

void ChiudiORB(bool anchePosizioni)
  {
   for(int i = OrdersTotal() - 1; i >= 0; i--)
     {
      if(!OrderSelect(i, SELECT_BY_POS, MODE_TRADES)) continue;
      if(OrderSymbol() != Symbol() || OrderMagicNumber() != MagicORB) continue;
      int tipo = OrderType();
      bool ok = true;
      if(tipo == OP_BUYSTOP || tipo == OP_SELLSTOP)
         ok = OrderDelete(OrderTicket());
      else if(anchePosizioni && tipo == OP_BUY)
         ok = OrderClose(OrderTicket(), OrderLots(), Bid, Slippage, clrRed);
      else if(anchePosizioni && tipo == OP_SELL)
         ok = OrderClose(OrderTicket(), OrderLots(), Ask, Slippage, clrRed);
      if(!ok) Print("ORB: chiusura/cancellazione fallita, errore ", GetLastError());
     }
  }

void GestisciORB()
  {
   datetime now = TimeCurrent();
   int m        = MinutiNY(now);
   datetime g   = GiornoNY(now);
   int inizio   = HHMM(InizioRange);
   int fineR    = inizio + MinutiRange;
   int uscita   = HHMM(OraUscita);
   int pos = 0, bs = 0, ss = 0;
   ContaORB(pos, bs, ss);

   // fuori dalla sessione: nessuna posizione e nessun ordine ORB
   if(m >= uscita || m < inizio)
     {
      if(pos + bs + ss > 0 && IsTradeAllowed()) { ChiudiORB(true); Print("ORB: uscita di fine sessione"); }
      g_stato += "\nORB: fuori sessione";
      return;
     }
   if(m < fineR) { g_stato += "\nORB: range in formazione"; return; }

   // un trade al giorno: quando uno dei due ordini scatta, l'altro si cancella (OCO)
   if(pos > 0)
     {
      if(bs + ss > 0 && IsTradeAllowed()) ChiudiORB(false);
      g_stato += "\nORB: posizione aperta";
      return;
     }
   double hi = 0, lo = 0;
   if(!RangeOggi(g, inizio, hi, lo)) { g_stato += "\nORB: range non disponibile (servono le candele M5)"; return; }
   g_stato += StringFormat("\nORB: range %s - %s", DoubleToString(lo, Digits), DoubleToString(hi, Digits));

   // "iniziato" = oggi e' gia' stato piazzato almeno un ordine. Se non resta nessun ordine pendente e nessuna
   // posizione, il trade del giorno e' gia' stato fatto (oppure saltato): non si rientra.
   bool iniziato = GlobalVariableCheck(NomeGV()) && (datetime)GlobalVariableGet(NomeGV()) == g;
   if(iniziato && bs + ss == 0) { g_stato += "  (trade di oggi gia' fatto)"; return; }
   if(!IsTradeAllowed()) return;

   // lotti calcolati una volta al giorno con il conto di inizio sessione
   if(g_giornoLotti != g)
     {
      g_lottiORB = CalcolaLotti(AccountEquity() * RischioORBBase * Livello / 100.0, hi - lo);
      g_giornoLotti = g;
     }
   if(g_lottiORB <= 0) { GlobalVariableSet(NomeGV(), (double)g); return; }
   double stopLev = MarketInfo(Symbol(), MODE_STOPLEVEL) * Point;

   // lato long
   if(bs == 0)
     {
      if(Ask >= hi)
        {
         // il prezzo e' gia' oltre il massimo del range: ingresso a mercato (come il fill sul gap nel backtest)
         int tk = OrderSend(Symbol(), OP_BUY, g_lottiORB, Ask, Slippage, Prezzo(lo), 0, "ORB", MagicORB, 0, clrBlue);
         if(tk >= 0) { GlobalVariableSet(NomeGV(), (double)g); ChiudiORB(false); return; }
         Print("ORB: buy fallito, errore ", GetLastError());
        }
      else if(hi - Ask > stopLev)
        {
         int tk = OrderSend(Symbol(), OP_BUYSTOP, g_lottiORB, Prezzo(hi), Slippage, Prezzo(lo), 0, "ORB", MagicORB, 0, clrBlue);
         if(tk >= 0) GlobalVariableSet(NomeGV(), (double)g);
         else Print("ORB: buy stop fallito, errore ", GetLastError());
        }
     }
   // lato short
   if(ss == 0)
     {
      if(Bid <= lo)
        {
         int tk = OrderSend(Symbol(), OP_SELL, g_lottiORB, Bid, Slippage, Prezzo(hi), 0, "ORB", MagicORB, 0, clrOrange);
         if(tk >= 0) { GlobalVariableSet(NomeGV(), (double)g); ChiudiORB(false); return; }
         Print("ORB: sell fallito, errore ", GetLastError());
        }
      else if(Bid - lo > stopLev)
        {
         int tk = OrderSend(Symbol(), OP_SELLSTOP, g_lottiORB, Prezzo(lo), Slippage, Prezzo(hi), 0, "ORB", MagicORB, 0, clrOrange);
         if(tk >= 0) GlobalVariableSet(NomeGV(), (double)g);
         else Print("ORB: sell stop fallito, errore ", GetLastError());
        }
     }
  }
//+------------------------------------------------------------------+
