E=/opt/ace-rig/six; W=/opt/ace-rig/win; find $E/t -type f -name '[sp]_*' -delete
unset TMPDIR; export WINEDEBUG=-all WINEPREFIX=/root/wp2; cd $W; (cd $E/../e41 && timeout 115 env PORT=8795 node dev6.js 2>&1 | cat > $E/dev.log) &
(timeout 112 xvfb-run -n 495 -s "-screen 0 1280x800x24" wine pynuget/tools/python.exe six.py 2>&1 </dev/null | timeout 113 cat > $E/six.log) &
cd $E/../e41 && cp $E/six.js six6.js && timeout 110 node six6.js
