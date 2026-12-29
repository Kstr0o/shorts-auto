#!/bin/bash
# voz.sh [tomas|resto] : graba (grafica), comprueba y monta (procesador) la voz de esta historia (Git Bash). Sin nada, todo. Registros: tomas.log, oye.log, monta.log
cd "$(dirname "$0")"; R="$(cygpath -m "$PWD/../..")"; H="$R/herramientas"
export PYTHONIOENCODING=utf-8 QWEN_DIR="$H/voz-clon-env/modelos/Qwen3-TTS-12Hz-1.7B-Base" HF_HOME="$R/clips-gta6/herramientas/hf" HF_HUB_OFFLINE=1 REF_VOZ="$R/canal-largos/short-golem/voz-ref/ref_limpia.wav" FFMPEG="$H/wangp/app/ffmpeg_bins/ffmpeg.exe"
[ "$1" = resto ] || { "$H/voz-clon-env/Scripts/python.exe" voz.py tomas voz 8 > tomas.log 2>&1; echo "salida $?" >> tomas.log; }
[ "$1" = tomas ] && exit
"$H/maqueta-3d-env-pc/Scripts/python.exe" voz.py oye voz > oye.log 2>&1; echo "salida $?" >> oye.log
"$H/maqueta-3d-env-pc/Scripts/python.exe" voz.py monta voz 1.08 > monta.log 2>&1; echo "salida $?" >> monta.log
