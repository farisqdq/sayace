"""The PC's side of stop.js: jobs that hang, a window that hangs, and Restart, asked for on the phone."""
import os, sys, time, threading, json
src = open(os.environ["APP"], encoding="utf-8").read()
ns = {"__name__": "sa"}; exec(compile(src, "screen_answer", "exec"), ns)
ns["extension_server"] = lambda: None; ns["launcher_watch"] = lambda: None; ns["PORTAL_URL"] = "http://127.0.0.1:8797"
OUT = r"Z:\opt\ace-rig\seven\t\\"
def put(name, what): open(OUT + name, "w").write(json.dumps(what, default=str))
def ask(name, sec=60):
    e = time.time() + sec
    while time.time() < e:
        if os.path.exists(OUT + name): time.sleep(.1); return True
        time.sleep(.05)
    return False
def wait(f, s=10):
    e = time.time() + s
    while time.time() < e and not f(): time.sleep(.05)
    return f()
try: ns["PORTAL_FILE"].unlink()
except OSError: pass
codes = []; real = ns["qr_code"]; ns["qr_code"] = lambda t: (codes.append(t), real(t))[1]
HOLD = threading.Event(); moves = []; MODE = {"stuck": False}; again = []
class Dev:
    real = True
    def __init__(s, *a): pass
    def __getattr__(s, n): return lambda *a, **k: None
    def rect(s): return (0, 0, 1000, 700)
    def elements(s): return []
    def where(s): return "Desktop"
def move(client, config, png, ask):
    moves.append(1)
    if MODE["stuck"]: HOLD.wait()
    else:
        for _ in range(400):
            if ns["auto_stop"].is_set(): time.sleep(1); break
            time.sleep(.05)
    return {"action": "done", "note": "Did it."}, "claude"
ns.update(ScreenDevice=Dev, task_move=move, claude_warm_ok=lambda: True, find_claude=lambda: "claude", short_text=lambda *a, **k: "", chat_name=lambda *a: None, let_go=lambda b: None,
          capture_png=lambda *a, **k: (ns["blank_png"](), None), claude_talk_ready=lambda *a: None)
def none(): raise RuntimeError()
ns["connect_browser"] = none
def drive():
    try:
        time.sleep(4); wait(lambda: ns["box_ref"], 30); box = ns["box_ref"][0]; root = box.root
        for _ in range(60):
            try: root.after(0, lambda: None); break
            except RuntimeError: time.sleep(.5)
        time.sleep(1); ns["options"].update(safe=False, portal=False, countdown=0, awake=True, names=True, voice_reply=False)
        ui = lambda f: root.after(0, f); ns["restart_now"] = lambda why: again.append((time.time(), why))
        ui(box.open_chat); time.sleep(.5); ui(box.connect_phone); wait(lambda: codes, 10); put("s_code", codes[0])
        wait(lambda: ns["load_phones"]()["phones"], 50); wait(lambda: ns["PORTAL"]["inside"], 60); time.sleep(1); put("s_in", 1); ask("p_ready", 40)
        running = lambda: ns["auto_running"]
        ui(lambda: box.start_task("one that hears")); wait(lambda: len(moves) == 1); put("s_job1", 1); ask("p_1", 40); put("s_1", running())
        MODE["stuck"] = True; ui(lambda: box.start_task("one that does not")); wait(lambda: len(moves) == 2); put("s_job2", 1); ask("p_2", 40); put("s_2", running())
        # the window itself hangs in the middle of a job
        ui(lambda: box.start_task("the last one")); wait(lambda: len(moves) == 3); put("s_job3", 1); ui(lambda: time.sleep(26)); time.sleep(.5); put("s_hung", 1); ask("p_restart", 40); time.sleep(1.5); put("s_restart", [w for _, w in again])
        ask("p_word", 40); time.sleep(1.5); put("s_word", len(again)); ask("p_end", 30)
    except Exception:
        import traceback; put("s_error", traceback.format_exc()); time.sleep(3)
    os._exit(0)
Box = ns["AnswerBox"]; ns["box_ref"] = []; orig = Box.__init__
def init(self, *a, **k): orig(self, *a, **k); ns["box_ref"].append(self)
Box.__init__ = init
threading.Thread(target=drive, daemon=True).start(); ns["main"]()
