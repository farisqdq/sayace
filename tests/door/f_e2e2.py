# End to end, second: a phone knocks while Ace is closed, the door starts the real app, the phone gets in; Quit; again.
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
user32 = ctypes.WinDLL("user32"); user32.FindWindowW.restype = ctypes.c_void_p
note_up = lambda: bool(user32.FindWindowW(None, "Ace is closed"))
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
# Ace is opened by hand; it starts the door itself. Quit it: the door has to outlive it and open it again.
import subprocess as sp
mine = sp.Popen(ns["startup_command"](), creationflags=0x00000008)
door = lambda: read("appdata\\ScreenAnswer\\door.running")
k = ctypes.WinDLL("kernel32"); k.OpenMutexW.restype = ctypes.c_void_p
def running(n):
    h = k.OpenMutexW(0x100000, False, n)
    if h: k.CloseHandle(ctypes.c_void_p(h))
    return bool(h)
check("Ace, opened by hand, starts the door itself", wait(lambda: running("Local\\AceDoor") and door(), 40), read("ace.log") + read("appdata\\ScreenAnswer\\error.log")[-1500:])
first = door()
time.sleep(3)
check("opened by hand: no 'phone opened me' and no environment mark", "said:" not in read("ace.log") and " None " in read("ace.log").split("\n")[0], read("ace.log"))
(R / "quit").write_text("")
check("on Quit a few words are left on screen", wait(note_up, 8), read("ace.log"))
check("Ace ends, its mutex with it", wait(lambda: mine.poll() is not None and not running("Local\\AceRunning"), 30), mine.poll())
time.sleep(8)
check("the door Ace started is still there, the same one", running("Local\\AceDoor") and door() == first, (running("Local\\AceDoor"), first, door(), read("appdata\\ScreenAnswer\\door.stamp")))
(R / "go1").write_text(""); at = time.time()
check("a knock: it opens Ace", wait(lambda: read("ace.log").count(" start ") == 2, 30), read("ace.log"))
check("and the phone gets in", wait(lambda: " in\n" in read("phone.log"), 25), read("phone.log"))
print("   from knock to in: %.1fs" % (time.time() - at), flush=True)
time.sleep(3)
check("the reopened Ace keeps the door", door() == first, (first, door()))
h = sp.run(["taskkill", "/F", "/PID", read("ace.log").split(" start ")[-1].split()[0]], capture_output=True)
check("that Ace killed: the door stays", wait(lambda: not running("Local\\AceRunning"), 10) and running("Local\\AceDoor"), h)
print(read("ace.log")); print(read("phone.log"))
(R / "appdata" / "ScreenAnswer" / "door.stamp").write_text("off")
time.sleep(3)
print("%d/%d END" % (sum(ok), len(ok)), flush=True)
os._exit(0)
