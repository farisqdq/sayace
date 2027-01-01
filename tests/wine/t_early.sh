# t_early.sh PREFIX DISPLAY: t_early.py with a real Chromium beside it, on the port of Ace's own browser, showing the form in tests/pages/form.
unset TMPDIR  # (Wine falls over a long one)
HERE=$(cd "$(dirname "$0")" && pwd); D=$(mktemp -d); WIN=${WIN:-/opt/ace-rig/win}
(cd "$HERE/../pages/form" && exec python3 -m http.server 8481 --bind 127.0.0.1) >/dev/null 2>&1 & S=$!
CH=$(ls -d /opt/pw-browsers/chromium-*/chrome-linux*/chrome | head -1)
xvfb-run -n $(($2 + 1)) -s "-screen 0 1280x800x24" "$CH" --no-sandbox --remote-debugging-port=9333 --user-data-dir="$D/profile" --no-first-run --no-proxy-server http://127.0.0.1:8481/index.html >/dev/null 2>&1 & B=$!
for i in $(seq 40); do curl -s --noproxy '*' http://127.0.0.1:9333/json >/dev/null && break; sleep .5; done
cd "$WIN" && WINEDEBUG=-all WINEPREFIX=/root/$1 timeout 280 xvfb-run -n $2 -s "-screen 0 1280x800x24" wine pynuget/tools/python.exe ${3:-t_early.py} 2>&1 </dev/null | sed -u '/ END/q'
WINEPREFIX=/root/$1 timeout 20 wineserver -k 2>/dev/null; pkill -P $B; kill $B $S 2>/dev/null
