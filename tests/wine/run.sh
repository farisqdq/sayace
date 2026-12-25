cd /opt/ace-rig/win; export GEMINI_API_KEY=${GEMINI_API_KEY:-dummy} WINEDEBUG=-all; unset TMPDIR
export APP='Z:\home\user\sayace\screen_answer.pyw'
python3 - <<'P'
import json
for p in ("wp","wp2","wp3"):
    f=f"/root/{p}/drive_c/users/root/AppData/Roaming/ScreenAnswer/settings.json"; s=json.load(open(f)); s.update(wake=False, schedules=[], my_words=[], sites={}, reminders=[], ear_speed=0.3, ear_timed=0.0, ear_model="auto"); json.dump(s,open(f,"w"))
P
( (export WINEPREFIX=/root/wp; python3 reset.py; xvfb-run -n 501 -s "-screen 0 1280x800x24" bash t9.sh 2>&1 </dev/null | cat > other.log); bash one.sh wp 502 big.py 0 big0 110; bash one.sh wp 503 new54.py 0 n0 100; bash one.sh wp 504 new54.py 1 n1 100; bash one.sh wp 505 probe.py 0 probe 100; bash one.sh wp 506 keyed.py 1 keyed1 110; bash one.sh wp 507 keyed.py 3 keyed3 110 ) 2>/dev/null &
( for t in "barge.py 1 barge1" "barge.py 2 barge2" "noise.py 3 noise3" "noise.py 4 noise4" "k50.py 0 k50" "a_log.py 0 a_log" "a_report.py 0 a_report" "a_backup.py 0 a_backup" "a_rows.py 0 a_rows" "a_hooks.py 0 a_hooks"; do set -- $t; bash one.sh wp2 $((510+RANDOM%80)) $1 $2 $3 110; done ) 2>/dev/null &
( bash one.sh wp3 601 call.py 0 call 200; for t in "noise.py 1 noise1" "noise.py 2 noise2" "t50.py 0 t50" "hang.py 0 hang" "twice.py 0 twice" "b_sheet.py 0 b_sheet" "b_cite.py 0 b_cite" "b_proof.py 0 b_proof" "keyed.py 2 keyed2"; do set -- $t; bash one.sh wp3 $((610+RANDOM%80)) $1 $2 $3 110; done ) 2>/dev/null &
wait
echo "main suite: $(grep -c '^PASS' full.log) pass $(grep -c '^FAIL' full.log) fail $(tail -1 full.log)"; grep "^FAIL" full.log | cut -c1-160
echo "k50 $(grep -c PASS k50.log) $(tail -1 k50.log) | t50 $(grep -c PASS t50.log) $(tail -1 t50.log)"
for f in barge1 barge2 call noise1 noise2 noise3 noise4 twice big0 n0 n1 keyed1 keyed2 keyed3 hang a_log a_report a_backup a_rows a_hooks b_sheet b_cite b_proof; do printf "%-8s| " $f; grep -c "^PASS" r51_$f.out | tr '\n' ' '; grep "END" r51_$f.out | tail -1 | tr '\n' ' '; grep "^FAIL" r51_$f.out | cut -c1-150 | head -4 | tr '\n' ';'; echo; done
