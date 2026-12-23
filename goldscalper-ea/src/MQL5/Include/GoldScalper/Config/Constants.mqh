//+------------------------------------------------------------------+
//| Locked strategy constants. Values are not optimization inputs.  |
//+------------------------------------------------------------------+
#ifndef GS_CONSTANTS_MQH
#define GS_CONSTANTS_MQH

#define GS_EA_VERSION       "1.1.0"
#define GS_FRACTAL_VERSION  "PF-0.1.0"
#define GS_CSV_SCHEMA_G0    "1.0"
#include <GoldScalper/Config/ParamHashContract.mqh>
#define GS_PARAM_HASH_VER   GS_PARAM_HASH_VERSION

#define GS_RISK_OP1_PCT     0.5
#define GS_RISK_OP2_PCT     1.0
#define GS_RISK_OP3_PCT     1.5
#define GS_RISK_BASKET_MAX  3.0
#define GS_DAILY_LOCK_PCT   5.0
#define GS_LOG_FLOOR        25
#define GS_CONFIRM_WINDOW_M5 12
#define GS_ZONE_LOCK_H1     12
#define GS_REENTRY_WAIT_M5  6
#define GS_MAX_ZONE_DAY     2
#define GS_MAX_DAY          4
#define GS_OP_MIN_ATR_M5    0.15
#define GS_OP_MIN_SL_D      0.15

// Versioned manifest used as the stable constants fingerprint input.
// Update this string only through the ADR amendment process.
#define GS_CONSTANTS_CANONICAL "GS-CONSTANTS-V1|risk=0.5,1.0,1.5|basket=3.0|daily=5.0|log_floor=25|confirm_m5=12|zone_lock_h1=12|reentry_m5=6|max_zone_day=2|max_day=4|op_atr=0.15|op_sl_d=0.15"
#define GS_LOGIC_CANONICAL     "GS-LOGIC-CONTRACT-V1|ADR-002|2026-12-19"

#endif // GS_CONSTANTS_MQH
