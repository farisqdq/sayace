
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
        sd, fd = ns["simpledialog"], ns["filedialog"]; asked = []
        sd.askstring = lambda title, prompt, **k: (asked.append("password"), None)[1]; fd.askopenfilename = lambda **k: (asked.append("file"), "")[1]
        def click(name):
            def go():
                box.settings_page = "Startup"; box.build_settings()
                for line in (lambda f: f(f, box.settings_rows))(lambda f, w: [x for c in w.winfo_children() for x in [c] + f(f, c)]):
                    kids = line.winfo_children()
                    if len(kids) == 2 and any(str(w.cget("text")) == name for w in kids[0].winfo_children()): root.update(); print("  row", name, "viewable", kids[1].winfo_viewable(), flush=True); kids[1].event_generate("<Button-1>"); return
                print("no row", name, [str(w.cget("text")) for l in box.settings_rows.winfo_children() for k in l.winfo_children()[:1] for w in k.winfo_children()], flush=True)
            ui(lambda: box.side_open and box.hide_chat()); ui(lambda: (box.show(), box.open_settings())); time.sleep(1.5)
            ui(go); time.sleep(.3)
        real_report = ns["problem_start"]
        click("Back up Ace"); check("Back up row asks for a password", wait(lambda: "password" in asked, 6), asked)
        click("Restore a backup"); check("Restore row asks for a file", wait(lambda: "file" in asked, 6), asked)
        click("Problem report"); check("Problem report row makes one", wait(lambda: opened and "problem report" in opened[-1], 40), (opened, chat()[-3:]))
    except Exception:
        import traceback; check("ran through", False, traceback.format_exc())
    print("%d/%d END" % (sum(ok), len(ok)), flush=True); os._exit(0)
Box = ns["AnswerBox"]; ns["box_ref"] = []; orig = Box.__init__
def init(self, *a, **k): orig(self, *a, **k); ns["box_ref"].append(self)
Box.__init__ = init
threading.Thread(target=drive, daemon=True).start(); ns["main"]()
