"""The update check: trying out a new version holds up all of Ace, so it is done only for a new one, and not in a call."""
import builtins, io, os, re, sys, threading, time, urllib.error, urllib.request
sys.path.insert(0, os.path.dirname(__file__))
from load import load
bad = 0
def check(name, good, extra=""):
    global bad
    bad += not good
    print(("PASS " if good else "FAIL ") + name, extra if not good else "")
page, tried, told, failed, CALL = {"text": ""}, [], [], [], {"on": False}
class Reply(io.BytesIO):
    headers = {"ETag": "tag"}
class fake:
    Request = urllib.request.Request
    @staticmethod
    def urlopen(*a, **k): return Reply(page["text"].encode())
class lib: request, error = fake, urllib.error
class events: put = staticmethod(told.append)
def compile_(source, *a): tried.append(time.time()); return builtins.compile(source, *a)
NOTE, WAITS, ASKED = {"now": None}, {"number": ""}, []
ns = load(["check_for_update", "update_now"], {"urllib": lib, "events": events, "compile": compile_, "CALL": CALL, "APP_VERSION": "5.0", "UPDATE_URL": "https://x.example/a.txt", "update_etag": None, "auto_running": False, "version_note": lambda: NOTE["now"], "VERSION_WAITS": WAITS,
                                "report_failure": lambda *a: failed.append(a)})
def run(text, announce=False):
    tried.clear(); told.clear(); failed.clear(); page["text"] = text; ns["check_for_update"](announce)
run('APP_VERSION = "5.0"\n'); check("the same version is not tried out", not tried and not told and not failed)
run('APP_VERSION = "5.0"\n', True); check("   and is said to be up to date when asked", told == [("update_status", "Up to date")], told)
run('APP_VERSION = "5.1"\n'); check("a new one is, and is told", len(tried) == 1 and told == [("update", "5.1")], (tried, told))
run('APP_VERSION = "5.1"\nx = (\n'); check("a broken one is not taken", tried and not told and failed, (told, failed))
run("<html>sorry</html>"); check("a page that is no program is not taken", not told and failed, (told, failed))
NOTE["now"] = {"left": ["5.1"], "use": "5.0"}; run('APP_VERSION = "5.1"\n'); check("the one they went back from is not offered again", not told and not tried and not failed, told)
run('APP_VERSION = "5.1"\n', True); check("   only when they ask", told == [("update", "5.1")], told); run('APP_VERSION = "5.2"\n'); check("   and a newer one is", told == [("update", "5.2")], told); NOTE["now"] = None
check("which one is on the site is remembered, for going back past it", WAITS["number"] == "5.2", WAITS)
CALL["on"] = True; threading.Timer(1.2, lambda: CALL.update(on=False)).start(); began = time.time(); run('APP_VERSION = "5.1"\n')
check("in a call it waits until the call is over", tried and tried[0] - began > 1 and told, (tried and tried[0] - began, told))
tried.clear(); page["text"] = 'APP_VERSION = "5.0"\n'; check("asked for, up to date", "up to date" in ns["update_now"]() and not tried)
print("all good" if not bad else f"{bad} FAILED"); sys.exit(bool(bad))
