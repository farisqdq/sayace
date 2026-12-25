# Reviewer: Ace opened by hand, the real phone page connected, the user quits Ace on the PC and touches nothing else.
import os, sys, time, json, shutil, ctypes, subprocess
from pathlib import Path
R = Path(os.environ["APPDATA"]) / "f_e2e"
os.environ["F_DIR"] = str(R)
os.environ["APPDATA"] = str(R / "appdata")
for name in ("http_proxy", "https_proxy", "HTTP_PROXY", "HTTPS_PROXY", "all_proxy", "ALL_PROXY"):
    os.environ.pop(name, None)
os.environ["no_proxy"] = "*"
os.environ["F_TIMES"] = "{}"   # the real times: 10 s grace, 8 s looks
url = os.environ["F_URL"]
sys.executable = os.environ["LOCALAPPDATA"] + r"\ScreenAnswer\runtime\python\pythonw.exe"
sys.argv[0] = os.path.abspath("f_ace.py")
sys.version = subprocess.check_output([sys.executable.replace("pythonw", "python"), "-c", "import sys; print(sys.version, end='')"]).decode()
ns = {"__name__": "sa"}
exec(compile(open(os.environ["APP"], encoding="utf-8").read(), "screen_answer", "exec"), ns)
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
ns["options"].update(portal=True, phone_opens=True, safe=False, welcomed=True, wake=False, voice_reply=False, tuned=100,
                     seen_version="0", awake=False, start_menu=False, games=False)
ns["save_settings"]()
key, salt = os.urandom(32).hex(), os.urandom(16).hex()
ns["change_phones"](lambda d: d["phones"].append({"id": "abc", "name": "Test phone", "key": key, "salt": salt,
                    "pin": ns["pin_hash"]("1234", salt), "fails": 0, "added": time.time(), "last": time.time()}))
(R / "key.txt").write_text(key)
k = ctypes.WinDLL("kernel32"); k.OpenMutexW.restype = ctypes.c_void_p
def running(n):
    h = k.OpenMutexW(0x100000, False, n)
    if h: k.CloseHandle(ctypes.c_void_p(h))
    return bool(h)
mine = subprocess.Popen(ns["startup_command"](), creationflags=0x00000008)
check("Ace and its door are up", wait(lambda: running("Local\\AceDoor") and running("Local\\AceRunning"), 40))
(R / "go1").write_text("")
check("the real page gets in", wait(lambda: "inside=true" in read("page.log"), 30), read("page.log"))
time.sleep(3)
(R / "quit").write_text("")
check("Ace quits", wait(lambda: mine.poll() is not None, 30))
quit_at = time.time()
again = wait(lambda: read("ace.log").count(" start ") == 2, 35)
check("after Quit, with nobody touching the phone, Ace stays closed", not again,
      "reopened %.1fs after it ended" % (time.time() - quit_at))
print("ace.log:\n" + read("ace.log")); print("page.log:\n" + read("page.log"))
(R / "appdata" / "ScreenAnswer" / "door.stamp").write_text("off")
if again:
    time.sleep(2); (R / "quit").write_text(""); wait(lambda: not running("Local\\AceRunning"), 12)
wait(lambda: not running("Local\\AceDoor"), 8)
print("%d/%d END" % (sum(ok), len(ok)), flush=True)
os._exit(0)
