#!/usr/bin/env bash
# Renderiza todos os cenários em Blender e limpa o ruído com nlmeans (FFmpeg).
# Pula cenários já renderizados (retomável). Uso: tools/render_sets.sh [samples]
set -e
cd "$(dirname "$0")/.."
SAMPLES=${1:-40}
for S in quarto cozinha sala rua praca_dia praca_noite; do
  if [ -f assets/sets/.done_$S ]; then echo "pula $S"; continue; fi
  echo "== $S"
  blender -b -P blender/sets.py -- --set $S --samples $SAMPLES > assets/sets/$S.log 2>&1
  for f in assets/sets/$S.png assets/sets/${S}_*.png; do
    [ -f "$f" ] || continue
    ffmpeg -v error -y -i "$f" -vf "nlmeans=s=4:p=7:r=15" -pix_fmt rgba "${f%.png}.tmp.png" && mv "${f%.png}.tmp.png" "$f"
  done
  touch assets/sets/.done_$S
done
# Casas do EP02: Blender oficial (pip install bpy) com OpenImageDenoise, imagem nítida:
#   python blender/sets.py -- --set casa_antes --res 3200 --samples 20 --oidn   (e casa_depois)
echo FIM
python3 "$(dirname "$0")/make_masks.py"
