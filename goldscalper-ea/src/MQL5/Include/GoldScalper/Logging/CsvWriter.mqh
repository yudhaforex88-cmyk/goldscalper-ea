//+------------------------------------------------------------------+
//| Passive G0 CSV writer. Logging failure never changes trading.    |
//+------------------------------------------------------------------+
#ifndef GS_CSVWRITER_MQH
#define GS_CSVWRITER_MQH
#include <GoldScalper/Core/Types.mqh>
#include <GoldScalper/Config/Constants.mqh>

int g_gs_log_errors=0;
string g_gs_run_id="";
string g_gs_csv_dir="";

string GS_SafeToken(string value)
  {
   StringReplace(value," ","_");
   StringReplace(value,"/","_");
   StringReplace(value,"\\","_");
   return value;
  }

string GS_CsvVersionedFileName(const string file_name)
  {
   string version=GS_CSV_SCHEMA_G0;
   StringReplace(version,".","_");
   int extension=StringFind(file_name,".csv");
   if(extension<0)
      return file_name+"_v"+version;
   return StringSubstr(file_name,0,extension)+"_v"+version+
          StringSubstr(file_name,extension);
  }

bool GS_CsvHeaderMatches(const string path,const string expected_header)
  {
   int handle=FileOpen(path,FILE_READ|FILE_TXT|FILE_ANSI|FILE_COMMON);
   if(handle==INVALID_HANDLE)
      return false;
   if(FileSize(handle)==0)
     {
      FileClose(handle);
      return true;
     }
   string actual_header=FileReadString(handle);
   FileClose(handle);
   return actual_header==expected_header;
  }

string GS_CsvEscapeField(const string value)
  {
   string escaped=value;
   bool quote_field=(StringFind(value,";")>=0 ||
                     StringFind(value,"\"")>=0 ||
                     StringFind(value,"\r")>=0 ||
                     StringFind(value,"\n")>=0);
   StringReplace(escaped,"\"","\"\"");
   if(quote_field)
      return "\""+escaped+"\"";
   return escaped;
  }

bool GS_CsvWriteRow(const string file_name,const string header,const string row)
  {
   string versioned_name=GS_CsvVersionedFileName(file_name);
   string path=g_gs_csv_dir+"/"+versioned_name;
   if(FileIsExist(path,FILE_COMMON) && !GS_CsvHeaderMatches(path,header))
     {
      g_gs_log_errors++;
      return false;
     }
   int handle=FileOpen(path,FILE_READ|FILE_WRITE|FILE_CSV|FILE_ANSI|FILE_COMMON,';');
   if(handle==INVALID_HANDLE)
     {
      g_gs_log_errors++;
      return false;
     }
   if(FileSize(handle)==0)
      FileWriteString(handle,header+"\r\n");
   FileSeek(handle,0,SEEK_END);
   FileWriteString(handle,row+"\r\n");
   FileFlush(handle);
   FileClose(handle);
   return true;
  }

bool GS_CsvInit(const string run_id)
  {
   g_gs_run_id=GS_SafeToken(run_id);
   g_gs_csv_dir="GoldScalper/";
   g_gs_csv_dir+=(MQLInfoInteger(MQL_TESTER) ? "tester" : "live");
   FolderCreate("GoldScalper",FILE_COMMON);
   FolderCreate(g_gs_csv_dir,FILE_COMMON);
   return true;
  }

bool GS_WriteConfigSnapshot(const Config &cfg,const string symbol,const string timeframe,
                            const string history_source,const string tester_model)
  {
   string header="run_id;schema_version;symbol;timeframe;ea_version;fractal_version;param_hash;logic_hash;constants_hash;fractal_left_h1;fractal_right_h1;fractal_left_m5;fractal_right_m5;min_swing_h1_atr;min_swing_m5_atr;break_buffer_atr;score_threshold;min_rr;sl_buffer_atr;news_sl_factor;history_source;tester_model;broker;server;account_currency;account_trade_mode;account_margin_mode;symbol_digits;point;tick_size;tick_value;param_hash_version";
   string row=GS_CsvEscapeField(g_gs_run_id)+";"+GS_CSV_SCHEMA_G0+";"+
              GS_CsvEscapeField(symbol)+";"+GS_CsvEscapeField(timeframe)+";"+
              GS_CsvEscapeField(cfg.ea_version)+";"+GS_CsvEscapeField(cfg.fractal_version)+";"+
              GS_CsvEscapeField(cfg.param_hash)+";"+
              GS_CsvEscapeField(cfg.logic_hash)+";"+
              GS_CsvEscapeField(cfg.constants_hash)+";"+
              IntegerToString(cfg.fractal_left_h1)+";"+IntegerToString(cfg.fractal_right_h1)+";"+
              IntegerToString(cfg.fractal_left_m5)+";"+IntegerToString(cfg.fractal_right_m5)+";"+
              DoubleToString(cfg.min_swing_h1_atr,2)+";"+
              DoubleToString(cfg.min_swing_m5_atr,2)+";"+
              DoubleToString(cfg.break_buffer_atr,2)+";"+
              IntegerToString(cfg.score_threshold)+";"+
              DoubleToString(cfg.min_rr,2)+";"+
              DoubleToString(cfg.sl_buffer_atr,2)+";"+
              DoubleToString(cfg.news_sl_factor,2)+";"+
              GS_CsvEscapeField(history_source)+";"+GS_CsvEscapeField(tester_model)+";"+
              GS_CsvEscapeField(AccountInfoString(ACCOUNT_COMPANY))+";"+
              GS_CsvEscapeField(AccountInfoString(ACCOUNT_SERVER))+";"+
              GS_CsvEscapeField(AccountInfoString(ACCOUNT_CURRENCY))+";"+
              IntegerToString((int)AccountInfoInteger(ACCOUNT_TRADE_MODE))+";"+
              IntegerToString((int)AccountInfoInteger(ACCOUNT_MARGIN_MODE))+";"+
              IntegerToString((int)SymbolInfoInteger(symbol,SYMBOL_DIGITS))+";"+
              DoubleToString(SymbolInfoDouble(symbol,SYMBOL_POINT),_Digits)+";"+
              DoubleToString(SymbolInfoDouble(symbol,SYMBOL_TRADE_TICK_SIZE),_Digits)+";"+
              DoubleToString(SymbolInfoDouble(symbol,SYMBOL_TRADE_TICK_VALUE),2)+";"+
              GS_CsvEscapeField(GS_PARAM_HASH_VER);
   return GS_CsvWriteRow("config_snapshot.csv",header,row);
  }

bool GS_WriteRunManifest(const Config &cfg,const string symbol,const string period,
                         const string tester_model,const string history_source,
                         const string history_from,const string history_to,
                         const string history_quality_note)
  {
   string header="run_id;schema_version;symbol;period;ea_version;fractal_version;param_hash;logic_hash;constants_hash;tester_model;history_source;history_from;history_to;history_quality_note;history_gap_count;log_errors;param_hash_version";
   string row=GS_CsvEscapeField(g_gs_run_id)+";"+GS_CSV_SCHEMA_G0+";"+
              GS_CsvEscapeField(symbol)+";"+GS_CsvEscapeField(period)+";"+
              GS_CsvEscapeField(cfg.ea_version)+";"+GS_CsvEscapeField(cfg.fractal_version)+";"+
              GS_CsvEscapeField(cfg.param_hash)+";"+
              GS_CsvEscapeField(cfg.logic_hash)+";"+
              GS_CsvEscapeField(cfg.constants_hash)+";"+
              GS_CsvEscapeField(tester_model)+";"+GS_CsvEscapeField(history_source)+";"+
              GS_CsvEscapeField(history_from)+";"+GS_CsvEscapeField(history_to)+";"+
              GS_CsvEscapeField(history_quality_note)+";-1;"+
              IntegerToString(g_gs_log_errors)+";"+
              GS_CsvEscapeField(GS_PARAM_HASH_VER);
   return GS_CsvWriteRow("run_manifest.csv",header,row);
  }

#endif // GS_CSVWRITER_MQH
