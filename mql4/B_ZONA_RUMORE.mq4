//+------------------------------------------------------------------+
//|                                               B_ZONA_RUMORE.mq4  |
//|  Strategia B (RSI(2) giornaliero) + zona di rumore (intraday)     |
//|  Rischio fisso in % del conto: B 2%, zona di rumore 4%            |
//+------------------------------------------------------------------+
//| Attaccare l'EA, con le stesse impostazioni, a DUE grafici:        |
//|   Nasdaq 100 e S&P 500 (il timeframe non conta)                   |
//|                                                                  |
//| Prima di usarlo controllare OffsetServerNY: con un'ora sbagliata  |
//| la zona di rumore opera nel momento sbagliato.                    |
//| Provarlo in demo. Istruzioni e metriche: B_ZONA_RUMORE.md         |
//+------------------------------------------------------------------+
#property copyright "strate - backtest CFD"
#property version   "1.10"
#property strict
#property description "Strategia B (RSI(2) giornaliero) + zona di rumore su Nasdaq 100 e S&P 500"
#property description "Rischio in % del conto. Provare in demo: vedi B_ZONA_RUMORE.md"

//--- rischio
input string   _Rischio              = "===== Rischio =====";
input double   RischioB              = 2.0;     // Strategia B: rischio a trade su 1 ATR (% del conto)
input double   RischioZona           = 4.0;     // Zona di rumore: rischio a trade su 1 ATR (% del conto)
input double   TolleranzaLottoMinimo = 3.0;     // Lotto minimo accettato se rischia al massimo N volte il previsto
input int      PeriodoATR            = 20;      // ATR giornaliero (media semplice del true range) per i lotti
input string   SimboliAmmessi        = "NAS,US100,USTEC,NDX,NQ100,US500,SPX,SP500,S&P"; // Apre trade solo se il nome del simbolo contiene uno di questi

//--- strategia B
input string   _B                    = "===== Strategia B (giornaliera, solo acquisti) =====";
input bool     AttivaB               = true;    // Attiva la strategia B
input int      PeriodoRSI            = 2;       // Periodo RSI (Wilder)
input double   SogliaRSI             = 15.0;    // Compra se RSI < soglia
input int      SMATrend              = 100;     // ...e chiusura sopra questa media
input double   UscitaRSI             = 70.0;    // Vende quando RSI > soglia
input int      MinutiDopoApertura    = 0;       // Attesa dopo l'apertura della giornata prima di agire
input int      MaxRitardoB           = 180;     // Non entrare se sono passati piu' di N minuti dal primo prezzo del giorno
input double   StopEmergenzaB        = 0.0;     // Stop di emergenza in ATR (0 = nessuno, come nel backtest)
input int      MagicB                = 2231301; // Magic number strategia B

//--- zona di rumore
input string   _Zona                 = "===== Zona di rumore (intraday, acquisti e vendite) =====";
input bool     AttivaZona            = true;    // Attiva la zona di rumore
input double   Moltiplicatore        = 1.5;     // Ampiezza della zona: N volte il movimento medio di quell'ora
input int      GiorniMedia           = 14;      // Sedute usate per il movimento medio
input bool     UscitaPrezzoMedio     = true;    // Esce anche se il prezzo torna oltre il prezzo medio della giornata
input int      OffsetServerNY        = 7;       // Ore: ora del server meno ora di New York (in inverno)
input bool     ServerOraLegaleUE     = false;   // true se il server cambia l'ora con l'Europa e non con gli USA
input int      MaxRitardoZona        = 10;      // Non entrare se sono passati piu' di N minuti dal controllo
input double   MaxSpreadZona         = 0.03;    // Non entrare se lo spread supera questa % del prezzo (0 = nessun limite)
input double   StopEmergenzaZona     = 0.0;     // Stop di emergenza in ATR (0 = nessuno, come nel backtest)
input int      MagicZona             = 2231302; // Magic number zona di rumore

//--- esecuzione
input string   _Esecuzione           = "===== Esecuzione =====";
input int      Slippage              = 30;      // Slippage massimo in punti

// orari di New York in minuti: apertura 9:30, controlli ogni 30 minuti dalle 10:00 alle 15:30, uscita 15:59
#define APERTURA  570
#define CONTROLLI 12
#define USCITA    959
#define CHIUSURA  960

bool     g_simboloOk   = false;   // l'EA puo' aprire trade su questo simbolo
//--- strategia B
datetime g_ultimoD1    = 0;       // apertura dell'ultima candela giornaliera vista
bool     g_bDaFare     = false;   // segnale della nuova giornata ancora da eseguire
bool     g_bOk         = false;   // segnale calcolato per la giornata in corso
int      g_bIeri       = 0;
int      g_bOggi       = 0;
double   g_rsi         = 50;
//--- zona di rumore
datetime g_zGiorno     = 0;       // giorno (New York) a cui si riferiscono media e chiusura di ieri
double   g_media[12];             // movimento medio dall'apertura a ogni controllo
double   g_chiusuraIeri = 0;
datetime g_zProva      = 0;       // ultimo tentativo di leggere lo storico
datetime g_zGiornoFatto = 0;      // ultimo controllo eseguito: giorno e numero
int      g_zFatto      = -1;
int      g_zPrima      = 0;       // segnale prima e dopo l'ultimo controllo (1 = compra, -1 = vendi, 0 = fuori)
int      g_zOggi       = 0;
bool     g_zMedio      = false;   // questo segnale e' gia' stato chiuso dal prezzo medio: si resta fuori finche' non cambia
double   g_zSopra      = 0;
double   g_zSotto      = 0;
//--- messaggi
bool     g_oraSbagliata = false;  // l'ora di New York calcolata non torna con l'orologio del PC
string   g_avvisoOra   = "";
string   g_stato       = "";
string   g_ultimoMsg   = "";
datetime g_oraMsg      = 0;
datetime g_riprova     = 0;       // dopo un ordine rifiutato si aspetta qualche secondo

//+------------------------------------------------------------------+
int OnInit()
  {
   if(RischioB < 0 || RischioZona < 0 || PeriodoATR < 1 || PeriodoRSI < 1 || SMATrend < 1 || GiorniMedia < 1
      || Moltiplicatore <= 0 || StopEmergenzaB < 0 || StopEmergenzaZona < 0 || MagicB == MagicZona)
     {
      Print("Parametri non validi");
      return(INIT_PARAMETERS_INCORRECT);
     }
   g_simboloOk = SimboloInLista(SimboliAmmessi);
   if(!g_simboloOk)
      Print(Symbol(), " ATTENZIONE: simbolo non in SimboliAmmessi, l'EA non apre trade. Se e' il Nasdaq 100 o l'S&P 500 aggiungere il suo nome");
   if(!IsTesting() && !IsDemo())
      Print("ATTENZIONE: conto reale. Provare prima in demo (B_ZONA_RUMORE.md)");
   if(CandeleDomenicali())
      Print(Symbol(), " ATTENZIONE: il broker ha candele giornaliere di domenica, i segnali della strategia B saranno diversi dal backtest");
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
   if(AttivaB)    GestisciB();
   if(AttivaZona) GestisciZona();
   string margine = (AccountMargin() > 0) ? DoubleToString(100.0 * AccountEquity() / AccountMargin(), 0) + "% (al 50% il broker chiude tutto)" : "nessuna posizione";
   Comment("B_ZONA_RUMORE  |  rischio a trade: B ", DoubleToString(AttivaB ? RischioB : 0, 2), "%   zona di rumore ",
           DoubleToString(AttivaZona ? RischioZona : 0, 2), "%",
           "\nConto: ", DoubleToString(AccountEquity(), 2), " ", AccountCurrency(), "   livello di margine: ", margine,
           CapitaleMinimo(), g_stato, g_avvisoOra,
           (g_simboloOk ? "" : "\n!!! Simbolo non in SimboliAmmessi: l'EA non apre trade !!!"));
  }

// conto sotto il quale il lotto minimo del broker rischia troppo e i trade vengono saltati
string CapitaleMinimo()
  {
   double tv = MarketInfo(Symbol(), MODE_TICKVALUE), ts = MarketInfo(Symbol(), MODE_TICKSIZE);
   double atr = ATRSemplice(1, PeriodoATR);
   if(tv <= 0 || ts <= 0 || atr <= 0 || TolleranzaLottoMinimo <= 0) return("");
   double rischioMinimo = MarketInfo(Symbol(), MODE_MINLOT) * atr / ts * tv * 100.0 / TolleranzaLottoMinimo;
   string testo = "\nConto minimo per il lotto minimo:";
   if(AttivaB && RischioB > 0)       testo += "  B " + DoubleToString(rischioMinimo / RischioB, 0);
   if(AttivaZona && RischioZona > 0) testo += "  zona " + DoubleToString(rischioMinimo / RischioZona, 0);
   return(testo + " " + AccountCurrency());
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

// confronta l'offset impostato con quello stimato dall'orologio del PC (solo dal vivo, all'arrivo di un prezzo)
void ControllaOffset()
  {
   if(IsTesting() || !AttivaZona) return;
   datetime gmt = TimeGMT();
   datetime ny = gmt - 5 * 3600;
   if(OraLegaleUSA(ny)) ny += 3600;
   int stimato = (int)MathRound((double)(TimeCurrent() - ny) / 3600.0);
   int usato = (int)((TimeCurrent() - OraNY(TimeCurrent())) / 3600);
   g_oraSbagliata = (stimato != usato);
   g_avvisoOra = "";
   if(g_oraSbagliata)
      g_avvisoOra = "\n!!! Ore fra server e New York: impostate " + IntegerToString(usato) + ", stimate " + IntegerToString(stimato) +
                    ". La zona di rumore non apre trade: correggere OffsetServerNY (o l'orologio del PC) !!!";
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
//| Ordini, uguali per le due strategie                               |
//+------------------------------------------------------------------+
int TicketAperto(int magic)
  {
   for(int i = OrdersTotal() - 1; i >= 0; i--)
      if(OrderSelect(i, SELECT_BY_POS, MODE_TRADES) && OrderSymbol() == Symbol()
         && OrderMagicNumber() == magic && (OrderType() == OP_BUY || OrderType() == OP_SELL))
         return(OrderTicket());
   return(-1);
  }

// 1 = acquisto aperto, -1 = vendita aperta, 0 = nessuna posizione
int Direzione(int magic)
  {
   int ticket = TicketAperto(magic);
   if(ticket < 0 || !OrderSelect(ticket, SELECT_BY_TICKET)) return(0);
   return(OrderType() == OP_BUY ? 1 : -1);
  }

string NomeDirezione(int d) { return(d > 0 ? "acquisto" : (d < 0 ? "vendita" : "nessuna")); }

bool Rifiutato(string testo)
  {
   Messaggio(testo + ", errore " + IntegerToString(GetLastError()));
   g_riprova = TimeCurrent() + 3;
   return(false);
  }

bool Chiudi(string nome, int magic)
  {
   int ticket = TicketAperto(magic);
   if(ticket < 0) return(true);
   if(!OrderSelect(ticket, SELECT_BY_TICKET)) return(false);
   if(!OrderClose(ticket, OrderLots(), (OrderType() == OP_BUY ? Bid : Ask), Slippage, clrRed))
      return(Rifiutato(nome + ": chiusura fallita"));
   Print(Symbol(), " ", nome, ": posizione chiusa");
   return(true);
  }

// Ritorna true se il trade e' aperto o va saltato, false per riprovare al prossimo prezzo.
bool Apri(string nome, int magic, int direzione, double rischioPct, double stopATR)
  {
   double atr = ATRSemplice(1, PeriodoATR);
   double rischio = AccountEquity() * rischioPct / 100.0;
   double lotti = CalcolaLotti(rischio, atr);
   if(lotti <= 0) return(true);
   double prezzo = (direzione > 0) ? Ask : Bid;
   double sl = (stopATR > 0) ? Prezzo(prezzo - direzione * stopATR * atr) : 0;
   int tk = OrderSend(Symbol(), (direzione > 0 ? OP_BUY : OP_SELL), lotti, prezzo, Slippage, sl, 0, nome, magic, 0,
                      (direzione > 0 ? clrGreen : clrOrange));
   if(tk < 0) return(Rifiutato(nome + ": ingresso fallito"));
   Print(Symbol(), " ", nome, ": ", NomeDirezione(direzione), " di ", DoubleToString(lotti, 2), " lotti, rischio ", DoubleToString(rischio, 2),
         " ", AccountCurrency(), " su 1 ATR = ", DoubleToString(atr, Digits));
   return(true);
  }

//+------------------------------------------------------------------+
//| Strategia B                                                       |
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
bool StatoB(int &statoIeri, int &statoOggi, double &rsiUltimo)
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
      if(i == 1) statoIeri = pos;
      if(pos == 1 && r > UscitaRSI)                pos = 0;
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

void GestisciB()
  {
   datetime t0 = iTime(NULL, PERIOD_D1, 0);
   if(t0 == 0) return;
   if(t0 != g_ultimoD1) { g_ultimoD1 = t0; g_bDaFare = true; g_bOk = false; }
   if(!g_bOk) g_bOk = StatoB(g_bIeri, g_bOggi, g_rsi);
   if(!g_bOk) { g_stato += "\nB: storico giornaliero insufficiente, scorrere indietro il grafico D1"; return; }
   int dir = Direzione(MagicB);
   g_stato += StringFormat("\nB: RSI %.1f  segnale %s  posizione %s", g_rsi, (g_bOggi == 1 ? "dentro" : "fuori"), NomeDirezione(dir));
   if(CandeleDomenicali()) g_stato += "\n!!! Candele giornaliere di domenica: segnali B diversi dal backtest !!!";
   if(!g_bDaFare || TimeCurrent() < g_riprova || !IsTradeAllowed()) return;
   int minuti = (int)((TimeCurrent() - PrimoPrezzo(t0)) / 60);
   if(minuti < MinutiDopoApertura) return;

   if(dir != 0 && g_bOggi == 0) { g_bDaFare = !Chiudi("B", MagicB); return; }
   // ingresso solo quando il segnale e' appena passato da fuori a dentro
   if(dir == 0 && g_bOggi == 1 && g_bIeri == 0 && g_simboloOk)
     {
      if(minuti > MaxRitardoB)
         Print(Symbol(), " B: ingresso saltato, troppo tempo dall'apertura (", minuti, " minuti)");
      else if(!Apri("B", MagicB, 1, RischioB, StopEmergenzaB)) return;
     }
   g_bDaFare = false;
  }

//+------------------------------------------------------------------+
//| Zona di rumore                                                    |
//+------------------------------------------------------------------+
int MinutoControllo(int k) { return(APERTURA + 30 * (k + 1)); }

// Movimento medio dall'apertura (in valore assoluto) a ogni controllo nelle ultime GiorniMedia sedute, e chiusura di ieri.
// Le candele si leggono all'indietro: la prima incontrata prima di un controllo e' l'ultima chiusa a quell'ora.
bool PreparaZona(datetime oggi)
  {
   double somma[12], chiusure[12];
   double apertura = 0, ultima = 0, chiusuraIeri = 0;
   int minutoApertura = -1, sedute = 0;
   datetime giorno = 0, piuRecente = 0, piuVecchia = 0;
   ArrayInitialize(somma, 0);
   ArrayInitialize(chiusure, 0);
   int massimo = (GiorniMedia + 10) * 420;
   for(int i = 0; i < massimo && sedute < GiorniMedia; i++)
     {
      datetime bt = iTime(NULL, PERIOD_M5, i);
      datetime g = (bt > 0) ? GiornoNY(bt) : 0;
      int m = (bt > 0) ? MinutiNY(bt) : 0;
      if(bt > 0 && (g >= oggi || m < APERTURA || m >= CHIUSURA)) continue;
      if(g != giorno)
        {
         // seduta completa letta: conta solo se ha la candela delle 9:30
         if(giorno > 0 && minutoApertura == APERTURA)
           {
            for(int k = 0; k < CONTROLLI; k++) somma[k] += MathAbs(chiusure[k] / apertura - 1.0);
            if(sedute == 0) { piuRecente = giorno; chiusuraIeri = ultima; }
            piuVecchia = giorno;
            sedute++;
           }
         if(bt == 0) break;
         giorno = g;
         ultima = iClose(NULL, PERIOD_M5, i);
         ArrayInitialize(chiusure, 0);
        }
      double c = iClose(NULL, PERIOD_M5, i);
      for(int k = 0; k < CONTROLLI; k++)
         if(chiusure[k] == 0 && m < MinutoControllo(k)) chiusure[k] = c;
      apertura = iOpen(NULL, PERIOD_M5, i);
      minutoApertura = m;
     }
   // storico corto o con buchi: meglio non operare che usare una media sbagliata
   if(sedute < GiorniMedia || oggi - piuRecente > 6 * 86400 || oggi - piuVecchia > (GiorniMedia * 2 + 7) * 86400) return(false);
   for(int k = 0; k < CONTROLLI; k++) g_media[k] = somma[k] / sedute;
   g_chiusuraIeri = chiusuraIeri;
   return(true);
  }

// Rigioca la seduta di oggi fino al controllo `ultimo`: cosi' un riavvio o un ingresso saltato non cambiano il segnale.
// Il prezzo medio e' la media di (massimo + minimo + chiusura) / 3 delle candele M5 dalle 9:30 al controllo.
// Dopo un'uscita sul prezzo medio il segnale continua a essere seguito, ma non si rientra finche' non cambia.
bool SegnaleZona(datetime oggi, int ultimo)
  {
   double chiusure[12], somma[12];
   int candele[12];
   double apertura = 0;
   int minutoApertura = -1;
   ArrayInitialize(chiusure, 0);
   ArrayInitialize(somma, 0);
   ArrayInitialize(candele, 0);
   for(int i = 0; i < 400; i++)
     {
      datetime bt = iTime(NULL, PERIOD_M5, i);
      if(bt == 0 || GiornoNY(bt) != oggi) break;
      int m = MinutiNY(bt);
      if(m < APERTURA) break;
      double c = iClose(NULL, PERIOD_M5, i);
      double tipico = (iHigh(NULL, PERIOD_M5, i) + iLow(NULL, PERIOD_M5, i) + c) / 3.0;
      for(int k = 0; k <= ultimo; k++)
        {
         if(m >= MinutoControllo(k)) continue;
         if(chiusure[k] == 0) chiusure[k] = c;
         somma[k] += tipico;
         candele[k]++;
        }
      apertura = iOpen(NULL, PERIOD_M5, i);
      minutoApertura = m;
     }
   if(minutoApertura != APERTURA || apertura <= 0) return(false);
   int pos = 0;
   g_zMedio = false;
   for(int k = 0; k <= ultimo; k++)
     {
      double c = chiusure[k];
      g_zSopra = MathMax(apertura, g_chiusuraIeri) * (1.0 + Moltiplicatore * g_media[k]);
      g_zSotto = MathMin(apertura, g_chiusuraIeri) * (1.0 - Moltiplicatore * g_media[k]);
      g_zPrima = pos;
      if((pos == 1 && c < g_zSopra) || (pos == -1 && c > g_zSotto)) pos = 0;
      if(pos == 0 && c > g_zSopra)      pos = 1;
      else if(pos == 0 && c < g_zSotto) pos = -1;
      // il prezzo medio si guarda dai controlli dopo quello d'ingresso
      if(pos != g_zPrima || pos == 0) g_zMedio = false;
      else if(UscitaPrezzoMedio && candele[k] > 0 && pos * (c - somma[k] / candele[k]) < 0) g_zMedio = true;
     }
   g_zOggi = pos;
   return(true);
  }

void GestisciZona()
  {
   datetime adesso = TimeCurrent();
   datetime oggi = GiornoNY(adesso);
   int m = MinutiNY(adesso);
   int dir = Direzione(MagicZona);
   bool possoOperare = (adesso >= g_riprova && IsTradeAllowed());

   // fuori dalla seduta non resta mai niente di aperto
   if(m < APERTURA || m >= USCITA)
     {
      if(dir != 0 && possoOperare) Chiudi("ZONA", MagicZona);
      g_stato += "\nZona: fuori orario (opera dalle 10:00 alle 15:59 di New York)";
      return;
     }
   if(SedutaRidotta(oggi))
     {
      if(dir != 0 && possoOperare) Chiudi("ZONA", MagicZona);
      g_stato += "\nZona: festivo o seduta corta a New York, oggi non si opera";
      return;
     }
   // una posizione rimasta da un giorno precedente (terminale spento) si chiude subito
   if(dir != 0 && OrderSelect(TicketAperto(MagicZona), SELECT_BY_TICKET) && GiornoNY(OrderOpenTime()) != oggi)
     {
      if(possoOperare) Chiudi("ZONA", MagicZona);
      return;
     }
   if(g_zGiorno != oggi)
     {
      if(g_zProva == 0 || adesso - g_zProva >= 20)
        {
         g_zProva = adesso;
         if(PreparaZona(oggi)) g_zGiorno = oggi;
        }
      if(g_zGiorno != oggi)
        {
         g_stato += "\nZona: storico M5 insufficiente, aprire il grafico M5 e scorrere indietro di un mese";
         return;
        }
     }
   int k = (int)MathMin((m - APERTURA) / 30 - 1, CONTROLLI - 1);
   if(k < 0) { g_stato += "\nZona: primo controllo alle 10:00 di New York"; return; }
   bool nuovo = (g_zGiornoFatto != oggi || g_zFatto != k);
   if(nuovo && !SegnaleZona(oggi, k)) { g_stato += "\nZona: manca la candela M5 delle 9:30, oggi non si opera"; return; }
   g_stato += StringFormat("\nZona: %s - %s  segnale %s%s  posizione %s", DoubleToString(g_zSotto, Digits), DoubleToString(g_zSopra, Digits),
                           NomeDirezione(g_zOggi), (g_zMedio ? " (chiuso dal prezzo medio)" : ""), NomeDirezione(dir));
   if(!nuovo || !possoOperare) return;

   if(dir != 0 && (dir != g_zOggi || g_zMedio))
     {
      if(!Chiudi("ZONA", MagicZona)) return;
      dir = 0;
     }
   // ingresso solo quando il segnale e' cambiato a questo controllo
   if(dir == 0 && g_zOggi != 0 && g_zOggi != g_zPrima && g_simboloOk)
     {
      int ritardo = m - MinutoControllo(k);
      double spread = (Ask > 0) ? 100.0 * (Ask - Bid) / Ask : 0;
      if(ritardo > MaxRitardoZona)
         Print(Symbol(), " ZONA: ingresso saltato, sono passati ", ritardo, " minuti dal controllo");
      else if(g_oraSbagliata)
         Messaggio("ZONA: ingresso saltato, controllare OffsetServerNY");
      else if(MaxSpreadZona > 0 && spread > MaxSpreadZona)
        {
         Messaggio("ZONA: spread troppo alto (" + DoubleToString(spread, 3) + "% del prezzo), si aspetta");
         return;
        }
      else if(!Apri("ZONA", MagicZona, g_zOggi, RischioZona, StopEmergenzaZona)) return;
     }
   g_zGiornoFatto = oggi;
   g_zFatto = k;
  }
//+------------------------------------------------------------------+
