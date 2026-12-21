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
      {4,2,2,1,0.70,0.20,0.10,35,0.80,0.15,0.40},
      {5,2,2,1,0.80,0.30,0.15,40,0.90,0.20,0.50},
      {6,3,3,2,1.00,0.40,0.20,45,1.00,0.25,0.60},
      {7,3,3,2,1.50,0.50,0.20,55,1.50,0.50,0.80},
      {4,3,2,2,1.20,0.25,0.10,50,1.20,0.35,0.70}
     };
   string expected[5]=
     {
      "555dfe0d0caafbfd2cb033a91c491349b2517cf7ec97a46a91971663368ba9c0",
      "0f89c29664b88d84bae0c0e7334e4a5bbaf9dc9028e38ed684de9ddaf00b32f7",
      "cbf8ab266adccefbb6b426098d31e34cf52f7cfea0f396f456ab14e7463b0ccc",
      "61b5644b4e62e28668c25a8032615f459ad87def481ee39405fcf6a89a9d0e8e",
      "757560bf6e583eba8d736f7f010e5fdc8a6cd63317c5d5b8f73af949f5d986a1"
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
