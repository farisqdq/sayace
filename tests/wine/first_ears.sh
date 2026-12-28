#!/bin/bash
# first_ears.sh PREFIX DISPLAY TAG [percent ...] : the first moments after a start, then talking over Ace, with that much of
# its own voice coming back into the microphone (0 is headphones). Needs pulseaudio and
# libasound2-plugins, and a prefix whose sound goes to pulse:
#   wine reg add 'HKCU\Software\Wine\Drivers' /v Audio /d pulse
unset TMPDIR; export XDG_RUNTIME_DIR=/tmp/ace-room; mkdir -p -m 700 $XDG_RUNTIME_DIR; mkdir -p $XDG_RUNTIME_DIR/say; cd "$(dirname "$0")"
pactl info >/dev/null 2>&1 || {
  pulseaudio -n --daemonize=yes --exit-idle-time=-1 -L "module-native-protocol-unix" -L "module-null-sink sink_name=room" \
    -L "module-null-sink sink_name=speakers" -L "module-remap-source master=room.monitor source_name=mic"; sleep 1
  pactl set-default-sink speakers; pactl set-default-source mic; }
( cd $XDG_RUNTIME_DIR/say; end=$((SECONDS+600)); while [ $SECONDS -lt $end ]; do for f in *.wav; do [ -f "$f" ] && { mv "$f" "$f.now"; paplay --device=room --file-format=wav "$f.now"; }; done; sleep 0.05; done ) & player=$!
back() { [ -n "$echo" ] && pactl unload-module $echo; echo=$(pactl load-module module-loopback source=speakers.monitor sink=room latency_msec=60); sleep 0.5
  pactl set-sink-input-volume $(pactl list short sink-inputs | tail -1 | cut -f1) $1%; }
P=$1; D=$2; T=$3; shift 3
[ -n "$NOFIRST" ] || bash one.sh $P $D first_ears.py 0 first$T 75
for v in "$@"; do D=$((D+1)); [ $v = 0 ] || back $v; E_OVER=1 bash one.sh $P $D first_ears.py 0 over$v$T 95; done
[ -n "$echo" ] && pactl unload-module $echo; kill $player
for o in r51_first$T.out r51_over*$T.out; do [ -f $o ] && echo "== $o" && grep -a "^PASS\|^FAIL\|stopped itself\|END" $o; done
