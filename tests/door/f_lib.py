# Shared by the door's tests: the app loaded without its window, a test data folder, a stand-in relay.
import os, sys, time, json, threading, ctypes, shutil, subprocess, socket
from pathlib import Path
from ctypes import wintypes
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

for name in ("http_proxy", "https_proxy", "HTTP_PROXY", "HTTPS_PROXY", "all_proxy", "ALL_PROXY"):
    os.environ.pop(name, None)
os.environ["no_proxy"] = "*"
RUNTIME = os.environ["LOCALAPPDATA"] + r"\ScreenAnswer\runtime\python"
sys.executable = RUNTIME + r"\pythonw.exe"      # as on an installed PC
ns = {"__name__": "sa"}
exec(compile(open(os.environ["APP"], encoding="utf-8").read(), "screen_answer", "exec"), ns)
ROOT = Path(os.environ["APPDATA"]) / "f_door_test"
shutil.rmtree(ROOT, ignore_errors=True)
ROOT.mkdir(parents=True)
shutil.rmtree(Path(os.environ["LOCALAPPDATA"]) / "ScreenAnswer" / "door", ignore_errors=True)
os.environ["F_DIR"] = str(ROOT)
ns["DATA_DIR"] = ROOT
ns["SETTINGS_FILE"], ns["PORTAL_FILE"], ns["ERROR_LOG"] = ROOT / "settings.json", ROOT / "phones.bin", ROOT / "error.log"
options = ns["options"]

ok = []
def check(name, good, extra=""):
    ok.append(bool(good))
    print(("PASS " if good else "FAIL ") + name, "" if good else extra, flush=True)
def done():
    print("%d/%d END" % (sum(ok), len(ok)), flush=True)
    os._exit(0)
def wait(f, sec=12):
    end = time.time() + sec
    while time.time() < end and not f():
        time.sleep(.1)
    return f()

RELAY = {"mode": "quiet", "knock": [], "looks": 0, "asked": []}
class Relay(BaseHTTPRequestHandler):
    def log_message(self, *a): pass
    def do_GET(self):
        RELAY["looks"] += 1
        asked = self.path.split("look=")[-1].split(",")
        RELAY["asked"] = asked
        mode = RELAY["mode"]
        if mode == "down":
            self.close_connection = True
            return
        body = {"knock": [r for r in asked if r in RELAY["knock"]]} if mode != "unknown" else {"knock": ["f" * 32]}
        out = {"rubbish": b"<html>nope", "list": b"[1,2]", "string": json.dumps({"knock": asked[0]}).encode(),
               "huge": b"x" * 500000, "null": b"null"}.get(mode, json.dumps(body).encode())
        self.send_response(500 if mode == "error" else 200)
        self.send_header("content-length", str(len(out)))
        self.end_headers()
        try: self.wfile.write(out)
        except OSError: pass
server = ThreadingHTTPServer(("127.0.0.1", 0), Relay)
server.handle_error = lambda *a: None
threading.Thread(target=server.serve_forever, daemon=True).start()
ns["PORTAL_URL"] = "http://127.0.0.1:%d" % server.server_address[1]

KEY = os.urandom(32).hex()
def add_phone(key=KEY, **more):
    ns["change_phones"](lambda d: d["phones"].append(dict({"id": os.urandom(4).hex(), "name": "Test phone", "key": key,
                        "salt": "00", "pin": "11" * 64, "fails": 0, "added": time.time(), "last": time.time()}, **more)))
ROOM = ns["derive"](bytes.fromhex(KEY), b"ace room", 16).hex()

FAKE = str(ROOT / "f_fake.py")
Path(FAKE).write_text(r'''
import ctypes, os, time
D = os.environ["F_DIR"]
open(D + "\\started.txt", "a").write("%f %s %d\n" % (time.time(), os.environ.get("ACE_BY_PHONE"), os.getpid()))
if os.path.exists(D + "\\fail"):
    raise SystemExit
k = ctypes.WinDLL("kernel32")
k.CreateMutexW.restype = ctypes.c_void_p
mutex = k.CreateMutexW(None, False, "Local\\AceRunning")
end = time.time() + 80
while not os.path.exists(D + "\\close") and time.time() < end:
    time.sleep(.2)
''')

def started():
    try: return (ROOT / "started.txt").read_text().split("\n")[:-1]
    except OSError: return []

def door_pid():
    try:
        parts = (ROOT / "door.running").read_text().split()
        return int(parts[1]) if ns["door_running"]() else 0
    except (OSError, IndexError, ValueError):
        return 0

def fake_ace():
    """A running Ace that was not started by the door (the test ends it by close file or by killing it)."""
    env = dict(os.environ); env.pop("ACE_BY_PHONE", None)
    return subprocess.Popen([sys.executable, FAKE], env=env)

def close_aces():
    (ROOT / "close").write_text("")
    wait(lambda: not running("Local\\AceRunning"), 8)
    (ROOT / "close").unlink()

def running(name):
    k = ctypes.WinDLL("kernel32")
    k.OpenMutexW.restype = ctypes.c_void_p
    k.CloseHandle.argtypes = [ctypes.c_void_p]
    h = k.OpenMutexW(0x100000, False, name)
    if h: k.CloseHandle(h)
    return bool(h)

def fast(**more):
    ns["DOOR_TIMES"].update({"grace": 3, "look": 1, "gap": 6, "wait": 8, "rest": 14, "settle": 4, "peek": 2, "hush": 30, "tick": .5}, **more)
    sys.argv[0] = FAKE

def tend():
    ns["door_tend"]()
