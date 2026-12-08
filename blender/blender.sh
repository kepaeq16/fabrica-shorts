#!/usr/bin/env bash
# Receta de prueba: Blender en la máquina alquilada. MODO=fotos|video (variable de entorno)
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
  [ -s /trabajo/cielo.hdr ] || curl -sfLo /trabajo/cielo.hdr \
    https://dl.polyhaven.org/file/ph-assets/HDRIs/hdr/4k/kloofendal_48d_partly_cloudy_puresky_4k.hdr || echo "sin HDRI"
  [ -f /trabajo/descargar.py ] && SSL_CERT_FILE=/etc/ssl/certs/ca-certificates.crt /root/blender/4.2/python/bin/python3.11 /trabajo/descargar.py
  ls -la /trabajo
} > "$S/preparar.log" 2>&1
cd /trabajo
/root/blender/blender -b -P ${ESCENA:-escena.py} -- "${MODO:-fotos}" "$S" > "$S/blender.log" 2>&1
rc=$?
grep -E "DISPOSITIVOS|TANQUE|CASCO|CIELO|Error|Traceback|HECHO|Elapsed" "$S/blender.log" | tail -30
if [ "${MODO:-fotos}" = video ] && ls "$S"/cuadros/f_*.png >/dev/null 2>&1; then
  ffmpeg -y -loglevel error -framerate 30 -i "$S/cuadros/f_%04d.png" -c:v libx264 -preset slow -crf 16 -pix_fmt yuv420p "$S/prueba.mp4"
  rm -rf "$S/cuadros"
fi
exit $rc
