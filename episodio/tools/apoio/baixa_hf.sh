#!/bin/bash
# baixa_hf.sh repo arquivo pasta  -> baixa direto do Hugging Face
mkdir -p "$(dirname "$3/$2")"; curl -sSL --retry 4 --fail -C - -o "$3/$2" "https://huggingface.co/$1/resolve/main/$2" && echo "ok $2"
