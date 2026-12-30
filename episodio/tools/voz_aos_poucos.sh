#!/bin/bash
# Grava a lista de parágrafos aos poucos: cada rodada abre o programa de voz de novo, para a memória não encher.
# Uso: tools/voz_aos_poucos.sh PYTHON PASTA_MODELO PASTA_REF SAIDA TRABALHO.json [por rodada, padrão 16] [por vez, padrão 8]
set -u
PY=$1; MOD=$2; REF=$3; SAI=$4; TRAB=$5; N=${6:-16}; B=${7:-8}
while :; do
  "$PY" - "$SAI" "$TRAB" "$N" > "$TRAB.parte" <<'E' || break
import json, os, sys
sai, trab, n = sys.argv[1], sys.argv[2], int(sys.argv[3]); L = [q for q in json.load(open(trab)) if not os.path.exists(f"{sai}/{q[0]}__{q[2]}_{q[3]}_{q[4]}_{q[5]}.wav")]
if not L: sys.exit(1)
print(json.dumps(L[:n], ensure_ascii=False)); print("faltam", len(L), file=sys.stderr)
E
  "$PY" tools/voz_minha.py "$MOD" "$REF" "$SAI" "$TRAB.parte" "$B" || sleep 5
done
echo "tudo gravado"
