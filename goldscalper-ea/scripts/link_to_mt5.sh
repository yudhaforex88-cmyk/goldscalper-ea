#!/usr/bin/env bash
# Hubungkan src/MQL5 ke folder data terminal MT5 (Linux/Wine) dengan symlink.
set -euo pipefail
DATA="${1:?Pakai: link_to_mt5.sh <path-data-terminal>}"
REPO="$(cd "$(dirname "$0")/.." && pwd)"
for sub in Experts Indicators Include; do
  dst="$DATA/MQL5/$sub/GoldScalper"
  if [ -e "$dst" ]; then echo "Sudah ada: $dst"; continue; fi
  ln -s "$REPO/src/MQL5/$sub/GoldScalper" "$dst"
  echo "Terhubung: $dst"
done
