# video.sh PREFIX DISPLAY: o_video.py with a real Chromium beside it, on the port of Ace's own browser, showing the video test page.
unset TMPDIR  # (Wine falls over a long one)
HERE=$(cd "$(dirname "$0")" && pwd); D=$(mktemp -d); WIN=${WIN:-/opt/ace-rig/win}
python3 - "$HERE/../pages/video/check.py" "$D" <<'PY'
import re, sys, pathlib, subprocess
text = open(sys.argv[1], encoding="utf-8").read(); cut = text.index("script = next(")
code = text[text.index("say = ["):cut]
exec(compile("import subprocess, pathlib\nout = pathlib.Path(%r)\n" % sys.argv[2] + code, "pages", "exec"), {})
import base64  # (the little server below can't hand out a part of a file, and a video needs that to be moved)
track = pathlib.Path(sys.argv[2]) / "track.html"; clip = base64.b64encode((track.parent / "clip.webm").read_bytes()).decode()
track.write_text(track.read_text(encoding="utf-8").replace("/clip.webm", "data:video/webm;base64," + clip), encoding="utf-8")
PY
(cd "$D" && exec python3 -m http.server 8479 --bind 127.0.0.1) >/dev/null 2>&1 & S=$!
CH=$(ls -d /opt/pw-browsers/chromium-*/chrome-linux*/chrome | head -1)
xvfb-run -n $(($2 + 1)) -s "-screen 0 1280x800x24" "$CH" --no-sandbox --remote-debugging-port=9333 --user-data-dir="$D/profile" --no-first-run --autoplay-policy=no-user-gesture-required --no-proxy-server http://127.0.0.1:8479/track.html >/dev/null 2>&1 & B=$!
for i in $(seq 40); do curl -s --noproxy '*' http://127.0.0.1:9333/json >/dev/null && break; sleep .5; done
cd "$WIN" && WINEDEBUG=-all WINEPREFIX=/root/$1 timeout 200 xvfb-run -n $2 -s "-screen 0 1280x800x24" wine pynuget/tools/python.exe o_video.py 2>&1 </dev/null | sed -u '/ END/q'
WINEPREFIX=/root/$1 timeout 20 wineserver -k 2>/dev/null; pkill -P $B; kill $B $S 2>/dev/null
