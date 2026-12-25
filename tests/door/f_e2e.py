# End to end: a phone knocks while Ace is closed, the door starts the real app, the phone gets in; Quit; again.
import os, sys, time, json, shutil, ctypes
from pathlib import Path
R = Path(os.environ["APPDATA"]) / "f_e2e"
os.environ["F_DIR"] = str(R)
os.environ["APPDATA"] = str(R / "appdata")
for name in ("http_proxy", "https_proxy", "HTTP_PROXY", "HTTPS_PROXY", "all_proxy", "ALL_PROXY"):
    os.environ.pop(name, None)
os.environ["no_proxy"] = "*"
os.environ["F_TIMES"] = json.dumps({"gap": 10, "grace": 4, "look": 2, "peek": 2})
url = os.environ["F_URL"]
sys.executable = os.environ["LOCALAPPDATA"] + r"\ScreenAnswer\runtime\python\pythonw.exe"
sys.argv[0] = os.path.abspath("f_ace.py")
import subprocess   # the copy of Python is named by its version: say the runtime's, as an installed Ace would
sys.version = subprocess.check_output([sys.executable.replace("pythonw", "python"), "-c", "import sys; print(sys.version, end='')"]).decode()
ns = {"__name__": "sa"}
exec(compile(open(os.environ["APP"], encoding="utf-8").read(), "screen_answer", "exec"), ns)
ns["PORTAL_URL"] = url; ns["DOOR_TIMES"].update(gap=10, grace=4, look=2, peek=2)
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
ns["door_tend"]()
check("the door is up", wait(lambda: ns["door_running"]() and read("appdata\\ScreenAnswer\\door.running"), 10))
first = read("appdata\\ScreenAnswer\\door.running")
(R / "parent.json").write_text(read("appdata\\ScreenAnswer\\door.json"))
(R / "go1").write_text("")           # the phone page is opened: it starts knocking
at = time.time()
check("the door starts the real Ace", wait(lambda: " start " in read("ace.log"), 30), read("ace.log"))
check("marked as opened by the phone", " 1 " in read("ace.log").split("\n")[0], read("ace.log")[:200])
check("the phone gets in with its PIN", wait(lambda: " in\n" in read("phone.log"), 30), (read("phone.log"), read("ace.log")))
print("   from the first knock to in: %.1fs (Ace closed for a while before)" % (time.time() - at), flush=True)
check("Ace says why it is here", wait(lambda: "said: Your phone opened me." in read("ace.log"), 8), read("ace.log"))
time.sleep(4)
check("the running Ace keeps the same door", read("appdata\\ScreenAnswer\\door.running") == first and ns["door_running"](),
      (first, read("appdata\\ScreenAnswer\\door.running")))
(R / "quit").write_text("")
check("on Quit a few words are left on screen", wait(note_up, 8), read("ace.log"))
check("the open phone page is told", wait(lambda: "bye" in read("phone.log"), 6), read("phone.log"))
k = ctypes.WinDLL("kernel32"); k.OpenMutexW.restype = ctypes.c_void_p
def running(n):
    h = k.OpenMutexW(0x100000, False, n)
    if h: k.CloseHandle(ctypes.c_void_p(h))
    return bool(h)
check("then Ace ends, and its mutex with it", wait(lambda: not running("Local\\AceRunning"), 30))
check("the door stays", running("Local\\AceDoor"), (read("appdata\\ScreenAnswer\\door.stamp"), read("appdata\\ScreenAnswer\\door.running")))
check("and the words go by themselves", wait(lambda: not note_up(), 8))
time.sleep(16)
check("the page knocks on at the PIN screen, and Ace stays closed", read("phone.log").count("knocking at the PIN") >= 4
      and read("ace.log").count(" start ") == 1, (read("ace.log"), read("phone.log")))
(R / "rest").write_text("")          # the page is put away
time.sleep(30)                       # (the relay forgets a knock after 25 s)
(R / "go2").write_text(""); at = time.time()
check("opening the page again opens Ace again", wait(lambda: read("ace.log").count(" start ") == 2, 40), read("ace.log"))
check("and it gets in", wait(lambda: read("phone.log").count(" in\n") == 2, 25), read("phone.log"))
print("   second time: %.1fs" % (time.time() - at), flush=True)
print(read("ace.log")); print(read("phone.log")); print("error.log:", read("appdata\\ScreenAnswer\\error.log")[-1500:])
(R / "quit").write_text("")
k.OpenMutexW.restype = ctypes.c_void_p
check("the second Ace also ends on Quit", wait(lambda: not running("Local\\AceRunning"), 20), read("ace.log")[-600:])
(R / "appdata" / "ScreenAnswer" / "door.stamp").write_text("off")
check("and the door leaves when stopped", wait(lambda: not running("Local\\AceDoor"), 8))
print(read("ace.log")[-500:])
print("%d/%d END" % (sum(ok), len(ok)), flush=True)
os._exit(0)
