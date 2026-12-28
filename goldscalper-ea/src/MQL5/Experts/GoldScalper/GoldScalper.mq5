//+------------------------------------------------------------------+
//| GoldScalper.mq5 - B0 bootstrap and passive G0 telemetry only      |
//+------------------------------------------------------------------+
#property copyright "GoldScalper"
#property version   "1.100"
#property strict

#include <GoldScalper/Config/Inputs.mqh>
#include <GoldScalper/Config/Constants.mqh>
#include <GoldScalper/Core/Types.mqh>
#include <GoldScalper/Core/Utils.mqh>
#include <GoldScalper/Core/Clock.mqh>
#include <GoldScalper/Logging/CsvWriter.mqh>

Config g_config;
datetime g_run_started_at=0;
bool g_initialized=false;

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
   if(!GS_SHA256(GS_CONSTANTS_CANONICAL,g_config.constants_hash)) return false;
   if(!GS_SHA256(GS_LOGIC_CANONICAL,g_config.logic_hash)) return false;
   return GS_CalculateParamHash(g_config,g_config.param_hash);
  }

int OnInit()
  {
   g_initialized=false;
   if(!GS_LoadConfig())
     {
      Print("GoldScalper: configuration hash rejected; check optimized input values.");
      PrintFormat("Rejected candidate inputs: InpMinSwingH1Atr=%.17g, InpMinSwingM5Atr=%.17g, InpBreakBufferAtr=%.17g, InpMinRR=%.17g, InpSLBufferAtr=%.17g, InpNewsSLFactor=%.17g",
                  InpMinSwingH1Atr,InpMinSwingM5Atr,InpBreakBufferAtr,InpMinRR,InpSLBufferAtr,InpNewsSLFactor);
      return INIT_FAILED;
     }
   g_run_started_at=TimeCurrent();
   string run_id=_Symbol+"_"+IntegerToString((int)TimeLocal())+"_"+
                 IntegerToString((int)GetTickCount());
   bool csv_ready=GS_CsvInit(run_id);
   if(!csv_ready)
      PrintFormat("GoldScalper: CSV initialization failed (log_errors=%d); continuing with telemetry degraded.",
                  g_gs_log_errors);

   bool snapshot_written=GS_WriteConfigSnapshot(g_config,_Symbol,EnumToString(_Period),
                                                 InpHistorySource,(MQLInfoInteger(MQL_TESTER) ? InpTesterModel : "LIVE"));
   if(!snapshot_written)
      PrintFormat("GoldScalper: config snapshot write failed (log_errors=%d); continuing with telemetry degraded.",
                  g_gs_log_errors);
   g_initialized=true;
   Print("GoldScalper B0 initialized. param_hash_version=",GS_PARAM_HASH_VER,
         " param_hash=",g_config.param_hash);
   return INIT_SUCCEEDED;
  }

void OnDeinit(const int reason)
  {
   if(!g_initialized) return;
   if(!GS_WriteRunManifest(g_config,_Symbol,EnumToString(_Period),
                          (MQLInfoInteger(MQL_TESTER) ? InpTesterModel : "LIVE"),
                          InpHistorySource,
                          TimeToString(g_run_started_at,TIME_DATE|TIME_MINUTES),
                          TimeToString(TimeCurrent(),TIME_DATE|TIME_MINUTES),
                          "NOT_ASSESSED_B0"))
      PrintFormat("GoldScalper: run manifest write failed (log_errors=%d).",g_gs_log_errors);
   g_initialized=false;
  }

void OnTick()
  {
   // B0 deliberately contains no trading decisions or order execution.
  }

void OnTimer()
  {
   // Reserved for passive periodic telemetry in later batches.
  }
