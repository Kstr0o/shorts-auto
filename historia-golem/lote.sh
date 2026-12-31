#!/bin/bash
# lote.sh voces|render|cadena historia... : prepara y hace varias historias seguidas en el PC (Git Bash). Va dentro del repo clonado en canal-largos/motor-minecraft.
# cadena = las voces de todas y, segun se da por buena cada voz (aparece short-<historia>/voz/revisada.txt), su render, en el orden pedido.
# Cada historia trabaja en su carpeta canal-largos/short-<historia>. Se puede repetir: sigue por donde iba.
R="$(cd "$(dirname "$0")/.." && pwd)"; CL="$(cd "$R/.." && pwd)"; paso=$1; shift
copia() {   # historia: motor + lo suyo, todo en la misma carpeta
  D="$CL/short-$1"; mkdir -p "$D"; cp "$R"/historia-golem/{efectos,mc,mundo,render,seres,voz,comun,bichos,aldea}.py "$R"/historia-golem/{lanza,voz}.sh "$D/"
  [ "$1" = caso ] && cp "$R/historia-esqueleto/pozo.py" "$D/"
  case "$1" in herobrine|perro) cp "$R/historia-zombi/casa.py" "$D/";; esac
  cp "$R/historia-$1"/*.py "$D/"; }
if [ "$paso" = voces ]; then
  for h in "$@"; do copia $h; [ -f "$D/voz/tiempos.json" ] || { bash "$D/voz.sh" tomas; if [ -n "$SEGUIDO" ]; then bash "$D/voz.sh" resto; else bash "$D/voz.sh" resto & fi; }; done; wait
  for h in "$@"; do D="$CL/short-$h"; echo "== $h"; tail -n 2 "$D/tomas.log"; cat "$D/monta.log"; done
elif [ "$paso" = cadena ]; then
  bash "$0" voces "$@"
  for h in "$@"; do V="$CL/short-$h/voz"; echo "$(date +%H:%M) espero la voz revisada de $h"; until [ -f "$V/revisada.txt" ]; do sleep 20; done; echo "$(date +%H:%M) render de $h"; bash "$0" render $h; done; echo "$(date +%H:%M) CADENA TERMINADA"
else
  for h in "$@"; do copia $h; done
  tira() { for h in $HS; do D="$CL/short-$h"; n=$(grep -cE '^def p[0-9]+\(' "$D/planos.py"); L=""; for k in $(seq $1 2 $n); do L="$L p$(printf %02d $k)"; done; bash "$D/lanza.sh" 128 "$L" $2; done; }
  HS="$*"; tira 1 a & tira 2 b & wait; echo LOTE TERMINADO
fi
