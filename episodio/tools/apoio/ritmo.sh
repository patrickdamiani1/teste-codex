q() { for p in $(pgrep -x ffmpeg); do n=$(tr '\0' ' ' < /proc/$p/cmdline | grep -o 'planos/[a-z0-9]*' | tail -1); r=$(awk '/rchar/{print $2}' /proc/$p/io); s=$(ps -o etimes= -p $p); echo "$n $((r/6220800)) quadros em $s s"; done; }
q; sleep 15; echo; q
