# igual ao ep10_passa.sh, mas pausa o gravador e usa os 4 núcleos (acaba bem antes)
cd /home/user/teste-codex/episodio; S=/tmp/claude-0/s/729118619992/scratchpad; W=/dev/shm/ep10; rm -f $W/passa.ok; mkdir -p $W/tbn $W/tcn; rm -f $W/tbn/*.wav $W/tcn/*.wav $W/tcn/info_*.json
P=$(pgrep -f "tools/voz_minha.py $S" | tail -1); [ -n "$P" ] && kill -STOP $P && trap "kill -CONT $P" EXIT
python3 - <<'X'
import json, os, glob
W="/dev/shm/ep10/"; D=json.load(open(W+"tc/info_0.json")); ja={k.split("|")[0] for k in D}; n=[p for p in sorted(glob.glob(W+"tb/*__*.wav")) if os.path.basename(p)[:-4] not in ja]
for p in n: os.symlink(os.path.realpath(p), W+"tbn/"+os.path.basename(p))
print(len(n),"gravações novas")
X
for i in 0 1 2 3; do FIOS=1 OMP_NUM_THREADS=1 python3 tools/voz10.py corta $W/src $S/modelos/limpa $W/tbn $W/tcn $i/4 > $W/corta_$i.log 2>&1 & done; wait $(jobs -p)
python3 - <<'X'
import json, os, shutil, glob
W="/dev/shm/ep10/"; N={}
for p in glob.glob(W+"tcn/info_*.json"): N.update(json.load(open(p)))
for a in ("tc","tc_antes"):
    D=json.load(open(f"{W}{a}/info_0.json"))
    for k,v in N.items():
        nm,c=k.split("|"); p=f"{W}tcn/{c}@{nm}.wav"; os.path.exists(p) and shutil.copy(p, W+a+"/"); D[k]=v
    json.dump(D,open(f"{W}{a}/info_0.json","w"),ensure_ascii=False)
print(len(N),"falas novas")
X
python3 tools/voz10.py reapara $W/src $W/tc > $W/reapara.log 2>&1; bash $S/ep10_nota4.sh > $W/nota.log 2>&1; python3 tools/voz10.py escolhe $W/src $W/tc $W/v > $W/escolhe.log 2>&1; touch $W/passa.ok
