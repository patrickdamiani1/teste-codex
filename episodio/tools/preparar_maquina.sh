#!/bin/bash
# Prepara uma máquina nova para continuar o EP09. Rodar de dentro de episodio/ (Ubuntu com python3.11 e python3.13):
#
#   tools/preparar_maquina.sh PASTA_DE_RASCUNHO passo [passo...]
#
#   programas   instala FFmpeg, OpenGL, Blender (como biblioteca do Python) e o leitor de falas
#   voz         instala o programa de voz e baixa o modelo (4,7 GB) e o limpador de som
#   desenhos    refaz placas, letreiros e cartas em build/ep8/figuras e build/ep9/figuras
#   cenarios    refaz os 11 cenários com a luz pronta, um de cada vez (45 a 60 minutos; deixar no fundo)
#   gravacoes   prepara as 7 gravações da voz, já baixadas do Drive (pasta 03 · Vozes) para build/minha7:
#               1 -> g19.m4a, 2 -> g20.m4a, 3 -> g21.m4a, 4 -> g23.m4a, 5 -> g27.m4a, 6 -> g28.m4a, 7 -> g29.m4a
#   paragrafos  grava os 52 parágrafos do EP09, 2 vezes cada (uns 45 minutos)
#   abertura    filma de novo a prévia aprovada (a abertura do episódio) em build/ep9/clipes
#
# O que já existe é pulado, então dá para rodar de novo se parar no meio.
set -eu
S=$(realpath -m "$1"); shift; A=tools/apoio; V=$S/venvs/bpy/bin/python; X=$S/venvs/vox/bin/python
mkdir -p "$S/venvs" "$S/modelos/vox" "$S/modelos/limpa" build/ep8/cenarios build/ep9/planos build/ep9/tp build/minha7
for passo in "$@"; do echo "== $passo"; case $passo in
programas)
  apt-get update -q; apt-get install -y -q ffmpeg libegl1 libegl-mesa0 libgl1-mesa-dri libgl1
  [ -x "$V" ] || python3.11 -m venv "$S/venvs/bpy"; "$V" -m pip install -q -r $A/requisitos_bpy.txt; python3 -m pip install -q -r $A/requisitos_sistema.txt ;;
voz)
  [ -x "$X" ] || python3 -m venv "$S/venvs/vox"; "$X" -m pip install -q --no-deps -r $A/requisitos_vox.txt
  for f in config.json tokenizer.json tokenizer_config.json special_tokens_map.json tokenization_voxcpm2.py audiovae.pth model.safetensors; do [ -s "$S/modelos/vox/$f" ] && [ ! -e "$S/modelos/vox/$f.parte" ] || { touch "$S/modelos/vox/$f.parte"; bash $A/baixa_hf.sh openbmb/VoxCPM2 $f "$S/modelos/vox"; rm -f "$S/modelos/vox/$f.parte"; }; done
  if [ ! -s "$S/modelos/limpa/enc.onnx" ]; then T=$(mktemp -d -p "$S"); curl -sSL --fail -o "$T/df.tar.gz" https://raw.githubusercontent.com/Rikorose/DeepFilterNet/main/models/DeepFilterNet3_onnx.tar.gz; tar xzf "$T/df.tar.gz" -C "$T"; find "$T" \( -name '*.onnx' -o -name config.ini \) -exec cp {} "$S/modelos/limpa/" \;; rm -rf "$T"; fi ;;
desenhos)
  python3 tools/figuras8.py > /dev/null; python3 tools/figuras9.py > /dev/null; echo "figuras: $(ls build/ep9/figuras | wc -l)" ;;
cenarios)
  for x in mar_pier:16 mar_recife:16 mar_fundo:24 escritorio:16 vila:16 mar_cidade:16 mar_pier_tarde:16 mar_azul:16 vila_tarde:16 mar_pier_festa:16 cozinha:24; do IFS=: read -r n s <<< "$x"
    [ -s build/ep8/cenarios/$n.npz ] || { "$V" blender/assar_cenario.py -- --cenario "$n" --tam 4096 --samples "$s" > build/ep8/cenarios/$n.log 2>&1; [ "$n" != cozinha ] || "$V" blender/conserta_luz.py cozinha >> build/ep8/cenarios/$n.log 2>&1; }; echo "$n pronto"; done ;;
gravacoes)
  cp -n $A/cortes_voz.json build/minha7/cortes.json; python3 $A/limpa7.py; for i in 0 1 2 3 4 5 6; do PASTA_MODELOS="$S/modelos" python3 $A/limpa_refs.py $i; done; python3 $A/refs2.py ;;
paragrafos)
  python3 src/ep9_blocos.py build/ep9/tp/j1.json 0,1; FIOS=${FIOS:-4} HF_HUB_OFFLINE=1 tools/voz_aos_poucos.sh "$X" "$S/modelos/vox" build/minha7/ref2 build/ep9/tb build/ep9/tp/j1.json ;;
abertura)
  "$V" blender/previa9.py grava --nucleos 4 ;;
*) echo "passo desconhecido: $passo"; exit 1 ;;
esac; done
