//+------------------------------------------------------------------+
//| GoldScalper.mq5                                                   |
//| Entry point EA. HANYA orkestrasi; tidak ada logika keputusan.     |
//| Status: SKELETON                                                  |
//+------------------------------------------------------------------+
#property copyright "GoldScalper"
#property version   "0.10"
#property strict

// TODO: include modul dari Include/GoldScalper sesuai urutan dependensi
//       Config -> Core -> Account -> Market -> Signal -> Filters -> Risk -> Trade -> Logging

int OnInit()
  {
   // TODO: deteksi profil akun, inisialisasi indikator fraktal, logger, config_snapshot
   return(INIT_SUCCEEDED);
  }

void OnDeinit(const int reason)
  {
   // TODO: flush CSV, lepaskan handle indikator
  }

void OnTick()
  {
   // TODO: urutan evaluasi (lihat docs/state-machine.md):
   //   hari baru -> H1 close -> M30 close -> M5 close -> setiap tick
  }

void OnTimer()
  {
   // TODO: pembaruan kalender news dan flush CSV berkala
  }
