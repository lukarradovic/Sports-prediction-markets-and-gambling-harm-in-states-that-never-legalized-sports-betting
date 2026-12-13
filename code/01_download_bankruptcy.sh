#!/bin/bash
# Downloads US Courts Table F-2 (Three Months), 2022Q1-2026Q3. Run from the repo root.
set -euo pipefail
out=data/raw/bankruptcy; mkdir -p "$out"
for y in 2022 2023 2024 2025 2026; do for q in 03/31 06/30 09/30 12/31; do
  [ "$y/$q" = "2026/12/31" ] && continue
  page="https://www.uscourts.gov/data-news/data-tables/$y/$q/bankruptcy-filings/f-2-three-months"
  path=$(curl -fsSL "$page" | grep -oE '/sites/default/files/[^"]*\.xlsx' | head -1)
  curl -fsSL "https://www.uscourts.gov$path" -o "$out/f2_3mo_${y}_${q%/*}.xlsx"
  sleep 1
done; done
