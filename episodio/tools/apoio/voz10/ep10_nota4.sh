# nota de robô para as falas já cortadas que ainda não têm nota
cd /home/user/teste-codex/episodio; S=/tmp/claude-0/s/729118619992/scratchpad; W=/dev/shm/ep10; P=$S/venvs/praat/bin/python; export FIOS=1 OMP_NUM_THREADS=1; mkdir -p $W/n
$P - <<'P'
import glob, os
W="/dev/shm/ep10"; f=sorted(p for p in glob.glob(W+"/tc/*.wav") if not os.path.exists(W+"/n/"+os.path.basename(p)[:-4]+".ok")); n=4
for i in range(n): open(f"{W}/n/l{i}.txt","w").write("\n".join(f[i::n]))
print(len(f),"falas novas para medir")
P
for i in 0 1 2 3; do ( [ -s $W/n/l$i.txt ] && nice -n 5 $P $S/ep10_janelas.py $W/n/j$i.npz nada $(cat $W/n/l$i.txt) >/dev/null && nice -n 5 $S/venvs/cb/bin/python $S/ep10_robo.py nota $W/j/robo $W/n/j$i.npz $W/n/s$i.json >/dev/null && $P - $i <<'P'
import json, sys
W="/dev/shm/ep10/n/"; i=sys.argv[1]; D=json.load(open(f"{W}s{i}.json"))
for g in open(f"{W}l{i}.txt").read().split("\n"):
    b=g.split("/")[-1]; json.dump(D.get(b,{}), open(W+b[:-4]+".ok","w"))
P
) & done; wait; ls $W/n/*.ok | wc -l
