#!/bin/bash
# Espera los cortes, los verifica, arma las composiciones y renderiza los 22 de
# adquisicion uno por uno, componiendo cada uno apenas sale.
cd "$(dirname "$0")"
MOTOR=/home/user/agency/.claude/skills/editar-reel
export REMOTION_CHROME=/opt/pw-browsers/chromium

until grep -q FIN-CORTES render-adq.log 2>/dev/null; do sleep 30; done
echo "== cortes listos: $(grep -c CORTE render-adq.log) =="

python3 -I verificar.py > verificar-adq.log 2>&1
python3 -I comparar.py > comparar-adq.log 2>&1
echo "== verificacion: $(grep -c '^ok' comparar-adq.log) ok, $(grep -c '^!!' comparar-adq.log) con aviso =="

python3 -I armar_adq.py > armar-adq.log 2>&1
echo "== composiciones armadas =="

for d in reels/*ADQ*/; do
  b=$(basename "$d")
  if [ -f "$d/$b-editado.mp4" ] && [ "$d/$b-editado.mp4" -nt "$d/edicion.json" ]; then
    echo "ya estaba $b"; continue
  fi
  if nice -n 5 node $MOTOR/scripts/render.mjs "$(pwd)/$d" > "render-${b:0:2}.log" 2>&1; then
    nice -n 5 python3 -I componer.py "$d" >> "render-${b:0:2}.log" 2>&1 \
      && echo "LISTO $b  $(grep -o 'LISTO.*' render-${b:0:2}.log | tail -1 | sed 's|.*/||')" \
      || echo "FALLO componer $b"
  else
    echo "FALLO render $b: $(grep -oE '✗.*|Error.*' render-${b:0:2}.log | head -1)"
  fi
done
echo FIN-ADQ
