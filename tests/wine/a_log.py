
import os, time, threading, json, re, sys, tempfile, shutil
BASE = tempfile.mkdtemp(prefix="acea_")
os.environ["APPDATA"] = BASE + "\\appdata"; os.environ["USERPROFILE"] = BASE + "\\Users\\zelda"; os.environ["USERNAME"] = "zelda"
os.makedirs(os.environ["APPDATA"]); os.makedirs(os.environ["USERPROFILE"] + "\\Documents")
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
def drive():
    try:
        time.sleep(1.5); box = ns["box_ref"][0]; root = box.root; o = ns["options"]; o.update(voice_reply=False, calls=True, wake=False, safe=False, follow_up=False, quiet_until=0, my_voice=False, local_model="", countdown=0, job_ears=False); busy = ns["busy"]
        def ui(f): done = threading.Event(); root.after(0, lambda: (f(), done.set())); done.wait(15)
        def wait(f, sec=12):
            e = time.time() + sec
            while time.time() < e and not f(): time.sleep(.05)
            return f()
        def typed(t):
            def go(): box.open_chat(); box.chat_entry.delete(0, "end"); box.chat_entry.insert(0, t); box.chat_send()
            ui(go)
        chat = lambda: [i.get("text", "") for i in box.chat_log]
        idle = lambda: not busy.is_set() and not ns["auto_running"]
        DATA = ns["DATA_DIR"]; q = ns["quick_command"]
        opened = []; os.startfile = lambda p, *a: opened.append(str(p))
        work = BASE + "\\Users\\zelda\\Documents\\work"; os.makedirs(work); o["folder"] = work; o["reach"] = "pc"
        check("empty list", q("what did you do today") == "Nothing yet today.", q("what did you do today"))
        check("empty yesterday", q("what did you do yesterday") == "Nothing from yesterday.")
        for p in ("what did you do", "What have you done today?", "show me what you did", "Ace, activity log", "what've you done today"):
            check("phrase: " + p, q(p) == "Nothing yet today.", q(p))
        for p in ("what did you do with my file", "show me what you did wrong", "what have you done to my pc and why", "activity log in excel"):
            check("left alone: " + p, ns["record_command"](ns["bare_words"](p)) is None)
        SCRIPT = [{"action": "write_file", "text": "list.txt", "content": "eggs", "note": "writing"},
                  {"action": "write_file", "text": "list.txt", "content": "milk", "note": "again"},
                  {"action": "move_file", "text": "list.txt", "content": "shopping.txt", "note": "renaming"},
                  {"action": "open", "text": "https://bob:hunter2@example.com/a?token=abc123&x=1", "note": "opening"},
                  {"action": "run", "text": "net user bob Sup3rSecret", "note": "running"},
                  {"action": "done", "note": "All done."}]
        step = {"n": 0}
        def move(client, config, png, ask):
            step["n"] -= "has just approved" in ask
            m = SCRIPT[min(step["n"], len(SCRIPT) - 1)]; step["n"] += 1; time.sleep(.3); return m, "claude"
        ns["task_move"] = move; ns["run_command"] = lambda t: "exit code 0\nok"
        ui(lambda: box.start_task("tidy my list, the password is swordfish99"))
        def allow():
            if box.chat_waiting == "confirm": ui(lambda: box.answer_task(True))
            return idle() and step["n"] >= len(SCRIPT)
        check("job ran", wait(allow, 30), (step, box.chat_log[-2:])); time.sleep(1.5)
        r = q("what did you do today"); print(r, flush=True)
        check("job line first, finished", r.split("\n")[1].endswith("(finished)") and "Job: tidy my list" in r.split("\n")[1], r)
        for want in ("Made the file list.txt in work", "Changed the file list.txt in work", "Renamed list.txt to shopping.txt", "Opened https://example.com/a?token=(hidden)&x=1", "Ran the command: net user bob (hidden)"):
            check("has " + want, want in r, r)
        check("no secrets", not any(s in r for s in ("swordfish99", "hunter2", "abc123", "Sup3rSecret")), r)
        check("no undo offer: a command came after", "Say undo that" not in r, r)
        ui(lambda: box.start_task("make another note"))
        SCRIPT[:] = [{"action": "write_file", "text": "two.txt", "content": "x", "note": "w"}, {"action": "done", "note": "Stopped early."}]; step["n"] = 0
        wait(lambda: idle() and step["n"] >= 2, 20); time.sleep(1.2)
        r = q("activity log"); check("latest change can be undone", r.endswith("Say undo that to take back the last one."), r)
        check("unfinished job marked", "make another note (did not finish)" in r, r)
        u = q("undo that"); r = q("activity log")
        check("undo recorded", "Undid: Took away two.txt" in r and "Say undo" not in r, (u, r))
        raw = ns["ACTIVITY_FILE"].read_bytes()
        check("file is encrypted", b"shopping" not in raw and b"tidy" not in raw, raw[:80])
        ns["ACTIVITY"]["lines"] = None; check("reloads from disk", "Renamed list.txt" in q("activity log"))
        for i in range(2100): ns["did"]("change", "line %d" % i)
        check("at most 2000", len(ns["activity_lines"]()) == 2000, len(ns["activity_lines"]()))
        time.sleep(1.5); ns["ACTIVITY"]["lines"] = None; check("saved after a burst", ns["activity_lines"]()[-1]["text"] == "line 2099")
        r = q("activity log"); check("long list is cut", "earlier ones are not shown" in r and len(r.split("\n")) <= 33, r[:200])
        now = time.time()
        ns["ACTIVITY"]["lines"][:] = [{"at": now - 40 * 86400, "kind": "x", "text": "ancient"}, {"at": now - 86400, "kind": "x", "text": "from yesterday"}]
        r = q("what did you do yesterday"); check("yesterday, old dropped", "from yesterday" in r and "ancient" not in str(ns["activity_lines"]()), r)
        did_long = ns["did"]("change", "x" * 5000); check("very long line cut", len(did_long["text"]) == 300)
        ns["ACTIVITY_FILE"].write_bytes(b"junk"); ns["ACTIVITY"]["lines"] = None; check("damaged file is not fatal", q("activity log") == "Nothing yet today.")
        n = len(ns["activity_lines"]()); ui(lambda: box.heard("what did you do today")); time.sleep(1.5); check("spoken works", "Today" in str(getattr(box, "hud_words", "")) or "Nothing yet" in str(getattr(box, "hud_words", "")), getattr(box, "hud_words", ""))
    except Exception:
        import traceback; check("ran through", False, traceback.format_exc())
    print("%d/%d END" % (sum(ok), len(ok)), flush=True); os._exit(0)
Box = ns["AnswerBox"]; ns["box_ref"] = []; orig = Box.__init__
def init(self, *a, **k): orig(self, *a, **k); ns["box_ref"].append(self)
Box.__init__ = init
threading.Thread(target=drive, daemon=True).start(); ns["main"]()
