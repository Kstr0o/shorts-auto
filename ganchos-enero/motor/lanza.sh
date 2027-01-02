#!/bin/bash
# lanza.sh muestras "p01 p02 ..." nombre : render final en el PC (Git Bash), un Blender por plano. Sigue por donde iba.
# Se para solo si hay un juego abierto o existe PARAR.txt en esta carpeta.
cd "$(dirname "$0")"; W="$(cygpath -m "$PWD")"; R="$(cygpath -m "$PWD/../..")"; L=render_$3.log; FF="$R/herramientas/wangp/app/ffmpeg_bins/ffmpeg.exe"; BL="$R/prueba-blender/blender-5.3.1-windows-x64/blender.exe"; mkdir -p clips
export RELIEVE=1 VIDA=1      # relieve de las texturas y capa de acabado (vida.py)
juego() { local v; v=$(reg.exe query 'HKCU\Software\Valve\Steam' //v RunningAppID 2>/dev/null | grep REG_DWORD | tr -d '\r'); [ -n "$v" ] && ! echo "$v" | grep -qE '0x0\s*$' && return 0; tasklist.exe 2>/dev/null | grep -qiE '^(RobloxPlayerBeta|RocketLeague|FortniteClient|GTA5|GTAV|GTA6|VALORANT|Minecraft\.Windows|javaw)'; }
para() { [ -f PARAR.txt ] || juego; }
echo "$(date +%H:%M:%S) INICIO $3 $2" >> $L
for p in $2; do n=0
  while [ ! -f clips/$p.mp4 ]; do
    a=0; while para; do [ $a = 0 ] && echo "ESPERO juego o PARAR.txt $(date +%H:%M)" >> $L; a=1; sleep 30; done
    n=$((n+1)); [ $n -gt 4 ] && { echo "FALLO $p tras 4 intentos" >> $L; break; }
    "$BL" -b --factory-startup -P render.py -- --salida "$W/clips" --muestras $1 --gpu --voz "$W/voz/tiempos.json" --clip "$FF" --planos $p </dev/null 2>&1 | grep --line-buffered -E "^p[0-9]+ |^clip|^FIN|^escena|rror|Traceback|disco" >> $L &
    b=$!; while kill -0 $b 2>/dev/null; do sleep 10; if para; then echo "CORTO $p $(date +%H:%M)" >> $L
      # solo se cierra el Blender lanzado aqui: se reconoce por su carpeta y su plano
      powershell.exe -NoProfile -c "Get-CimInstance Win32_Process -Filter \"Name='blender.exe'\" | ? { \$_.CommandLine -like '*$(basename "$W")/clips*' -and \$_.CommandLine -like '*--planos $p*' } | % { Stop-Process -Id \$_.ProcessId -Force }"; n=$((n-1)); fi; done; wait $b
    echo "$(date +%H:%M:%S) $p $([ -f clips/$p.mp4 ] && echo bien || echo sin clip)" >> $L; sleep 2
  done
done
echo "$(date +%H:%M:%S) TERMINADO $3" >> $L
