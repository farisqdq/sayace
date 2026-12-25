# one.sh prefix display file part name [limit]
cd /opt/ace-rig/win; export WINEDEBUG=-all WAV=/opt/ace-rig/e41/say.wav; unset TMPDIR
PART=$4 WINEPREFIX=/root/$1 timeout ${6:-100} xvfb-run -n $2 -s "-screen 0 1280x800x24" wine pynuget/tools/python.exe $3 2>&1 </dev/null | timeout ${6:-100} cat > r51_$5.out
