cd /home/user/teste-codex/episodio; S=/tmp/claude-0/s/729118619992/scratchpad; W=/dev/shm/ep10; rm -f $W/certo_*.txt $W/certo.ok; P=$(pgrep -f "tools/voz_minha.py /tmp" | tail -1); [ -n "$P" ] && kill -STOP $P && trap "kill -CONT $P" EXIT
for i in 0 1 2 3; do OMP_NUM_THREADS=1 HF_HUB_OFFLINE=1 python3 $S/ep10_certo.py $i/4 "$@" > $W/certo_$i.txt 2>&1 & done; wait $(jobs -p); touch $W/certo.ok
