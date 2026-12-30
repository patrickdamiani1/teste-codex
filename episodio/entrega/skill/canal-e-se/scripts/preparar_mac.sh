#!/bin/bash
# Prepara um Mac com chip da Apple para fazer os episódios do canal "E se…".
#
#   bash preparar_mac.sh PASTA passo [passo...]          (PASTA = onde tudo vai ficar, por exemplo ~/canal-e-se)
#
#   confere        mostra o Mac, a memória, o espaço livre e o que falta
#   codigo         baixa o código do projeto e cria o ramo ep10
#   programas      Blender (como biblioteca do Python), desenho 3D, som e leitor de falas
#   voz            programa de voz, modelo (4,7 GB), limpador de som e os exemplos da voz
#   desenhos       placas, letreiros e cartas
#   cenario:NOME   um cenário com a luz pronta (exemplo: cenario:mar_pier_tarde)
#   teste          desenha uma cena do EP09 em PASTA/teste.jpg, para comparar com assets/visual/teste_do_mac.jpg
#
# O que já existe é pulado, então dá para rodar de novo se parar no meio.
set -eu
[ $# -ge 2 ] || { sed -n '2,15p' "$0"; exit 1; }
SKILL=$(cd "$(dirname "$0")/.." && pwd); mkdir -p "$1"; P=$(cd "$1" && pwd); shift
R="$P/teste-codex"; E="$R/episodio"; A="$E/tools/apoio"
B="$P/venvs/bpy/bin/python"; G="$P/venvs/geral/bin/python"; X="$P/venvs/vox/bin/python"

precisa() { command -v "$1" > /dev/null 2>&1; }

for passo in "$@"; do echo "== $passo"; case "$passo" in
confere)
  uname -sm; sw_vers -productVersion 2> /dev/null || true
  echo "memoria: $(( $(sysctl -n hw.memsize 2> /dev/null || echo 0) / 1073741824 )) GB"; df -h "$P" | tail -1
  [ "$(uname -sm)" = "Darwin arm64" ] || echo "ATENCAO: este programa e para Mac com chip da Apple"
  for c in git brew uv ffmpeg; do if precisa $c; then echo "ok      $c"; else echo "falta   $c"; fi; done ;;
codigo)
  [ -d "$R/.git" ] || git clone --single-branch --branch claude/keen-johnson-6j79cs https://github.com/patrickdamiani1/teste-codex.git "$R"
  cd "$R"; git switch ep10 2> /dev/null || git switch -c ep10; git log --oneline -1 ;;
programas)
  precisa brew || { echo "Falta o Homebrew: o dono do Mac instala em https://brew.sh (pede a senha dele)"; exit 1; }
  precisa uv || brew install uv; precisa ffmpeg || brew install ffmpeg
  [ -x "$B" ] || uv venv -q --python 3.11 "$P/venvs/bpy"
  uv pip install -q --python "$B" -r "$A/requisitos_bpy.txt"
  [ -x "$G" ] || uv venv -q --python 3.13 "$P/venvs/geral"
  uv pip install -q --python "$G" -r "$A/requisitos_sistema.txt" praat-parselmouth soundfile scipy
  "$B" -c "import bpy, moderngl, cv2, skia; print('Blender', bpy.app.version_string, '| desenho 3D', moderngl.__version__)" ;;
voz)
  [ -x "$X" ] || uv venv -q --python 3.13 "$P/venvs/vox"
  grep -v -e '^nvidia-' -e '^triton' "$A/requisitos_vox.txt" > "$P/requisitos_vox_mac.txt"                 # essas partes so servem para placa NVIDIA
  uv pip install -q --python "$X" --no-deps -r "$P/requisitos_vox_mac.txt"
  mkdir -p "$P/modelos/vox" "$P/modelos/limpa" "$E/build/minha7/ref2"
  "$X" - "$P/modelos/vox" << 'FIM'
import sys
from huggingface_hub import snapshot_download
snapshot_download("openbmb/VoxCPM2", local_dir=sys.argv[1], allow_patterns=["config.json", "tokenizer*.json", "special_tokens_map.json", "tokenization_voxcpm2.py", "audiovae.pth", "model.safetensors"])
FIM
  if [ ! -s "$P/modelos/limpa/enc.onnx" ]; then
    T=$(mktemp -d); curl -sSL --fail -o "$T/df.tar.gz" https://raw.githubusercontent.com/Rikorose/DeepFilterNet/main/models/DeepFilterNet3_onnx.tar.gz
    tar xzf "$T/df.tar.gz" -C "$T"; find "$T" \( -name '*.onnx' -o -name config.ini \) -exec cp {} "$P/modelos/limpa/" \; ; rm -rf "$T"
  fi
  for f in "$SKILL"/assets/voz/*.flac; do n=$(basename "$f" .flac); [ -s "$E/build/minha7/ref2/$n.wav" ] || ffmpeg -nostdin -v error -i "$f" -c:a pcm_s16le "$E/build/minha7/ref2/$n.wav"; done
  ls "$P/modelos/vox" "$P/modelos/limpa" "$E/build/minha7/ref2" ;;
desenhos)
  cd "$E"; mkdir -p build/ep8/figuras build/ep9/figuras; "$G" tools/figuras8.py > /dev/null; "$G" tools/figuras9.py > /dev/null; echo "figuras: $(ls build/ep9/figuras | wc -l)" ;;
cenario:*)
  cd "$E"; n=${passo#cenario:}; mkdir -p build/ep8/cenarios
  [ -s "build/ep8/cenarios/$n.npz" ] || "$B" blender/assar_cenario.py -- --cenario "$n" --tam 4096 --samples 16 > "build/ep8/cenarios/$n.log" 2>&1 || { tail -5 "build/ep8/cenarios/$n.log"; exit 1; }
  ls -lh "build/ep8/cenarios/$n.npz" ;;
teste)
  cd "$E"; mkdir -p build/ep9/planos; "$B" blender/filma9.py folha "$P/teste.jpg" a12:0.55 --col 1 --larg 1280; echo "olhe $P/teste.jpg" ;;
*) echo "passo desconhecido: $passo"; exit 1 ;;
esac; done
