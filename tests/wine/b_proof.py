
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
    ready = []
    def ask(s, message, model, timeout, on=None):
        t = json.loads(message)["message"]["content"][0]["text"].split("The user says: ")[1]; asks.append(t); time.sleep(.3)
        if ANS["boom"]: raise SystemError("boom")
        return {"result": "JOB" if "job please" in t else "Answer to " + t}
    def rest(s): pass
ns["claude_talk"] = Talk(); ns["claude_warm_ok"] = lambda: True; ns["find_claude"] = lambda: "claude"; ns["short_text"] = lambda *a, **k: ""; ns["connect_browser"] = lambda: (_ for _ in ()).throw(RuntimeError()); ns["chat_name"] = lambda *a: None
ns["real_capture"] = ns["capture_png"]; ns["capture_png"] = lambda *a, **k: (ns["blank_png"](), None)
ns["claude_talk_ready"] = lambda *a: None
class Dev:
    real = True
    def __init__(s, *a): pass
    def __getattr__(s, n): return lambda *a, **k: None
    def rect(s): return (0, 0, 1000, 700)
    def elements(s): return []
    def where(s): return "Desktop"
ns["ScreenDevice"] = Dev; ns["let_go"] = lambda b: None
def drive():
    try:
        time.sleep(1.5); box = ns["box_ref"][0]; root = box.root; steady(box); o = ns["options"]; o.update(voice_reply=False, calls=False, wake=False, safe=False, follow_up=False, quiet_until=0, my_voice=False, local_model="")
        def ui(f): done = threading.Event(); root.after(0, lambda: (f(), done.set())); done.wait(15)
        def wait(f, sec=12):
            e = time.time() + sec
            while time.time() < e and not f(): time.sleep(.05)
            return f()
        import shutil
        qc = ns["quick_command"]
        folder = ns["made_folder"]() / "Handed in"
        shutil.rmtree(folder, ignore_errors=True)
        o.update(ask=True, countdown=0, safe=False, folder="", yield_=False)
        o["yield"] = False
        ns["check_hand_in"] = lambda *a: ""
        BUTTON = {"text": "Turn in"}
        busy = ns["busy"]
        def typed(t):
            def go(): box.open_chat(); box.chat_entry.delete(0, "end"); box.chat_entry.insert(0, t); box.chat_send()
            ui(go)
        class Dev2(ns["ScreenDevice"]):
            def elements(s): return [{"kind": "button", "text": BUTTON["text"], "x": 10, "y": 10}]
            def where(s): return "History Essay - Google Classroom"
            def again(s, entry): return (10, 10)
            def click(s, x, y): pass
        ns["ScreenDevice"] = Dev2
        seen = []
        def move(client, config, png, ask):
            done = len(seen) > (0 if ns["auto_submit"] else 1)
            seen.append(ask)
            return ({"action": "done", "note": "Turned in."} if done else {"action": "click", "target": 1, "note": "I'm pressing the button"}), "claude"
        ns["task_move"] = move
        saved = lambda: sorted(p.name for p in folder.glob("*.png")) if folder.exists() else []
        def run(job):
            del seen[:]
            typed(job)
            if not ns["auto_submit"] and wait(lambda: box.chat_waiting == "confirm", 8):
                check("asked before handing in, and no picture yet", not saved(), saved())
                ui(lambda: box.answer_task(True))
            wait(lambda: not busy.is_set() and not ns["auto_running"] and seen, 20); time.sleep(.5)
        ns["auto_submit"] = False
        run("open and turn in my history essay")
        names = saved()
        check("pressing Turn in saves one picture, named for the page and the job", len(names) == 1 and names[0].startswith("History Essay - Google Classroom - open and turn in my history essay 20"), (names, box.chat_log[-3:]))
        check("it is a PNG", names and (folder / names[0]).read_bytes()[:4] == b"\x89PNG")
        ns["auto_submit"] = True
        shutil.copy(folder / names[0], folder.parent / "keep.png") if names else None
        BUTTON["text"] = "Next page"
        run("open the next page")
        check("an ordinary button saves nothing", len(saved()) == 1, saved())
        BUTTON["text"] = "Submit"
        good_capture = ns["capture_png"]
        ns["capture_png"] = lambda *a, **k: 1 / 0
        ns["capture_png"] = lambda rect=None, edge=None: (ns["blank_png"](), None) if edge else 1 / 0
        run("open and submit the lab")
        check("a picture that fails does not stop the job", any(i.get("kind") == "run" and i.get("state") == "done" for i in box.chat_log[-3:]) or "Turned in" in str(box.chat_log[-3:]), box.chat_log[-3:])
        ns["capture_png"] = ns["real_capture"]; ns["browser"] = None
        opened = []; os.startfile = lambda p, *a: opened.append(str(p))
        said = qc("did i turn in my history essay")
        check("did I turn in: date, time, folder opened", said.startswith("I saved proof on ") and "History Essay" in said and opened == [str(folder)], (said, opened))
        check("none saved", qc("did i submit my chemistry quiz") == "I have no proof saved for that.", qc("did i submit my chemistry quiz"))
        said = qc("save proof of this")
        check("save proof of this: a real picture of the screen", said.startswith("Saved as proof: ") and len(saved()) == 2 and max((folder / n).stat().st_size for n in saved()) > 500, (said, saved()))
        said = qc("save proof of this")
        check("twice in one second keeps both", len(saved()) == 3, saved())
        spoken = []; box.spoken_request = lambda words, reply=None, checked=False: spoken.append(reply)
        ui(lambda: box.heard("Did I hand in my history essay?")); wait(lambda: spoken, 8)
        check("by voice", spoken and str(spoken[0]).startswith("I saved proof on"), spoken)
    except Exception:
        import traceback; check("ran through", False, traceback.format_exc())
    print("%d/%d END" % (sum(ok), len(ok)), flush=True); os._exit(0)
Box = ns["AnswerBox"]; ns["box_ref"] = []; orig = Box.__init__
def init(self, *a, **k): orig(self, *a, **k); ns["box_ref"].append(self)
Box.__init__ = init
threading.Thread(target=drive, daemon=True).start(); ns["main"]()
