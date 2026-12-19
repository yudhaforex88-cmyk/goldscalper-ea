//+------------------------------------------------------------------+
//| Passive G0 CSV writer. Logging failure never changes trading.    |
//+------------------------------------------------------------------+
#ifndef GS_CSVWRITER_MQH
#define GS_CSVWRITER_MQH
#include <GoldScalper/Core/Types.mqh>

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

bool GS_CsvWriteRow(const string file_name,const string header,const string row)
  {
   string path=g_gs_csv_dir+"/"+file_name;
   int flags=FILE_READ|FILE_WRITE|FILE_CSV|FILE_ANSI|FILE_COMMON;
   int handle=FileOpen(path,flags,';');
   if(handle==INVALID_HANDLE)
     {
      g_gs_log_errors++;
      return false;
     }
   if(FileSize(handle)==0) FileWriteString(handle,header+"\r\n");
   FileSeek(handle,0,SEEK_END);
   FileWriteString(handle,row+"\r\n");
   FileFlush(handle);
   FileClose(handle);
   return true;
  }

bool GS_CsvInit(const string run_id)
  {
   g_gs_run_id=GS_SafeToken(run_id);
   g_gs_csv_dir="GoldScalper/"+(bool)MQLInfoInteger(MQL_TESTER) ? "tester" : "live";
   // Build path without relying on operator precedence.
   g_gs_csv_dir="GoldScalper/";
   g_gs_csv_dir+=(MQLInfoInteger(MQL_TESTER) ? "tester" : "live");
   if(!FolderCreate("GoldScalper",FILE_COMMON) && GetLastError()!=5019) { ResetLastError(); }
   if(!FolderCreate(g_gs_csv_dir,FILE_COMMON) && GetLastError()!=5019) { ResetLastError(); }
   return true;
  }

bool GS_WriteConfigSnapshot(const Config &cfg,const string symbol,const string timeframe,
                            const string logic_hash,const string constants_hash)
  {
   string header="run_id;schema_version;symbol;timeframe;ea_version;fractal_version;param_hash;logic_hash;constants_hash";
   string row=g_gs_run_id+";"+GS_CSV_SCHEMA_G0+";"+symbol+";"+timeframe+";"+
              cfg.ea_version+";"+cfg.fractal_version+";"+cfg.param_hash+";"+
              logic_hash+";"+constants_hash;
   return GS_CsvWriteRow("config_snapshot.csv",header,row);
  }

bool GS_WriteRunManifest(const Config &cfg,const string symbol,const string period,
                         const string tester_model,const string history_source,
                         const string history_from,const string history_to)
  {
   string header="run_id;schema_version;symbol;period;ea_version;fractal_version;param_hash;logic_hash;constants_hash;tester_model;history_source;history_from;history_to;log_errors";
   string row=g_gs_run_id+";"+GS_CSV_SCHEMA_G0+";"+symbol+";"+period+";"+
              cfg.ea_version+";"+cfg.fractal_version+";"+cfg.param_hash+";"+
              cfg.logic_hash+";"+cfg.constants_hash+";"+tester_model+";"+
              history_source+";"+history_from+";"+history_to+";"+IntegerToString(g_gs_log_errors);
   return GS_CsvWriteRow("run_manifest.csv",header,row);
  }

#endif // GS_CSVWRITER_MQH
