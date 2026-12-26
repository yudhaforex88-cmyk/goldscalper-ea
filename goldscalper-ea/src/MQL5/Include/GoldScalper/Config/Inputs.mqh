//+------------------------------------------------------------------+
//| Optimizable inputs and non-optimized provenance metadata.        |
//+------------------------------------------------------------------+
#ifndef GS_INPUTS_MQH
#define GS_INPUTS_MQH

input group "T1a - Fractal"
input int    InpFractalLeftH1  = 5;
input int    InpFractalRightH1 = 2;
input int    InpFractalLeftM5  = 2;
input int    InpFractalRightM5 = 1;

input group "T1b - Zone"
input double InpMinSwingH1Atr  = 0.80;
input double InpMinSwingM5Atr  = 0.30;
input double InpBreakBufferAtr = 0.15;

input group "T2 - Signal"
input int    InpScoreThreshold = 40;
input double InpMinRR          = 0.90;

input group "T3 - Execution"
input double InpSLBufferAtr    = 0.20;
input double InpNewsSLFactor   = 0.50;

input group "Run provenance (not optimized)"
input string InpHistorySource = "MT5_TERMINAL_CACHE";
input string InpTesterModel = "UNSPECIFIED";

#endif // GS_INPUTS_MQH
