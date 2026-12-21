//+------------------------------------------------------------------+
//| Pure helpers: canonical SHA-256 and numeric formatting.          |
//+------------------------------------------------------------------+
#ifndef GS_UTILS_MQH
#define GS_UTILS_MQH
#include <GoldScalper/Config/Constants.mqh>
#include <GoldScalper/Core/Types.mqh>

union GS_DoubleBits
  {
   double value;
   ulong  bits;
  };

bool GS_SHA256(const string payload,string &hex_digest)
  {
   uchar data[],key[],digest[];
   int copied=StringToCharArray(payload,data,0,WHOLE_ARRAY,CP_UTF8);
   if(copied<=1) return false;
   ArrayResize(data,copied-1); // exclude terminating NUL
   if(CryptEncode(CRYPT_HASH_SHA256,data,key,digest)<=0 || ArraySize(digest)!=32)
      return false;
   hex_digest="";
   for(int i=0;i<ArraySize(digest);i++)
      hex_digest+=StringFormat("%02x",(int)digest[i]);
   return true;
  }

string GS_FormatFixed(const double value,const int digits)
  {
   return DoubleToString(value,digits);
  }

// Convert a positive scaled binary64 value to its nearest integer only when
// the IEEE-754 representation is at most one ULP from that integer.
bool GS_ScaledInteger(const double value,const long scale,long &canonical)
  {
   if(!MathIsValidNumber(value) || value<0.0 || scale<=0)
      return false;

   double scaled=value*(double)scale;
   if(!MathIsValidNumber(scaled) || scaled<0.0)
      return false;

   double nearest=MathRound(scaled);
   if(!MathIsValidNumber(nearest) || nearest<0.0 ||
      nearest>=9.2233720368547758e18)
      return false;

   GS_DoubleBits scaled_bits,nearest_bits;
   scaled_bits.value=scaled;
   nearest_bits.value=nearest;
   if((scaled_bits.bits & (((ulong)1)<<63))!=0)
      return false; // reject negative values and negative zero

   // All approved optimized double parameters are non-negative, so the
   // unsigned IEEE-754 bit patterns are monotonically ordered.
   ulong distance=0;
   if(scaled_bits.bits>=nearest_bits.bits)
      distance=scaled_bits.bits-nearest_bits.bits;
   else
      distance=nearest_bits.bits-scaled_bits.bits;

   if(distance>1)
      return false;

   canonical=(long)nearest;
   return true;
  }

bool GS_BuildParamPayload(const Config &cfg,string &payload)
  {
   long min_swing_h1=0;
   long min_swing_m5=0;
   long break_buffer=0;
   long min_rr=0;
   long sl_buffer=0;
   long news_sl=0;

   if(!GS_ScaledInteger(cfg.min_swing_h1_atr,GS_HASH_SCALE_MIN_SWING_H1,min_swing_h1) ||
      !GS_ScaledInteger(cfg.min_swing_m5_atr,GS_HASH_SCALE_MIN_SWING_M5,min_swing_m5) ||
      !GS_ScaledInteger(cfg.break_buffer_atr,GS_HASH_SCALE_BREAK_BUFFER,break_buffer) ||
      !GS_ScaledInteger(cfg.min_rr,GS_HASH_SCALE_MIN_RR,min_rr) ||
      !GS_ScaledInteger(cfg.sl_buffer_atr,GS_HASH_SCALE_SL_BUFFER,sl_buffer) ||
      !GS_ScaledInteger(cfg.news_sl_factor,GS_HASH_SCALE_NEWS_SL_FACTOR,news_sl))
     {
      payload="";
      return false;
     }

   payload="GS-PARAM-HASH-V2\n";
   payload+="FractalLeftH1="+IntegerToString((long)cfg.fractal_left_h1)+"\n";
   payload+="FractalRightH1="+IntegerToString((long)cfg.fractal_right_h1)+"\n";
   payload+="FractalLeftM5="+IntegerToString((long)cfg.fractal_left_m5)+"\n";
   payload+="FractalRightM5="+IntegerToString((long)cfg.fractal_right_m5)+"\n";
   payload+="MinSwingH1Atr="+IntegerToString(min_swing_h1)+"\n";
   payload+="MinSwingM5Atr="+IntegerToString(min_swing_m5)+"\n";
   payload+="BreakBufferAtr="+IntegerToString(break_buffer)+"\n";
   payload+="ScoreThreshold="+IntegerToString((long)cfg.score_threshold)+"\n";
   payload+="MinRR="+IntegerToString(min_rr)+"\n";
   payload+="SLBufferAtr="+IntegerToString(sl_buffer)+"\n";
   payload+="NewsSLFactor="+IntegerToString(news_sl)+"\n";
   return true;
  }

bool GS_CalculateParamHash(const Config &cfg,string &hash)
  {
   string payload="";
   hash="";
   if(!GS_BuildParamPayload(cfg,payload))
      return false;
   return GS_SHA256(payload,hash);
  }

#endif // GS_UTILS_MQH
