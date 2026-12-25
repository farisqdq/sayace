
import os, sys, time, threading, json, re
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



HOLD = threading.Event(); woke = []; moves = []; acted = []
ns["claude_warm_ok"] = lambda: True; ns["find_claude"] = lambda: "claude"; ns["short_text"] = lambda *a, **k: ""; ns["chat_name"] = lambda *a: None; ns["claude_talk_ready"] = lambda *a: None
ns["capture_png"] = lambda *a, **k: (ns["blank_png"](), None); ns["let_go"] = lambda b: None
class Dev:
    real = True
    def __init__(s, *a): pass
    def __getattr__(s, n): return lambda *a, **k: acted.append(n)
    def rect(s): return (0, 0, 1000, 700)
    def elements(s): return []
    def where(s): return "Desktop"
ns["ScreenDevice"] = Dev
MODE = {"browser": "none", "move": "quick"}
def connect():
    if MODE["browser"] == "stuck": HOLD.wait(); woke.append("browser")
    raise RuntimeError()
ns["connect_browser"] = connect
def move(client, config, png, ask):
    moves.append(time.time())
    if MODE["move"] == "stuck": HOLD.wait(); woke.append("move"); return {"action": "type", "text": "too late", "point": [100, 100], "note": "typing"}, "claude"
    return {"action": "done", "note": "Did it."}, "claude"
ns["task_move"] = move

def frozen():   # part 2: the window never comes back
    try:
        ns["HANG_GRACE"] = 0; time.sleep(1.5); box = ns["box_ref"][0]; steady(box); t = time.time(); gone = []; told = []
        ns["restart"] = lambda: (gone.append(time.time()), time.sleep(99)); ns["portal_tell"] = lambda **w: told.append(w.get("text"))
        real_exit = os._exit; ends = []; ns["os"]._exit = lambda code: (ends.append(time.time()), time.sleep(99))
        ns["DATA_DIR"].joinpath("restarted.txt").unlink(missing_ok=True); time.sleep(2); t = time.time(); box.root.after(0, lambda: time.sleep(75))
        while time.time() - t < 72 and not ends: time.sleep(.1)
        check("a window that never comes back: Ace starts again", gone and 35 < gone[0] - t < 60, (gone, t)); check("and goes, even when the tidying up hangs", ends and gone and 2 < ends[0] - gone[0] < 6, (ends, gone))
        check("the phone is told", len([w for w in told if w and "estart" in w]) == 2, told); check("and the fresh one knows why", "I froze" in str(ns["restart_note"]()))
    except Exception:
        import traceback; traceback.print_exc()
    print(f"{sum(ok)}/{len(ok)} END", flush=True); real_exit(0)


def drive():
    if sys.argv[1:] == ["2"] or os.environ.get("PART") == "2": return frozen()
    try:
        time.sleep(1.5); box = ns["box_ref"][0]; root = box.root; steady(box); o = ns["options"]; busy = ns["busy"]
        o.update(voice_reply=False, calls=True, wake=False, safe=False, follow_up=False, reminders=[], schedules=[])
        def ui(f): done = threading.Event(); root.after(0, lambda: (f(), done.set())); done.wait(15)
        def wait(f, sec=12):
            e = time.time() + sec
            while time.time() < e and not f(): time.sleep(.01)
            return f()
        idle = lambda: not busy.is_set() and not ns["auto_running"]
        said = lambda: [str(i.get("text")) for i in box.chat_log if i.get("kind") != "run"]
        log = lambda: ns["ERROR_LOG"].read_text(encoding="utf-8") if ns["ERROR_LOG"].exists() else ""
        ui(box.new_chat); time.sleep(.3)
        ui(lambda: box.start_task("the first one")); check("a job runs and ends", wait(idle), ns["auto_running"])
        # ---- the step itself never comes back
        MODE["move"] = "stuck"; n = len(moves); ui(lambda: box.start_task("the second one")); check("it is at a step", wait(lambda: len(moves) > n))
        t = time.time(); ui(box.stop_task); check("Stop ends a job whose step never answers", wait(idle, 10), ns["auto_running"]); took = time.time() - t
        check("within five seconds", took < 5.5, took); check("it says so", any("stuck, so I cut it off" in x for x in said()), said()[-3:]); check("where it stood is in the log", "a job stood still" in log() and "HOLD.wait" in log() or "move" in log(), log()[-600:])
        stood = box.job_thread; MODE["move"] = "quick"; n = len(said()); ui(lambda: box.start_task("the third one")); check("the next job works", wait(lambda: any("Did it." in x for x in said()[n:]), 12) and idle(), said()[n:])
        ui(lambda: box.start_task("the fourth one")); time.sleep(.02); acted.clear(); before = len(said()); HOLD.set(); stood.join(5); time.sleep(1); wait(idle)
        check("the old one woke up, did nothing and went", not stood.is_alive() and woke == ["move"] and not [a for a in acted if a in ("type", "click", "type_at", "press", "enter_text")], (stood.is_alive(), woke, acted)); check("and said nothing", not any("Stopped" in x for x in said()[before:]), said()[before:])
        check("busy is off", idle())
        # ---- the browser never answers
        HOLD.clear(); MODE["browser"] = "stuck"; ui(lambda: box.start_task("the fifth one")); time.sleep(.5); t = time.time(); ui(box.stop_task)
        check("Stop ends a job that waits for a browser", wait(idle, 10)); MODE["browser"] = "none"; HOLD.set(); time.sleep(.5); check("still idle when it wakes", idle())
        # ---- twice Stop, and a job that ends by itself
        HOLD.clear(); MODE["move"] = "stuck"; n = len(moves); ui(lambda: box.start_task("the sixth one")); wait(lambda: len(moves) > n); ui(box.stop_task); time.sleep(.3); ui(box.stop_task); HOLD.set(); wait(idle); time.sleep(4.5)
        check("one that does hear Stop ends in the usual way", idle() and not "cut it off" in said()[-1], said()[-2:])
        # ---- slow steps are told about, and given up on
        HOLD.clear(); n = len(moves); ui(lambda: box.start_task("the seventh one")); wait(lambda: len(moves) > n); time.sleep(.7); box.step_at = time.time() - 200
        check("told after three minutes", wait(lambda: any("three minutes" in x for x in said()), 4) and ns["auto_running"]); time.sleep(1.5); check("told once", sum("three minutes" in x for x in said()) == 1)
        box.step_at = time.time() - 740; check("cut off after twelve", wait(idle, 5) and "twelve minutes" in said()[-1], said()[-2:]); HOLD.set()
        # ---- a program that leaves something behind which keeps its pipe open
        py = sys.executable; child = "import subprocess, sys, time; subprocess.Popen([sys.executable, '-c', 'import time; time.sleep(40)']); print('here', flush=True); "
        t = time.time(); code, out, err = ns["run_through"]([py, "-c", child], "", None, None, 30); check("a pipe kept open does not hold it", "here" in out and time.time() - t < 12, (out, time.time() - t))
        t = time.time()
        try: ns["run_through"]([py, "-c", child + "time.sleep(40)"], "", None, None, 3); check("too long is an error", False)
        except ns["subprocess"].TimeoutExpired: check("too long is an error, on time", time.time() - t < 10, time.time() - t)
        flag = threading.Event(); threading.Timer(1.5, flag.set).start(); t = time.time(); code, out, err = ns["run_through"]([py, "-c", child + "time.sleep(40)"], "", None, None, 30, flag.is_set)
        check("and Stop ends it at once", err == "stopped" and time.time() - t < 8, (err, time.time() - t))
        code, out, err = ns["run_through"]([py, "-c", "import sys; d = sys.stdin.read(); print(len(d)); sys.stderr.write('oops'); sys.exit(3)"], "x" * 300000, None, None, 20); check("what goes in and comes out", (code, out.strip(), err) == (3, "300000", "oops"), (code, out[:50], err))
        # ---- "restart yourself"
        R = ns["wants_restart"]; yes = ["restart yourself", "Restart Ace.", "Ace, restart", "hey ace restart please", "please restart ace", "turn yourself off and on again"]; no = ["restart", "restart my pc", "restart the song", "restart the app", "remind me to restart ace tomorrow", "ace restart my computer"]
        check("restart yourself", all(map(R, yes)) and not any(map(R, no)), ([w for w in yes if not R(w)], [w for w in no if R(w)]))
        # ---- the window hangs
        gone = []; real = ns["restart_now"]; ns["restart_now"] = lambda why: (gone.append((time.time(), why)), time.sleep(99))
        ns["log_line"] = (lambda f: lambda where, words: (hung.append(where), f(where, words)))(ns["log_line"]); hung = []
        root.after(0, lambda: time.sleep(22)); t = time.time(); check("a window that hangs is noticed", wait(lambda: "the window stands still" in hung, 30), hung); print("   noticed after", round(time.time() - t, 1), flush=True)
        check("one that recovers is left alone", not wait(lambda: gone, 12), gone)
        ns["DATA_DIR"].joinpath("restarted.txt").write_text(f"{time.time():.0f} I froze."); check("what it says afterwards", ns["restart_note"]() == "I froze." and ns["restart_note"]() is None)
        print(f"{sum(ok)}/{len(ok)} END", flush=True)
    except Exception:
        import traceback; traceback.print_exc(); print("END", flush=True)
    os._exit(0)
import sys
Box = ns["AnswerBox"]; ns["box_ref"] = []; orig = Box.__init__
def init(self, *a, **k): orig(self, *a, **k); ns["box_ref"].append(self)
Box.__init__ = init
threading.Thread(target=drive, daemon=True).start(); ns["main"]()
