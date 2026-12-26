//+------------------------------------------------------------------+
//| Types.mqh - shared contracts only; no trading decisions          |
//+------------------------------------------------------------------+
#ifndef GS_TYPES_MQH
#define GS_TYPES_MQH

enum ZoneStatus { ZONE_UTUH=0, ZONE_TERTEMBUS=1, ZONE_INVALID=2 };
enum Mode { MODE_NONE=0, MODE_BOUNCE=1, MODE_TREND=2 };
enum BasketState { BASKET_IDLE=0, BASKET_OP1_ACTIVE, BASKET_OP2_ACTIVE, BASKET_OP3_ACTIVE, BASKET_BE_ACTIVE, BASKET_CLOSED };
enum GuardCode
  {
   GUARD_DAILY_LOCK=1, GUARD_FRIDAY_CLOSE=2, GUARD_NEWS_BLOCK=3,
   GUARD_SESSION_OFF=4, GUARD_SPREAD_WIDE=5, GUARD_MARGIN_LOW=6
  };
enum RejectReason
  {
   REJECT_NONE=0, NO_ZONE, REJECT_ZONE_INVALID, MODE_NONE_REASON, SCORE_BELOW,
   NO_PATTERN, WINDOW_EXPIRED, CONFLICT_FARTHER_ZONE, BASKET_ACTIVE_REASON,
   OPPOSITE_BASKET, REENTRY_COOLDOWN, REENTRY_LIMIT_ZONE, REENTRY_LIMIT_DAY,
   RR_BELOW_MIN, SIGNAL_EXPIRED, LOT_BELOW_MIN, REJECT_GUARD_DAILY_LOCK,
   REJECT_GUARD_FRIDAY_CLOSE, REJECT_GUARD_NEWS_BLOCK, REJECT_GUARD_SESSION_OFF,
   REJECT_GUARD_SPREAD_WIDE, REJECT_GUARD_MARGIN_LOW
  };
enum ExitReason
  {
   EXIT_NONE=0, EXIT_SL, EXIT_TP, EXIT_BE, EXIT_DAILY_FLATTEN,
   EXIT_FRIDAY_CLOSE, EXIT_NEWS_TIGHTEN, EXIT_ZONE_INVALID
  };

struct Zone
  {
   string       zone_id;
   string       symbol;
   ENUM_TIMEFRAMES timeframe;
   datetime     pivot_time;
   double       low;
   double       high;
   ZoneStatus   status;
   int          touches;
  };

struct Signal
  {
   string       signal_id;
   string       zone_id;
   datetime     bar_time;
   Mode         mode;
   int          direction;
   string       score_profile;
   double       score;
   double       score_component_1;
   double       score_component_2;
   double       score_component_3;
   double       score_component_4;
   string       pattern;
   bool         accepted;
   RejectReason reject_reason;
  };

struct GateDecision
  {
   bool   approved;
   uint   guard_mask;
   GuardCode first_guard;
   double lot;
   double risk_target_pct;
   double risk_realized_pct;
   double margin_used_pct;
   string request_hash;
  };

struct OrderResult
  {
   ulong  ticket;
   double fill_price;
   double slippage;
   uint   retcode;
   double commission;
  };

struct EquityState
  {
   double peak;
   double dd_pct;
   double dd_multiplier;
   double day_start_equity;
   bool   daily_lock;
  };

struct AccountProfile
  {
   string name;
   double volume_min;
   double volume_max;
   double volume_step;
   double commission_per_lot;
   double margin_factor;
  };

struct Config
  {
   int    fractal_left_h1;
   int    fractal_right_h1;
   int    fractal_left_m5;
   int    fractal_right_m5;
   double min_swing_h1_atr;
   double min_swing_m5_atr;
   double break_buffer_atr;
   int    score_threshold;
   double min_rr;
   double sl_buffer_atr;
   double news_sl_factor;
   string ea_version;
   string fractal_version;
   string constants_hash;
   string logic_hash;
   string param_hash;
  };

#endif // GS_TYPES_MQH
