"""Baca dan validasi CSV EA (skema v1.0), gabungkan lewat ID.

Relasi: zones.zone_id -> signals.zone_id -> baskets.signal_id -> orders.basket_id.
Status: SKELETON.
"""
# TODO: validasi kolom wajib vs docs/csv-schema.md; tolak schema_version tak dikenal
# TODO: gabungkan per run_id dan param_hash; tulis parquet ke --out
