#!/bin/bash
S="$(cd "$(dirname "$0")" && pwd)"
log(){ echo "[$(date +%H:%M:%S)] $*"; }

log "espero que terminen los cortes"
while ! grep -q 'FIN-CORTES\|^ABORT\|^FAIL' "$S/cortar_e.log"; do sleep 20; done
log "cortes terminados"

log "espero token de Drive"
for i in $(seq 1 400); do
  c=$(curl -s -o /dev/null -w '%{http_code}' -G 'https://www.googleapis.com/drive/v3/about' --data-urlencode 'fields=user')
  [ "$c" = "200" ] && { log "token OK"; break; }
  sleep 30
done
c=$(curl -s -o /dev/null -w '%{http_code}' -G 'https://www.googleapis.com/drive/v3/about' --data-urlencode 'fields=user')
if [ "$c" != "200" ]; then log "SIN-TOKEN (HTTP $c) - no subo nada"; exit 3; fi

log "=== subida 1: cortes locales ==="
python3 "$S/subir.py" 2>&1
log "=== audios de los crudos que ya estaban en Drive ==="
python3 "$S/audios_bcd.py" 2>&1
log "=== subida 2: lo que quedo ==="
python3 "$S/subir.py" 2>&1
log "FIN-ORQUESTA"
