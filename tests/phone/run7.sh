S=/opt/ace-rig; E=$S/seven; W=$S/win; find $E/t -type f -name '[sp]_*' -delete; P=${1:-wp2}
unset TMPDIR; export WINEDEBUG=-all WINEPREFIX=/root/$P APP=${2:-'Z:\opt\ace-rig\e55\new55.pyw'} GEMINI_API_KEY=dummy; cd $W
(cd $S/e41 && timeout 105 env PORT=8797 node dev7.js 2>&1 | cat > $E/dev.log) &
(timeout 102 xvfb-run -n ${3:-497} -s "-screen 0 1280x800x24" wine pynuget/tools/python.exe seven.py 2>&1 </dev/null | timeout 103 cat > $E/seven.log) &
cd $S/e41 && cp $E/seven.js seven7.js && timeout 100 node seven7.js
