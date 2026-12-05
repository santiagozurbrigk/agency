#!/bin/bash
cd "$(dirname "$0")"
for d in reels/*ADQ*/; do
  b=$(basename "$d")
  if nice -n 5 python3 -I componer.py "$d" >> "comp-${b:0:2}.log" 2>&1; then
    echo "OK $b"
  else
    echo "FALLO $b"
  fi
done
echo FIN-RECENTRADO
