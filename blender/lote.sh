#!/usr/bin/env bash
# Los planos de Blender de un vídeo, en la máquina alquilada: prepara Blender y los recursos y renderiza cada ficha de
# /trabajo/fichas/*.json con plano.py. MODO=fotos|video. Deja en /trabajo/salida/: <nombre>.png o <nombre>.mp4, y
# <nombre>.json (las anclas) de cada plano, más preparar.log y <nombre>.log.
set -uo pipefail
S=/trabajo/salida; mkdir -p "$S"
export DEBIAN_FRONTEND=noninteractive
{
  nvidia-smi --query-gpu=name,memory.total,driver_version --format=csv
  if [ ! -x /root/blender/blender ]; then
    apt-get update -y >/dev/null
    apt-get install -y --no-install-recommends ca-certificates curl xz-utils ffmpeg libxi6 libxxf86vm1 libxfixes3 libxrender1 \
      libgl1 libxkbcommon0 libsm6 libice6 libegl1 libglib2.0-0 libx11-6 libxext6 >/dev/null
    cd /root && curl -sfL https://download.blender.org/release/Blender4.2/blender-4.2.3-linux-x64.tar.xz | tar -xJ \
      && mv blender-4.2.3-linux-x64 blender
  fi
  /root/blender/blender --version | head -1
  mkdir -p /root/ph && ln -sfn /root/ph /trabajo/ph          # los recursos se quedan en la máquina para el siguiente plano
  SSL_CERT_FILE=/etc/ssl/certs/ca-certificates.crt /root/blender/4.2/python/bin/python3.11 /trabajo/descargar.py
  ln -sf /root/ph/cielo*.hdr /trabajo/ 2>/dev/null
  ls -la /trabajo /trabajo/fichas
} > "$S/preparar.log" 2>&1
cd /trabajo
fallos=0
for f in /trabajo/fichas/*.json; do
  n=$(basename "$f" .json)
  echo "== $n ($(date +%T))"
  /root/blender/blender -b -P /trabajo/plano.py -- "$f" "$S" "${MODO:-fotos}" > "$S/$n.log" 2>&1
  rc=$?
  grep -E "TANQUE|Error|Traceback|HECHO" "$S/$n.log" | tail -6
  if [ "${MODO:-fotos}" = video ] && ls "$S/cuadros_$n"/f_*.png >/dev/null 2>&1; then
    ffmpeg -y -loglevel error -framerate 30 -i "$S/cuadros_$n/f_%04d.png" -c:v libx264 -preset slow -crf 14 -pix_fmt yuv420p \
      -movflags +faststart "$S/$n.mp4" && rm -rf "$S/cuadros_$n"
  fi
  [ $rc -eq 0 ] || fallos=$((fallos + 1))
done
echo "LOTE HECHO, fallos: $fallos"
exit $fallos
