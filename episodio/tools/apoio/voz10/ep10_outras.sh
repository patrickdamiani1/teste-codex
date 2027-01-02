# escuta às cegas TODAS as tomadas de algumas falas:  ep10_outras.sh codigo codigo ...   (o gravador para e depois continua)
cd /home/user/teste-codex/episodio; W=/dev/shm/ep10; mkdir -p $W/out; rm -f $W/out/c_*.json $W/out/ok; P=$(pgrep -f "tools/voz_minha.py /tmp" | tail -1); [ -n "$P" ] && kill -STOP $P && trap "kill -CONT $P" EXIT
F=(); for c in "$@"; do for f in $W/tc/$c@*.wav; do F+=("$f"); done; done
for i in 0 1 2 3; do FIOS=1 OMP_NUM_THREADS=1 python3 tools/confere_falas.py $W/textos.json $W/out/c.json $i/4 "${F[@]}" > $W/out/l$i.log 2>&1 & done; wait $(jobs -p); touch $W/out/ok
