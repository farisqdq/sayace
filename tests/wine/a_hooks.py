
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
        open(work + "\\hw.txt", "w").write("x"); sent = []
        D = ns["ScreenDevice"]; D.real = False
        D.elements = lambda s: [{"file": 1, "kind": "file box", "text": "Upload", "x": 5, "y": 5}]; D.upload = lambda s, f, p: (sent.append(p), "ok")[1]
        D.call = lambda s, *a, **k: None; D.page_text = lambda s: ""
        ns["capture_png"] = lambda *a, **k: (ns["blank_png"](), None)
        SCRIPT = [{"action": "navigate", "text": "https://example.org/page", "note": "going"}, {"action": "upload", "text": "hw.txt", "note": "attaching", "target": 1}, {"action": "done", "note": "Done."}]
        step = {"n": 0}
        def move(client, config, png, ask):
            step["n"] -= "has just approved" in ask
            m = SCRIPT[min(step["n"], len(SCRIPT) - 1)]; step["n"] += 1; time.sleep(.3); return m, "claude"
        ns["task_move"] = move
        ui(lambda: box.start_task("hand my homework in"))
        def allow():
            if box.chat_waiting == "confirm": ui(lambda: box.answer_task(True))
            return idle() and step["n"] >= len(SCRIPT)
        wait(allow, 30); time.sleep(1.5)
        ns["claude_look"] = lambda *a: (0, json.dumps({"make": "document", "title": "Cats", "sections": [{"heading": "A", "paragraphs": ["b"]}]}), "")
        ns["produce_file"]("write about cats", ns["blank_png"]())
        src = BASE + "\\src"; os.makedirs(src); open(src + "\\a.txt", "w").write("1")
        ns["backup_worker"]({"from": src, "to": BASE + "\\dst", "at": "", "days": ""}); ns["backup_worker"]({"from": src, "to": BASE + "\\dst", "at": "", "days": ""})
        ns["tempfile"].tempdir = BASE + "\\tmp"; os.makedirs(BASE + "\\tmp"); old = BASE + "\\tmp\\old.tmp"; open(old, "w").write("1" * 100); os.utime(old, (1e9, 1e9)); ns["clear_temp"](); ns["tempfile"].tempdir = None
        r = q("activity log"); print(r, flush=True)
        for want in ("Opened https://example.org/page", "Attached hw.txt to a web page", "Made the file Cats", "Backed up src: 1 file", "Deleted 1 MB of old temp files", "hand my homework in (finished)"):
            check("has " + want, want in r, (r, chat()[-3:], step))
        check("nothing-new backup not listed", r.count("Backed up") == 1)
    except Exception:
        import traceback; check("ran through", False, traceback.format_exc())
    print("%d/%d END" % (sum(ok), len(ok)), flush=True); os._exit(0)
Box = ns["AnswerBox"]; ns["box_ref"] = []; orig = Box.__init__
def init(self, *a, **k): orig(self, *a, **k); ns["box_ref"].append(self)
Box.__init__ = init
threading.Thread(target=drive, daemon=True).start(); ns["main"]()
