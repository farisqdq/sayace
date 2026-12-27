#!/bin/bash
# real_ears.sh PREFIX DISPLAY : Ace hears a voice through Windows' own recording calls. Needs pulseaudio and
# libasound2-plugins, and a prefix whose sound goes to pulse:
#   wine reg add 'HKCU\Software\Wine\Drivers' /v Audio /d pulse
unset TMPDIR; export XDG_RUNTIME_DIR=/tmp/ace-room; mkdir -p -m 700 $XDG_RUNTIME_DIR; mkdir -p $XDG_RUNTIME_DIR/say; cd "$(dirname "$0")"
pactl info >/dev/null 2>&1 || {
  pulseaudio -n --daemonize=yes --exit-idle-time=-1 -L "module-native-protocol-unix" -L "module-null-sink sink_name=room" \
    -L "module-null-sink sink_name=speakers" -L "module-remap-source master=room.monitor source_name=mic"; sleep 1
  pactl set-default-sink speakers; pactl set-default-source mic; }
( cd $XDG_RUNTIME_DIR/say; end=$((SECONDS+660)); while [ $SECONDS -lt $end ]; do for f in *.wav; do [ -f "$f" ] && { mv "$f" "$f.now"; paplay --device=room --file-format=wav "$f.now"; }; done; sleep 0.05; done ) & player=$!
bash one.sh "$1" "$2" ear2.py 0 real_name 95; E_KEY=1 bash one.sh "$1" $(($2+1)) ear2.py 0 real_key 75; E_FLOW=1 bash one.sh "$1" $(($2+2)) ear2.py 0 real_flow 200; E_AHEAD=1 bash one.sh "$1" $(($2+3)) ear2.py 0 real_ahead 250
kill $player; grep -h "^PASS\|^FAIL\|END" r51_real_name.out r51_real_key.out r51_real_flow.out r51_real_ahead.out
