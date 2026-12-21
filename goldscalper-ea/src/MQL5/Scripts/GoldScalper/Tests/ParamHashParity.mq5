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
      "61f80ed77835ec98d5258503b8560f469c4304f1d5d3768ed2d8aa53111ffccf",
      "01073f4ef5999d2690116836f5eecaa16025ead178671c91ea354722d16b41c5",
      "d5f38a646ed2492d9169a1609928b6a05366a5eed589f5cb4d6b8f565934c1ea",
      "f4461de56c1b2f8325c9ca7d33ab3fa4b570f90ab5f47c9251222d3ec4e68a14",
      "f6f3e52f6d51ef28916e65aff363edebed2fe4483ead1d024988f886263852c8"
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
      c.constants_hash="CONST_V1";
      c.ea_version="1.1.0";
      c.fractal_version="PF-0.1.0";
      string actual="";
      if(!GS_CalculateParamHash(c,actual) || actual!=expected[i])
        {
         Print("FAIL vector ",i+1," expected=",expected[i]," actual=",actual);
         return;
        }
      Print("PASS vector ",i+1," hash=",actual);
     }
   Print("PASS: all 5 MQL5 SHA-256 golden vectors matched Python.");
  }
