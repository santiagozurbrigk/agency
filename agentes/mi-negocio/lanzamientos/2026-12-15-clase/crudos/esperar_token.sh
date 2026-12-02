#!/bin/bash
cd "$(dirname "$0")"
for i in $(seq 1 240); do
  c=$(curl -s -o /dev/null -w '%{http_code}' --max-time 25 \
      'https://www.googleapis.com/drive/v3/about?fields=user&supportsAllDrives=true')
  if [ "$c" = "200" ]; then
    echo "[$(date +%H:%M:%S)] token OK, arranco la subida"
    exec python3 subir2.py
  fi
  sleep 20
done
echo "SIN-TOKEN"
