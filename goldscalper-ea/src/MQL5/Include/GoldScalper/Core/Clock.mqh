//+------------------------------------------------------------------+
//| B0 clock interface only. Full GMT/DST/session rules are B1.     |
//+------------------------------------------------------------------+
#ifndef GS_CLOCK_MQH
#define GS_CLOCK_MQH
#include <GoldScalper/Core/Utils.mqh>

datetime GS_NowGMT()
  {
   return TimeGMT();
  }

bool GS_IsNewBar(const string symbol,const ENUM_TIMEFRAMES timeframe,datetime &last_bar)
  {
   datetime current=iTime(symbol,timeframe,0);
   if(current<=0 || current==last_bar) return false;
   last_bar=current;
   return true;
  }

#endif // GS_CLOCK_MQH
