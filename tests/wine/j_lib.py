# shared by the j_ drivers: loads Ace with fakes for the AI only, and starts real windows of other programs
import os, sys, time, threading, json, re, subprocess, ctypes
from ctypes import wintypes
if os.environ.get("J_OUT"):
    sys.stdout = sys.stderr = open(os.environ["J_OUT"], "a", buffering=1)
ns = {"__name__": "sa"}; exec(compile(open(os.environ.get("APP", r"Z:\home\user\sayace\screen_answer.pyw"), encoding="utf-8").read(), "screen_answer", "exec"), ns)
for n in ("extension_server", "launcher_watch", "wake_watch", "door_watch"): ns[n] = lambda *a, **k: None
asked_ai = []
class Talk:
    ready = []
    def ask(s, message, model, timeout, on=None): asked_ai.append(message); return {"result": "an AI answer"}
    def rest(s): pass
ns["claude_talk"] = Talk(); ns["claude_warm_ok"] = lambda: True; ns["find_claude"] = lambda: "claude"; ns["short_text"] = lambda *a, **k: asked_ai.append(a) or ""
ns["look_text"] = lambda *a, **k: asked_ai.append(a) or "an AI answer"; ns["chat_name"] = lambda *a: None; ns["claude_talk_ready"] = lambda *a: None
ns["connect_browser"] = lambda: (_ for _ in ()).throw(RuntimeError())
ok = []
def check(name, good, extra=""): ok.append(bool(good)); print(("PASS " if good else "FAIL ") + name, extra if not good else "", flush=True)
u = ctypes.WinDLL("user32")
u.FindWindowW.restype = ctypes.c_void_p; u.FindWindowW.argtypes = [ctypes.c_wchar_p, ctypes.c_wchar_p]
u.SetWindowPos.argtypes = [ctypes.c_void_p, ctypes.c_void_p] + [ctypes.c_int] * 4 + [ctypes.c_uint]
u.ShowWindow.argtypes = [ctypes.c_void_p, ctypes.c_int]
u.GetWindowRect.argtypes = [ctypes.c_void_p, ctypes.POINTER(wintypes.RECT)]
u.SetForegroundWindow.argtypes = [ctypes.c_void_p]
u.GetForegroundWindow.restype = ctypes.c_void_p
TMP = os.environ.get("TEMP", ".")
running = []
def open_window(title, colour, x, y, w, h, wait=True):
    log = os.path.join(TMP, "j_%d_%d.json" % (os.getpid(), len(running)))
    p = subprocess.Popen([sys.executable, os.path.join(os.path.dirname(os.path.abspath(__file__)), "j_child.py"), title, colour,
                          str(x), str(y), str(w), str(h), log])
    p.log = log; p.title = title; running.append(p)
    if wait:
        end = time.time() + 15
        while time.time() < end and not u.FindWindowW(None, title): time.sleep(.05)
        time.sleep(.3)
        p.window = u.FindWindowW(None, title)
    return p
def got(p):
    try: return json.loads(open(p.log).read())
    except Exception: return {}
def move(window, x, y): u.SetWindowPos(window, None, int(x), int(y), 0, 0, 0x0001 | 0x0004 | 0x0010)
def top(window):
    # (with no window manager, Wine only restacks what is drawn when "topmost" is switched on and off)
    u.IsWindowVisible.argtypes = [ctypes.c_void_p]
    if not u.IsWindowVisible(window): return  # (Wine would draw a hidden window that is restacked)
    for after in (-1, -2): u.SetWindowPos(window, ctypes.c_void_p(after), 0, 0, 0, 0, 0x0001 | 0x0002 | 0x0010)
def front(window):
    top(window); u.SetForegroundWindow(window); time.sleep(.3)
def rect_of(window):
    r = wintypes.RECT(); u.GetWindowRect(window, ctypes.byref(r)); return (r.left, r.top, r.right, r.bottom)
def count(image, colour, box=None):
    im = image.crop(box) if box else image
    return sum(n for n, c in (im.convert("RGB").getcolors(1 << 24) or []) if c == colour)
MAGENTA, GREEN, BLUE = (255, 0, 255), (0, 200, 0), (0, 0, 255)
def finish():
    for p in running:
        try: p.terminate()
        except Exception: pass
    print("%d/%d END" % (sum(ok), len(ok)), flush=True); os._exit(0)
def start(drive):
    Box = ns["AnswerBox"]; boxes = []; orig = Box.__init__
    def init(self, *a, **k): orig(self, *a, **k); boxes.append(self)
    Box.__init__ = init
    def run():
        try:
            time.sleep(2.5); end = time.time() + 30
            while not boxes and time.time() < end: time.sleep(.2)  # (slow on a machine that was just started)
            time.sleep(.5); box = boxes[0]
            ns["options"].update(voice_reply=False, wake=False, safe=False, follow_up=False, quiet_until=0, my_voice=False, local_model="", never_look=[])
            drive(box)
        except Exception:
            import traceback; check("ran through", False, traceback.format_exc())
        finish()
    threading.Thread(target=run, daemon=True).start(); ns["main"]()
