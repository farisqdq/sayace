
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
        ns["api_key"] = "AI" "zaSyFAKEfakeFAKEfake1234567890abcd"
        os.environ["SOME_API_KEY"] = "envsecretvalue-9988"
        o.update(note="my key is s" "k-proj-ABCDEF1234567890abcdef", notes=["secret note about Dana"], teams="Bengals", local_model="",
                 tv={"ip": "192.168.1.77", "name": "Den TV", "token": "tvtoken5566"}, reminders=[{"at": time.time() + 999, "text": "Reminder: call Dana."}], folder="")
        ns["save_facts"](["My address is 12 Maple Street"])
        ns["save_signins"]({"school": {"user": "kid@" "school.edu", "secret": "Pa55-w0rd!zz", "host": ""}})
        DATA.mkdir(parents=True, exist_ok=True)
        prof = os.environ["USERPROFILE"]
        lines = ["old line %d" % i for i in range(60)]
        lines += ['Traceback (most recent call last):', '  File "%s\\AppData\\Local\\ScreenAnswer\\ace.pyw", line 10, in x' % prof,
                  "OSError: could not open 'C:\\\\Users\\\\zelda\\\\Private Stuff\\\\diary.txt'", "password: correcthorse battery", "Password is hunter2",
                  "login failed for jane.doe@example.com with Pa55-w0rd!zz", "key=AI" "zaSyOTHERkeyOTHERkey0987654321 env envsecretvalue-9988",
                  "Authorization: Bearer abcdefgh12345678ijklmnop", "gh" "p_abcdefghijklmnopqrstuvwx123456", "tv said tvtoken5566", "raw 9f8e7d6c5b4a39281706f5e4d3c2b1a0ffee",
                  "kid@" "school.edu signed in", "host 10.0.0.5 refused", "hello zelda"]
        ns["ERROR_LOG"].write_text("\n".join(lines), encoding="utf-8")
        ns["VOICE"].update(mine=[0.123456, 0.654321], count=7, samples=[[0.111222]])
        ns["wake"].update(heard="my pin is 4455 said aloud", problem="")
        ns["CALL"]["parts"] = "words said in a call"; ns["ECHO"]["gain"] = 0.42; ns["EAR"]["floor"] = 123
        r = q("something is wrong"); check("says it is making one", r and "Nothing gets sent" in r, r)
        check("second request waits", "already" in q("report a problem"))
        check("report finished", wait(lambda: any("Nothing was sent anywhere" in t for t in chat()), 60), chat())
        check("opened for reading", wait(lambda: opened, 5) and opened[-1].endswith(".txt"), opened)
        made = sorted(ns["made_folder"]().glob("Ace problem report*.txt"))
        check("one report file", len(made) == 1, made)
        text = made[0].read_text(encoding="utf-8"); print(text, flush=True)
        for bad in ("AIzaSy", "sk-proj", "envsecretvalue", "Pa55-w0rd", "hunter2", "correcthorse", "battery", "jane.doe", "example.com", "kid@school", "abcdefgh12345678", "ghp_", "tvtoken", "9f8e7d6c",
                    "Maple", "Dana", "Bengals", "192.168", "10.0.0.5", "Den TV", "zelda", "Private Stuff", "0.123456", "0.654321", "0.111222", "said aloud", "words said in a call", "4455", "school", "old line 3\n"):
            check("not in report: " + bad.strip(), bad not in text)
        for good in ("Ace version: " + ns["APP_VERSION"], "Windows:", "claude_model: sonnet", "-- Self check --", "AI answers", "echo gain: 0.42", "'floor': 123", "'remembered': True", "'count': 7", "diary.txt", "ace.pyw", "old line 59"):
            check("in report: " + good, good in text)
        n = len(opened); ui(lambda: ns["record_say"](box, ns["problem_start"]())); check("a second report does not overwrite", wait(lambda: len(list(ns["made_folder"]().glob("Ace problem report*.txt"))) == 2, 60))
        wait(lambda: len(opened) > n, 20)
        ns["note_error"] = lambda *a: None; ns["ERROR_LOG"].unlink(); p = ns["problem_report"](); check("no error log is fine", "(no errors logged)" in p.read_text())
        ns["ERROR_LOG"].write_text("z" * 3_000_000); p = ns["problem_report"](); check("huge log stays small", p.stat().st_size < 40000, p.stat().st_size)
        for t in ("something is wrong with my printer", "report a problem to my landlord", "what is wrong"):
            check("left alone: " + t, ns["record_command"](t) is None)
        check("logged in activity", "Made a problem report" in q("activity log"))
    except Exception:
        import traceback; check("ran through", False, traceback.format_exc())
    print("%d/%d END" % (sum(ok), len(ok)), flush=True); os._exit(0)
Box = ns["AnswerBox"]; ns["box_ref"] = []; orig = Box.__init__
def init(self, *a, **k): orig(self, *a, **k); ns["box_ref"].append(self)
Box.__init__ = init
threading.Thread(target=drive, daemon=True).start(); ns["main"]()
