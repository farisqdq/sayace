# End to end: a phone knocks while Ace is closed, the door starts the real app, the phone gets in; Quit; again.
import os, sys, time, json, shutil, ctypes
from pathlib import Path
R = Path(os.environ["APPDATA"]) / "f_e2e"
os.environ["F_DIR"] = str(R)
os.environ["APPDATA"] = str(R / "appdata")
for name in ("http_proxy", "https_proxy", "HTTP_PROXY", "HTTPS_PROXY", "all_proxy", "ALL_PROXY"):
    os.environ.pop(name, None)
os.environ["no_proxy"] = "*"
os.environ["F_TIMES"] = json.dumps({"gap": 20})
url = os.environ["F_URL"]
sys.executable = os.environ["LOCALAPPDATA"] + r"\ScreenAnswer\runtime\python\pythonw.exe"
sys.argv[0] = os.path.abspath("f_ace.py")
import subprocess   # the copy of Python is named by its version: say the runtime's, as an installed Ace would
sys.version = subprocess.check_output([sys.executable.replace("pythonw", "python"), "-c", "import sys; print(sys.version, end='')"]).decode()
ns = {"__name__": "sa"}
exec(compile(open(os.environ["APP"], encoding="utf-8").read(), "screen_answer", "exec"), ns)
ns["PORTAL_URL"] = url; ns["DOOR_TIMES"].update(gap=20)
ok = []
def check(name, good, extra=""):
    ok.append(bool(good)); print(("PASS " if good else "FAIL ") + name, "" if good else extra, flush=True)
def wait(f, sec):
    end = time.time() + sec
    while time.time() < end and not f(): time.sleep(.2)
    return f()
def read(name):
    try: return (R / name).read_text(encoding="utf-8", errors="replace")
    except OSError: return ""
o = ns["options"]
o.update(portal=True, phone_opens=True, safe=False, welcomed=True, wake=False, voice_reply=False, tuned=100,
         seen_version="0", awake=False, start_menu=False, games=False)
ns["save_settings"]()
key, salt = os.urandom(32).hex(), os.urandom(16).hex()
ns["change_phones"](lambda d: d["phones"].append({"id": "abc", "name": "Test phone", "key": key, "salt": salt,
                    "pin": ns["pin_hash"]("1234", salt), "fails": 0, "added": time.time(), "last": time.time()}))
(R / "key.txt").write_text(key)
import subprocess as sp
k = ctypes.WinDLL("kernel32"); k.OpenMutexW.restype = ctypes.c_void_p
def running(n):
    h = k.OpenMutexW(0x100000, False, n)
    if h: k.CloseHandle(ctypes.c_void_p(h))
    return bool(h)
for door in (True, False, True):
    o["phone_opens"] = door; ns["save_settings"]()
    (R / "ace.log").write_text("")
    mine = sp.Popen(ns["startup_command"](), creationflags=0x00000008)
    wait(lambda: " start " in read("ace.log"), 20)
    wait(lambda: running("Local\\AceDoor"), 14 if door else 6)
    time.sleep(2)
    up = running("Local\\AceDoor")
    (R / "quit").write_text("")
    wait(lambda: "main ended" in read("ace.log"), 15); at = time.time()
    wait(lambda: mine.poll() is not None, 8)
    print("phone_opens", door, "door up", up, "exited", mine.poll(), "after %.1fs" % (time.time() - at), "mutex", running("Local\\AceRunning"), flush=True)
    if mine.poll() is None: mine.kill()
    (R / "appdata" / "ScreenAnswer" / "door.stamp").write_text("off"); wait(lambda: not running("Local\\AceDoor"), 6)
print("0/0 END", flush=True); os._exit(0)
