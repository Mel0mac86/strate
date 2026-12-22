//+------------------------------------------------------------------+
//|                                                 RSI2_ORB_4x.mq4  |
//|  RSI(2) + ORB 30 minuti, rischio fisso in % del conto, livello 4 |
//+------------------------------------------------------------------+
//| ATTENZIONE: nella verifica sul 2004-2023 questa configurazione a  |
//| livello 4 ha perso soldi in piu' della meta' dei casi (vedi       |
//| REVISIONE.md). Usarla solo su conto demo.                         |
//|                                                                  |
//| Attaccare l'EA, con le stesse impostazioni, a un grafico di:      |
//|   DE30, JP225, NAS100, SPX500, US30                               |
//| RSI(2) lavora su tutti e cinque, l'ORB solo sul Nasdaq 100        |
//| (selezione walk-forward dall'11/12/2026 al 10/06/2027).           |
//+------------------------------------------------------------------+
#property copyright "strate - backtest CFD"
#property version   "2.00"
#property strict
#property description "RSI(2) + Opening Range Breakout 30 minuti"
#property description "Rischio fisso in % del conto. Solo conto demo: vedi REVISIONE.md"

//--- rischio
input string   _Rischio              = "===== Rischio =====";
input double   Livello               = 4.0;     // Livello di rischio (1 = prudente, 2 = medio, 4 = aggressivo)
input double   RischioRSI2Base       = 0.905;   // RSI(2): rischio a trade a livello 1x (% del conto)
input double   RischioORBBase        = 0.784;   // ORB: rischio a trade a livello 1x (% del conto)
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
input int      MaxRitardoIngresso    = 180;     // Non entrare se sono passati piu' di N minuti dal primo prezzo del giorno
input int      MagicRSI2             = 2231101; // Magic number RSI(2)

//--- ORB
input string   _ORB                  = "===== Opening Range Breakout =====";
input bool     AttivaORB             = true;    // Attiva ORB (solo sui simboli qui sotto)
input string   SimboliORB            = "NAS100,US100,USTEC,NDX,NAS"; // L'ORB lavora solo se il nome del simbolo contiene uno di questi
input int      OffsetServerNY        = 7;       // Ore: ora del server meno ora di New York (in inverno)
input bool     ServerOraLegaleUE     = false;   // true se il server cambia l'ora con l'Europa e non con gli USA
input string   InizioRange           = "09:30"; // Inizio del range (ora di New York)
input int      MinutiRange           = 30;      // Durata del range in minuti
input string   OraUscita             = "15:59"; // Chiusura della posizione (ora di New York)
input double   MaxInseguimento       = 0.5;     // Non entrare a mercato se il prezzo e' oltre il range di piu' di N volte la sua ampiezza
input int      MagicORB              = 2231102; // Magic number ORB

//--- esecuzione
input string   _Esecuzione           = "===== Esecuzione =====";
input int      Slippage              = 30;      // Slippage massimo in punti

datetime g_ultimoD1      = 0;     // apertura dell'ultima candela giornaliera vista
bool     g_rsiDaFare     = false; // segnale RSI(2) della nuova giornata ancora da eseguire
bool     g_segnaleOk     = false; // segnale RSI(2) calcolato per la giornata in corso
int      g_segnaleIeri   = 0;
int      g_segnaleOggi   = 0;
double   g_rsi           = 50;
bool     g_orbQui        = false; // l'ORB lavora su questo simbolo
string   g_stato         = "";
string   g_avvisoOra     = "";
string   g_ultimoMsg     = "";
datetime g_oraMsg        = 0;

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
   g_orbQui = AttivaORB && SimboloInLista(SimboliORB);
   if(IsTesting())
     {
      GlobalVariableDel(NomeGV("G")); GlobalVariableDel(NomeGV("B"));
      GlobalVariableDel(NomeGV("S")); GlobalVariableDel(NomeGV("L"));
     }
   if(!IsTesting() && !IsDemo())
      Print("ATTENZIONE: conto reale. Nella verifica 2004-2023 il livello 4 ha perso in piu' della meta' dei casi (REVISIONE.md)");
   EventSetTimer(5);
   Logica();
   return(INIT_SUCCEEDED);
  }

void OnDeinit(const int reason)
  {
   EventKillTimer();
   Comment("");
  }

void OnTick()  { ControllaOffset(); Logica(); }
void OnTimer() { RefreshRates(); Logica(); }

//+------------------------------------------------------------------+
void Logica()
  {
   g_stato = "";
   if(AttivaRSI2) GestisciRSI2();
   if(g_orbQui)   GestisciORB();
   string avviso = (TimeCurrent() >= ScadenzaSelezione) ?
                   "\n!!! Selezione scaduta: aggiornare strumenti e rischi (vedi MQL4.md) !!!" : "";
   Comment("RSI2_ORB_4x  |  livello ", DoubleToString(Livello, 1), "x",
           "\nRischio a trade: RSI(2) ", DoubleToString(RischioRSI2Base * Livello, 2), "%   ORB ",
           DoubleToString(RischioORBBase * Livello, 2), "%   (del conto)",
           "\nConto: ", DoubleToString(AccountEquity(), 2), " ", AccountCurrency(),
           g_stato, g_avvisoOra, avviso);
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
//| Calendario: ora legale, festivi e sedute corte di New York        |
//+------------------------------------------------------------------+
datetime Data(int anno, int mese, int giorno)
  { return(StringToTime(StringFormat("%04d.%02d.%02d 00:00", anno, mese, giorno))); }

// l'n-esimo giorno della settimana dow (0 = domenica) del mese; n = -1: l'ultimo
datetime Nesimo(int anno, int mese, int dow, int n)
  {
   if(n > 0)
     {
      datetime primo = Data(anno, mese, 1);
      return(primo + (((dow - TimeDayOfWeek(primo) + 7) % 7) + 7 * (n - 1)) * 86400);
     }
   datetime ultimo = ((mese == 12) ? Data(anno + 1, 1, 1) : Data(anno, mese + 1, 1)) - 86400;
   return(ultimo - ((TimeDayOfWeek(ultimo) - dow + 7) % 7) * 86400);
  }

bool OraLegaleUSA(datetime t)
  { int y = TimeYear(t); return(t >= Nesimo(y, 3, 0, 2) + 7200 && t < Nesimo(y, 11, 0, 1) + 7200); }
bool OraLegaleUE(datetime t)
  { int y = TimeYear(t); return(t >= Nesimo(y, 3, 0, -1) + 7200 && t < Nesimo(y, 10, 0, -1) + 7200); }

// festivo che cade di sabato -> venerdi' prima, di domenica -> lunedi' dopo
datetime Osservato(datetime g)
  {
   if(TimeDayOfWeek(g) == 6) return(g - 86400);
   if(TimeDayOfWeek(g) == 0) return(g + 86400);
   return(g);
  }

// festivi e chiusure anticipate (13:00) della borsa di New York: il CFD chiude prima delle 16:00, quindi
// una posizione ORB resterebbe aperta. Il backtest non opera in questi giorni.
bool SedutaRidotta(datetime g)
  {
   int y = TimeYear(g), dow = TimeDayOfWeek(g);
   if(g == Osservato(Data(y, 1, 1)) || g == Nesimo(y, 1, 1, 3) || g == Nesimo(y, 2, 1, 3)) return(true);
   if(g == Nesimo(y, 5, 1, -1) || g == Osservato(Data(y, 7, 4)) || g == Nesimo(y, 9, 1, 1)) return(true);
   if(y >= 2022 && g == Osservato(Data(y, 6, 19))) return(true);
   datetime ringraziamento = Nesimo(y, 11, 4, 4);
   if(g == ringraziamento || g == ringraziamento + 86400) return(true);
   if(g == Osservato(Data(y, 12, 25))) return(true);
   // vigilie: seduta corta se cadono fra lunedi' e giovedi'
   if((g == Data(y, 7, 3) || g == Data(y, 12, 24)) && dow >= 1 && dow <= 4) return(true);
   return(false);
  }

// confronta l'offset impostato con quello stimato dall'orologio del PC (solo dal vivo, all'arrivo di un prezzo)
void ControllaOffset()
  {
   if(IsTesting()) return;
   datetime gmt = TimeGMT();
   datetime ny = gmt - 5 * 3600;
   if(OraLegaleUSA(ny)) ny += 3600;
   int stimato = (int)MathRound((double)(TimeCurrent() - ny) / 3600.0);
   int usato = (int)((TimeCurrent() - OraNY(TimeCurrent())) / 3600);
   g_avvisoOra = "";
   if(stimato != usato)
      g_avvisoOra = "\n!!! Offset server - New York: impostato " + IntegerToString(usato) + ", stimato " +
                    IntegerToString(stimato) + ". Controllare OffsetServerNY !!!";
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

void GestisciRSI2()
  {
   datetime t0 = iTime(NULL, PERIOD_D1, 0);
   if(t0 == 0) return;
   if(t0 != g_ultimoD1) { g_ultimoD1 = t0; g_rsiDaFare = true; g_segnaleOk = false; }
   if(!g_segnaleOk) g_segnaleOk = StatoRSI2(g_segnaleIeri, g_segnaleOggi, g_rsi);
   if(!g_segnaleOk)
     {
      g_stato += "\nRSI(2): storico giornaliero insufficiente";
      return;
     }
   int ticket = TicketRSI2();
   g_stato += StringFormat("\nRSI(2): RSI %.1f  segnale %s  posizione %s", g_rsi, (g_segnaleOggi == 1 ? "dentro" : "fuori"),
                           (ticket >= 0 ? "aperta" : "nessuna"));
   if(!g_rsiDaFare) return;
   int minuti = (int)((TimeCurrent() - PrimoPrezzo(t0)) / 60);
   if(minuti < MinutiDopoApertura) return;
   if(!IsTradeAllowed()) return;

   // uscita: chiusura di ieri sopra la SMA di uscita
   if(ticket >= 0 && g_segnaleOggi == 0)
     {
      if(OrderSelect(ticket, SELECT_BY_TICKET))
        {
         if(!OrderClose(ticket, OrderLots(), Bid, Slippage, clrRed))
           { Messaggio("RSI(2): chiusura fallita, errore " + IntegerToString(GetLastError())); return; }
         Print(Symbol(), " RSI(2): uscita, chiusura sopra la SMA", SMAUscita);
        }
      g_rsiDaFare = false;
      return;
     }
   // ingresso: il segnale e' appena passato da fuori a dentro
   if(ticket < 0 && g_segnaleOggi == 1 && g_segnaleIeri == 0)
     {
      if(minuti > MaxRitardoIngresso)
        {
         Print(Symbol(), " RSI(2): ingresso saltato, troppo tempo dall'apertura (", minuti, " minuti)");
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
         if(tk < 0) { Messaggio("RSI(2): ingresso fallito, errore " + IntegerToString(GetLastError())); return; }
         Print(Symbol(), " RSI(2): ingresso long ", DoubleToString(lotti, 2), " lotti, RSI ", DoubleToString(g_rsi, 1),
               ", rischio ", DoubleToString(rischio, 2), " ", AccountCurrency(), " su 1 ATR = ", DoubleToString(atr, Digits));
        }
     }
   g_rsiDaFare = false;
  }

//+------------------------------------------------------------------+
//| ORB                                                               |
//+------------------------------------------------------------------+
int HHMM(string s) { return((int)StringToInteger(StringSubstr(s, 0, 2)) * 60 + (int)StringToInteger(StringSubstr(s, 3, 2))); }
datetime OraNY(datetime t)
  {
   int ore = OffsetServerNY;
   // server sul calendario europeo: per qualche settimana fra marzo e novembre la differenza e' di un'ora in meno
   if(ServerOraLegaleUE)
     {
      datetime ny = t - ore * 3600;
      if(OraLegaleUSA(ny) && !OraLegaleUE(t)) ore -= 1;
     }
   return(t - ore * 3600);
  }
int MinutiNY(datetime t)     { datetime ny = OraNY(t); return(TimeHour(ny) * 60 + TimeMinute(ny)); }
datetime GiornoNY(datetime t){ long ny = (long)OraNY(t); return((datetime)(ny - ny % 86400)); }
// stato della giornata ORB, conservato fra un riavvio e l'altro: G = giorno, L = lotti, B/S = ticket long/short
// (0 = da piazzare, -1 = da non piazzare)
string NomeGV(string cosa)   { return("RSI2ORB_" + Symbol() + "_" + IntegerToString(MagicORB) + "_" + cosa); }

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

// chiude le posizioni e cancella gli ordini pendenti ORB di questo grafico. Ritorna quanti ce n'erano.
int ChiudiORB(bool anchePosizioni)
  {
   int trovati = 0;
   for(int i = OrdersTotal() - 1; i >= 0; i--)
     {
      if(!OrderSelect(i, SELECT_BY_POS, MODE_TRADES)) continue;
      if(OrderSymbol() != Symbol() || OrderMagicNumber() != MagicORB) continue;
      int tipo = OrderType();
      bool ok = true;
      if(tipo == OP_BUYSTOP || tipo == OP_SELLSTOP)
        { trovati++; ok = OrderDelete(OrderTicket()); }
      else if(anchePosizioni && tipo == OP_BUY)
        { trovati++; ok = OrderClose(OrderTicket(), OrderLots(), Bid, Slippage, clrRed); }
      else if(anchePosizioni && tipo == OP_SELL)
        { trovati++; ok = OrderClose(OrderTicket(), OrderLots(), Ask, Slippage, clrRed); }
      if(!ok) Messaggio("ORB: chiusura/cancellazione fallita, errore " + IntegerToString(GetLastError()));
     }
   return(trovati);
  }

// 0 = nessun ordine o ancora pendente, 1 = scattato e aperto, 2 = scattato e gia' chiuso
int StatoOrdine(int ticket, datetime &apertura)
  {
   apertura = 0;
   if(ticket <= 0 || !OrderSelect(ticket, SELECT_BY_TICKET)) return(0);
   if(OrderType() != OP_BUY && OrderType() != OP_SELL) return(0);
   apertura = OrderOpenTime();
   return(OrderCloseTime() == 0 ? 1 : 2);
  }

// il range e' gia' stato rotto da una candela a 5 minuti successiva alla sua fine?
bool GiaRotto(datetime giorno, int fineRange, double hi, double lo)
  {
   for(int i = 0; i < 300; i++)
     {
      datetime bt = iTime(NULL, PERIOD_M5, i);
      if(bt == 0 || GiornoNY(bt) != giorno || MinutiNY(bt) < fineRange) break;
      if(iHigh(NULL, PERIOD_M5, i) >= hi || iLow(NULL, PERIOD_M5, i) <= lo) return(true);
     }
   return(false);
  }

void GestisciORB()
  {
   datetime now = TimeCurrent();
   int m        = MinutiNY(now);
   datetime g   = GiornoNY(now);
   int inizio   = HHMM(InizioRange);
   int fineR    = inizio + MinutiRange;
   int uscita   = HHMM(OraUscita);

   // fuori dalla sessione: nessuna posizione e nessun ordine ORB
   if(m >= uscita || m < inizio)
     {
      if(IsTradeAllowed() && ChiudiORB(true) > 0) Messaggio("ORB: uscita di fine sessione");
      g_stato += "\nORB: fuori sessione";
      return;
     }
   if(SedutaRidotta(g)) { g_stato += "\nORB: festivo o seduta corta a New York, oggi non si opera"; return; }
   if(m < fineR) { g_stato += "\nORB: range in formazione"; return; }
   double hi = 0, lo = 0;
   if(!RangeOggi(g, inizio, hi, lo)) { g_stato += "\nORB: range non disponibile (servono le candele M5)"; return; }
   g_stato += StringFormat("\nORB: range %s - %s", DoubleToString(lo, Digits), DoubleToString(hi, Digits));

   // prima volta oggi (anche se il terminale e' occupato): lotti calcolati una volta sola con il conto di questo momento
   if(!GlobalVariableCheck(NomeGV("G")) || (datetime)GlobalVariableGet(NomeGV("G")) != g)
     {
      double lottiOggi = 0;
      if(m > fineR && GiaRotto(g, fineR, hi, lo))
         Print(Symbol(), " ORB: range gia' rotto prima dell'avvio dell'EA, oggi non si entra");
      else
         lottiOggi = CalcolaLotti(AccountEquity() * RischioORBBase * Livello / 100.0, hi - lo);
      GlobalVariableSet(NomeGV("L"), lottiOggi);
      GlobalVariableSet(NomeGV("B"), lottiOggi > 0 ? 0 : -1);
      GlobalVariableSet(NomeGV("S"), lottiOggi > 0 ? 0 : -1);
      GlobalVariableSet(NomeGV("G"), (double)g);
     }
   double lotti = GlobalVariableGet(NomeGV("L"));
   int tB = (int)GlobalVariableGet(NomeGV("B")), tS = (int)GlobalVariableGet(NomeGV("S"));

   // un trade al giorno: appena uno dei due ordini scatta, l'altro si cancella (OCO)
   datetime oraB = 0, oraS = 0;
   int sB = StatoOrdine(tB, oraB), sS = StatoOrdine(tS, oraS);
   if(sB > 0 || sS > 0)
     {
      if(IsTradeAllowed()) ChiudiORB(false);
      // scattati tutti e due prima della cancellazione: il secondo si chiude subito
      if(sB > 0 && sS > 0 && IsTradeAllowed())
        {
         int secondo = (oraB > oraS || (oraB == oraS && tB > tS)) ? tB : tS;
         if(OrderSelect(secondo, SELECT_BY_TICKET) && OrderCloseTime() == 0
            && !OrderClose(secondo, OrderLots(), (OrderType() == OP_BUY ? Bid : Ask), Slippage, clrRed))
            Messaggio("ORB: chiusura del secondo ordine fallita, errore " + IntegerToString(GetLastError()));
        }
      g_stato += (sB == 1 || sS == 1) ? "  posizione aperta" : "  (trade di oggi gia' fatto)";
      return;
     }
   if(lotti <= 0) { g_stato += "  (oggi nessun trade)"; return; }
   if(!IsTradeAllowed()) return;
   // rottura avvenuta mentre non si poteva operare e prezzo ormai lontano: non si insegue
   double eccesso = MathMax(Ask - hi, lo - Bid);
   if(eccesso > MaxInseguimento * (hi - lo))
     {
      ChiudiORB(false);
      GlobalVariableSet(NomeGV("L"), 0);
      Print(Symbol(), " ORB: prezzo gia' troppo oltre il range, oggi non si entra");
      return;
     }
   double stopLev = MarketInfo(Symbol(), MODE_STOPLEVEL) * Point;

   // lato long. Se il prezzo e' gia' oltre il livello si entra a mercato (come il fill sul gap nel backtest)
   if(tB == 0 && (Ask >= hi || hi - Ask > stopLev))
     {
      bool mercato = (Ask >= hi);
      int tk = OrderSend(Symbol(), mercato ? OP_BUY : OP_BUYSTOP, lotti, mercato ? Ask : Prezzo(hi), Slippage, Prezzo(lo), 0,
                         "ORB", MagicORB, 0, clrBlue);
      if(tk < 0) Messaggio("ORB: ordine long fallito, errore " + IntegerToString(GetLastError()));
      else
        {
         GlobalVariableSet(NomeGV("B"), tk);
         if(mercato) { ChiudiORB(false); if(tS == 0) GlobalVariableSet(NomeGV("S"), -1); return; }
        }
     }
   // lato short
   if(tS == 0 && (Bid <= lo || Bid - lo > stopLev))
     {
      bool mercato = (Bid <= lo);
      int tk = OrderSend(Symbol(), mercato ? OP_SELL : OP_SELLSTOP, lotti, mercato ? Bid : Prezzo(lo), Slippage, Prezzo(hi), 0,
                         "ORB", MagicORB, 0, clrOrange);
      if(tk < 0) Messaggio("ORB: ordine short fallito, errore " + IntegerToString(GetLastError()));
      else
        {
         GlobalVariableSet(NomeGV("S"), tk);
         if(mercato) { ChiudiORB(false); if(tB == 0) GlobalVariableSet(NomeGV("B"), -1); }
        }
     }
  }
//+------------------------------------------------------------------+
