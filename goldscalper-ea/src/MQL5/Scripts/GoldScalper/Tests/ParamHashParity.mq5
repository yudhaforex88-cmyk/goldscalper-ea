//+------------------------------------------------------------------+
//| ParamHashParity.mq5 - five golden vectors shared with Python     |
//+------------------------------------------------------------------+
#property strict
#property script_show_inputs
#include <GoldScalper/Core/Types.mqh>
#include <GoldScalper/Core/Utils.mqh>

void OnStart()
  {
   double v[5][11]=
     {
      GS_HASH_VECTOR_01_VALUES,
      GS_HASH_VECTOR_02_VALUES,
      GS_HASH_VECTOR_03_VALUES,
      GS_HASH_VECTOR_04_VALUES,
      GS_HASH_VECTOR_05_VALUES
     };
   string expected[5]=
     {
      GS_HASH_VECTOR_01_EXPECTED,
      GS_HASH_VECTOR_02_EXPECTED,
      GS_HASH_VECTOR_03_EXPECTED,
      GS_HASH_VECTOR_04_EXPECTED,
      GS_HASH_VECTOR_05_EXPECTED
     };
   for(int i=0;i<5;i++)
     {
      Config c;
      c.fractal_left_h1=(int)v[i][0];
      c.fractal_right_h1=(int)v[i][1];
      c.fractal_left_m5=(int)v[i][2];
      c.fractal_right_m5=(int)v[i][3];
      c.min_swing_h1_atr=v[i][4];
      c.min_swing_m5_atr=v[i][5];
      c.break_buffer_atr=v[i][6];
      c.score_threshold=(int)v[i][7];
      c.min_rr=v[i][8];
      c.sl_buffer_atr=v[i][9];
      c.news_sl_factor=v[i][10];
      c.constants_hash="IGNORED_BY_PARAM_HASH_V2";
      c.ea_version="9.9.9";
      c.fractal_version="PF-9.9.9";
      string actual="";
      if(!GS_CalculateParamHash(c,actual) || actual!=expected[i])
        {
         Print("FAIL vector ",i+1," expected=",expected[i]," actual=",actual);
         return;
        }
      Print("PASS vector ",i+1," hash=",actual);
     }
   long canonical=0;
   if(!GS_ScaledInteger(0.14,100,canonical) || canonical!=14)
     {
      Print("FAIL one-ULP boundary: expected canonical=14 actual=",canonical);
      return;
     }
   if(GS_ScaledInteger(0.14000000000000003,100,canonical))
     {
      Print("FAIL greater-than-one-ULP value was accepted");
      return;
     }
   if(GS_ScaledInteger(-0.0,100,canonical))
     {
      Print("FAIL negative zero was accepted");
      return;
     }
   Print("PASS: all 5 V2 SHA-256 vectors and ULP boundaries matched Python.");
  }
