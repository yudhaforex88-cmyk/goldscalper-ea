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
      "8f6200edbb91842b9359b7c8dde58b089fe8b506d05322b72a165f338de2dc5d",
      "1f4363d6ebd239a9a639993c14998f5046bd182511ff96fddfe04a78ec10ce5f",
      "a509e951892208e1f2f00a94d54c8eb983c1438a7dc89f260673743ee3af005f",
      "959dc816b70dfb1d11208bdc06caa5fea2ae8fe046fb474dac773d60464e090a",
      "4169f66b245c7168204da3275550b59cd18782a1184642e4eb46c21f85b2953a"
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
      c.ea_version="0.1.0-b0";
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
