# the door's tests on the merged copy, one after another on wp5
S=/opt/ace-rig; cp /home/user/sayace/tests/door/*.py $S/win/; cd $S/win; export GEMINI_API_KEY=dummy APP='Z:\home\user\sayace\screen_answer.pyw'
E=/root/wp5/drive_c/users/root/AppData/Roaming/f_e2e
n=940; for t in ${1:-f_door1 f_door2 f_door3 f_stopquit f_stopearly f_row e2e e2e2 exit}; do n=$((n+1))
  case $t in f_*) bash one.sh wp5 $n $t.py 0 $t 99;;
  *) rm -rf $E; mkdir -p $E; NODE_PATH=/home/user/sayace/portal/node_modules PORT=8959 node /home/user/sayace/portal/api/ws.js > f_relay.log 2>&1 & RP=$!
     python3 f_phone.py $E 8959 > f_phone.out 2>&1 & PP=$!; F_URL=http://127.0.0.1:8959 bash one.sh wp5 $n f_$t.py 0 f_$t 99; kill $RP $PP 2>/dev/null; t=f_$t;; esac
  echo "$t $(grep -c '^PASS' r51_$t.out) pass $(grep 'END\|exit' r51_$t.out | tail -1 | cut -c1-120)"; grep "^FAIL\|Traceback" -A2 r51_$t.out | cut -c1-300 | head -8
done
