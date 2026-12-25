# Quit with a job running and the door in effect: Ace stops at once, as it always has, and the words stay on their own.
# One process is Ace (CHILD), this one watches it from outside.
import os, sys, time, ctypes, subprocess
from pathlib import Path
CHILD = os.environ.get("F_CHILD") == "1"
# Ace waits for its own start-up timers (25 s) before the process can end, with or without the door. "early" in the name:
# Quit while they are still pending; otherwise after them.
EARLY = "early" in os.path.basename(__file__)
R = Path(os.environ["APPDATA"] if CHILD else os.environ["APPDATA"] + "\\f_stopquit")
def note_down(*what):
    with open(R / "acted.txt", "a") as f:
        f.write("%f " % time.time() + " ".join(str(w) for w in what) + "\n")

import os, time, threading, json, re
ns = {"__name__": "sa"}; exec(compile(open(os.environ.get("APP", r"Z:\home\user\sayace\screen_answer.pyw"), encoding="utf-8").read(), "screen_answer", "exec"), ns)
for n in ("extension_server", "launcher_watch"): ns[n] = lambda *a: None
ns["wake_watch"] = lambda *a: None
ok = []
def check(name, good, extra=""): ok.append(bool(good)); print(("PASS " if good else "FAIL ") + name, extra if not good else "", flush=True)
def steady(box):
    import sys, traceback
    main = threading.main_thread().ident; last = [time.time()]
    def beat(): last[0] = time.time(); box.root.after(50, beat)
    e = time.time() + 40
    while time.time() < e:
        try: box.root.after(0, beat); break
        except RuntimeError: time.sleep(.5)
    def watch():
        told = 0
        while True:
            time.sleep(.1)
            if time.time() - last[0] > .7 and time.time() - told > 3: told = time.time(); print("   window busy:", "".join(traceback.format_stack(sys._current_frames()[main])[-4:]), flush=True)
    threading.Thread(target=watch, daemon=True).start()


whole = []; MOVE = {"wait": .4, "started": 0}; jobs = []; asks = []; ANS = {"boom": False}
def fake_move(client, config, png, ask):
    MOVE["started"] += 1; end = time.time() + MOVE["wait"]
    while time.time() < end: time.sleep(.02)
    job = re.search(r"Job: (.*)", ask)[1]; jobs.append(job); whole.append(ask); return {"action": "done", "note": "Did " + job}, "claude"
ns["task_move"] = fake_move
class Talk:
    def ask(s, message, model, timeout, on=None):
        t = json.loads(message)["message"]["content"][0]["text"].split("The user says: ")[1]; asks.append(t); time.sleep(.3)
        if ANS["boom"]: raise SystemError("boom")
        return {"result": "JOB" if "job please" in t else "Answer to " + t}
    def rest(s): pass
    def close(s): pass
ns["claude_talk"] = Talk(); ns["claude_warm_ok"] = lambda: True; ns["find_claude"] = lambda: "claude"; ns["short_text"] = lambda *a, **k: ""; ns["connect_browser"] = lambda: (_ for _ in ()).throw(RuntimeError()); ns["chat_name"] = lambda *a: None
ns["capture_png"] = lambda *a, **k: (ns["blank_png"](), None)
ns["claude_talk_ready"] = lambda *a: None
class Dev:
    real = True
    def __init__(s, *a): pass
    def __getattr__(s, n): return lambda *a, **k: None
    def rect(s): return (0, 0, 1000, 700)
    def elements(s): return []
    def where(s): return "Desktop"
ns["ScreenDevice"] = Dev; ns["let_go"] = lambda b: None
for n in ("door_watch", "update_loop", "follow_rename", "set_startup", "set_start_menu", "get_speech", "crash_worker", "claude_watch"): ns[n] = lambda *a, **k: None
def child():
    time.sleep(1.5); box = ns["box_ref"][0]; root = box.root
    o = ns["options"]; o.update(voice_reply=False, calls=True, wake=False, safe=False, follow_up=False, quiet_until=0, my_voice=False, local_model="", **{"yield": False, "ask": False, "games": False})
    def ui(f): done = threading.Event(); root.after(0, lambda: (f(), done.set())); done.wait(15)
    class Dev2(Dev):
        def __getattr__(s, n): return lambda *a, **k: note_down("act", n)
    ns["ScreenDevice"] = Dev2
    count = [0]
    def move(client, config, png, ask):
        time.sleep(.3); count[0] += 1
        return {"action": "key", "text": "tab", "note": "Step %d" % count[0]}, "claude"
    ns["task_move"] = move
    ns["DOOR"]["ok"] = True; ns["door_wanted"] = lambda: True; ns["door_running"] = lambda: True  # the door is in effect
    ns["DATA_DIR"].mkdir(parents=True, exist_ok=True)
    def go(): box.open_chat(); box.chat_entry.delete(0, "end"); box.chat_entry.insert(0, "open the long form"); box.chat_send()
    ui(go)
    time.sleep(6 if EARLY else 28)
    note_down("quit"); ns["events"].put(("quit", None))

def parent():
    import shutil
    shutil.rmtree(R, ignore_errors=True); R.mkdir(parents=True)
    user32 = ctypes.WinDLL("user32"); user32.FindWindowW.restype = ctypes.c_void_p; user32.IsWindowVisible.argtypes = [ctypes.c_void_p]
    def note_up():
        w = user32.FindWindowW(None, "Ace is closed")
        return bool(w and user32.IsWindowVisible(w))
    def lines():
        try: return [line.split(" ", 2) for line in (R / "acted.txt").read_text().split("\n") if line]
        except OSError: return []
    ace = subprocess.Popen([sys.executable, __file__], env=dict(os.environ, F_CHILD="1", APPDATA=str(R)),
                           stdout=open(R / "child.out", "w"), stderr=subprocess.STDOUT)
    end = time.time() + 60
    while time.time() < end and not any(l[1] == "quit" for l in lines()): time.sleep(.05)
    asked = next((float(l[0]) for l in lines() if l[1] == "quit"), 0)
    check("a job was pressing keys", sum(l[1] == "act" for l in lines()) >= 2, (lines(), (R / "child.out").read_text()[-1500:]))
    end = time.time() + (30 if EARLY else 15)
    while time.time() < end and ace.poll() is None: time.sleep(.05)
    took = time.time() - asked
    check("Ace itself ends" if EARLY else "Ace itself ends at once", ace.poll() is not None and (EARLY or took < 2.5), (took, ace.poll()))
    print("   from Quit to the end of the process: %.2fs" % took, flush=True)
    end = time.time() + 6
    while time.time() < end and not note_up() and not EARLY: time.sleep(.1)
    EARLY or check("the words are on screen after Ace has ended", note_up() and ace.poll() is not None)
    try:
        from PIL import ImageGrab; time.sleep(.5); ImageGrab.grab().save(os.environ["APPDATA"] + "\\f_note.png")
    except Exception as e: print("   no picture", e)
    late = [l for l in lines() if l[1] == "act" and float(l[0]) > asked + .5]
    check("after Quit, Ace does nothing more on the PC", not late, late[:5])
    end = time.time() + 8
    while time.time() < end and note_up(): time.sleep(.2)
    check("the words go by themselves", not note_up())
    data = list(R.rglob("door.quit"))
    check("a quit mark is left for the door", len(data) == 1, data)
    ns["DATA_DIR"] = data[0].parent if data else R
    ns["ace_mark"]()
    check("and the next Ace takes it away", not list(R.rglob("door.quit")))
    log = list(R.rglob("error.log"))
    check("nothing about it in error.log", not any("phone can still" in p.read_text(errors="replace") for p in log), log and log[0].read_text(errors="replace")[-800:])
    print("%d/%d END" % (sum(ok), len(ok)), flush=True); os._exit(0)

Box = ns["AnswerBox"]; ns["box_ref"] = []; orig = Box.__init__
def init(self, *a, **k): orig(self, *a, **k); ns["box_ref"].append(self)
Box.__init__ = init
if CHILD:
    threading.Thread(target=child, daemon=True).start(); ns["main"]()
    note_down("main ended", ns["auto_stop"].is_set())
else:
    parent()
