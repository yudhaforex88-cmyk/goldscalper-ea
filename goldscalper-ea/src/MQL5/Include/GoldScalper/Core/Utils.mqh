//+------------------------------------------------------------------+
//| Pure helpers: canonical SHA-256 and numeric formatting.          |
//+------------------------------------------------------------------+
#ifndef GS_UTILS_MQH
#define GS_UTILS_MQH
#include <GoldScalper/Core/Types.mqh>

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

string GS_BuildParamPayload(const Config &cfg)
  {
   string p="GS-PARAM-HASH-V1\n";
   p+="FractalLeftH1="+IntegerToString(cfg.fractal_left_h1)+"\n";
   p+="FractalRightH1="+IntegerToString(cfg.fractal_right_h1)+"\n";
   p+="FractalLeftM5="+IntegerToString(cfg.fractal_left_m5)+"\n";
   p+="FractalRightM5="+IntegerToString(cfg.fractal_right_m5)+"\n";
   p+="MinSwingH1Atr="+GS_FormatFixed(cfg.min_swing_h1_atr,2)+"\n";
   p+="MinSwingM5Atr="+GS_FormatFixed(cfg.min_swing_m5_atr,2)+"\n";
   p+="BreakBufferAtr="+GS_FormatFixed(cfg.break_buffer_atr,2)+"\n";
   p+="ScoreThreshold="+IntegerToString(cfg.score_threshold)+"\n";
   p+="MinRR="+GS_FormatFixed(cfg.min_rr,2)+"\n";
   p+="SLBufferAtr="+GS_FormatFixed(cfg.sl_buffer_atr,2)+"\n";
   p+="NewsSLFactor="+GS_FormatFixed(cfg.news_sl_factor,2)+"\n";
   p+="constants_hash="+cfg.constants_hash+"\n";
   p+="ea_version="+cfg.ea_version+"\n";
   p+="fractal_version="+cfg.fractal_version+"\n";
   return p;
  }

bool GS_CalculateParamHash(const Config &cfg,string &hash)
  {
   return GS_SHA256(GS_BuildParamPayload(cfg),hash);
  }

#endif // GS_UTILS_MQH
