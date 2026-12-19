//+------------------------------------------------------------------+
//| GoldScalper.mq5 - B0 bootstrap and passive G0 telemetry only      |
//+------------------------------------------------------------------+
#property copyright "GoldScalper"
#property version   "0.10"
#property strict

#include <GoldScalper/Config/Inputs.mqh>
#include <GoldScalper/Config/Constants.mqh>
#include <GoldScalper/Core/Types.mqh>
#include <GoldScalper/Core/Utils.mqh>
#include <GoldScalper/Core/Clock.mqh>
#include <GoldScalper/Logging/CsvWriter.mqh>

Config g_config;\ndatetime g_run_started_at=0;

bool GS_LoadConfig()
  {
   g_config.fractal_left_h1=InpFractalLeftH1;
   g_config.fractal_right_h1=InpFractalRightH1;
   g_config.fractal_left_m5=InpFractalLeftM5;
   g_config.fractal_right_m5=InpFractalRightM5;
   g_config.min_swing_h1_atr=InpMinSwingH1Atr;
   g_config.min_swing_m5_atr=InpMinSwingM5Atr;
   g_config.break_buffer_atr=InpBreakBufferAtr;
   g_config.score_threshold=InpScoreThreshold;
   g_config.min_rr=InpMinRR;
   g_config.sl_buffer_atr=InpSLBufferAtr;
   g_config.news_sl_factor=InpNewsSLFactor;
   g_config.ea_version=GS_EA_VERSION;
   g_config.fractal_version=GS_FRACTAL_VERSION;
   if(!GS_SHA256(GS_CONSTANTS_CANONICAL,g_config.constants_hash))
      return false;
   if(!GS_SHA256(GS_LOGIC_CANONICAL,g_config.logic_hash))
      return false;
   return GS_CalculateParamHash(g_config,g_config.param_hash);
  }

int OnInit()
  {
   if(!GS_LoadConfig())
     {
      Print("GoldScalper: failed to calculate configuration hashes.");
      return INIT_FAILED;
     }
   g_run_started_at=TimeCurrent();\n   string run_id=_Symbol+"_"+IntegerToString((int)TimeLocal())+"_"+IntegerToString((int)GetTickCount());
   GS_CsvInit(run_id);
   GS_WriteConfigSnapshot(g_config,_Symbol,EnumToString(_Period),
                          g_config.logic_hash,g_config.constants_hash);
   GS_WriteRunManifest(g_config,_Symbol,EnumToString(_Period),
                       (MQLInfoInteger(MQL_TESTER) ? "MT5_STRATEGY_TESTER" : "LIVE"),
                       "BROKER_TERMINAL","", "");
   Print("GoldScalper B0 initialized. param_hash=",g_config.param_hash);
   return INIT_SUCCEEDED;
  }

void OnDeinit(const int reason)
  {
   // Final manifest captures observed run interval and current log error count.\n   GS_WriteRunManifest(g_config,_Symbol,EnumToString(_Period),\n                       (MQLInfoInteger(MQL_TESTER) ? "MT5_STRATEGY_TESTER" : "LIVE"),\n                       (MQLInfoInteger(MQL_TESTER) ? "STRATEGY_TESTER_HISTORY" : "BROKER_TERMINAL"),\n                       TimeToString(g_run_started_at,TIME_DATE|TIME_MINUTES),\n                       TimeToString(TimeCurrent(),TIME_DATE|TIME_MINUTES));
  }

void OnTick()
  {
   // B0 deliberately contains no trading decisions or order execution.
  }

void OnTimer()
  {
   // Reserved for passive periodic telemetry in later batches.
  }
