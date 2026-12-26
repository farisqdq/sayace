# runs another j_ driver on a Wine virtual desktop, where Wine paints every window itself (as Windows does)
import os, subprocess, sys, time
drive = os.environ["J_DRIVE"]
out = os.path.join(os.path.dirname(os.path.abspath(__file__)), "j_desk_" + drive + os.environ.get("J_PART", "") + ".txt")
open(out, "w").close()
os.environ["J_OUT"] = out
subprocess.Popen(["explorer.exe", "/desktop=jdesk,1280x800", sys.executable, os.path.join(os.path.dirname(os.path.abspath(__file__)), drive)])
end = time.time() + 92
while time.time() < end and " END" not in open(out, errors="replace").read():
    time.sleep(1)
print(open(out, errors="replace").read(), flush=True)
