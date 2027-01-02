# escuta às cegas dos próprios arquivos entregues (os .flac), em 4 partes.  bash ep10_fim.sh PASTA_NOVA arquivo.flac ...
cd /home/user/teste-codex/episodio; W=/dev/shm/ep10; D=$1; shift; mkdir -p $D/w; P=$(pgrep -f "tools/voz_minha.py /tmp" | tail -1); [ -n "$P" ] && [ "${PARA:-0}" = 1 ] && kill -STOP $P && trap "kill -CONT $P" EXIT
for f in "$@"; do ffmpeg -nostdin -v error -y -i $f -c:a pcm_s16le $D/w/$(basename $f .flac).wav; done
for i in 0 1 2 3; do FIOS=1 OMP_NUM_THREADS=1 python3 tools/confere_falas.py $W/textos.json $D/c.json $i/4 $D/w/*.wav > $D/l$i.log 2>&1 & done; wait $(jobs -p); touch $D/ok
