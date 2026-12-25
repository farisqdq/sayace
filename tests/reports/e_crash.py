import os, time, threading, json, re, sys, tempfile, shutil, subprocess, urllib.request, http.server
BASE = tempfile.mkdtemp(prefix="acee_")
os.environ["APPDATA"] = BASE + "\\appdata"; os.environ["USERPROFILE"] = BASE + "\\Users\\zelda"; os.environ["USERNAME"] = "zelda"
os.environ["NO_PROXY"] = os.environ["no_proxy"] = "127.0.0.1,localhost"
os.makedirs(os.environ["APPDATA"]); os.makedirs(os.environ["USERPROFILE"] + "\\Documents")
import os, time, threading, json, re
ns = {"__name__": "sa"}; exec(compile(open(os.environ.get("APP", r"Z:\home\user\screen-answer\screen_answer.pyw"), encoding="utf-8").read(), "screen_answer", "exec"), ns)
for n in ("extension_server", "launcher_watch"): ns[n] = lambda *a: None
REAL_WATCH = ns["wake_watch"]; ns["wake_watch"] = lambda *a: None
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
SITE = "http://127.0.0.1:%s" % os.environ["E_PORT"]; ADMIN = os.environ["E_ADMIN"]
ns["PORTAL_URL"] = SITE; ns["REPORT_PAUSES"][:] = [0.3, 0.5, 1]
def site(path, body=None, key=None):
    req = urllib.request.Request(SITE + path, None if body is None else json.dumps(body).encode(), {"Authorization": "Bearer " + key} if key else {})
    with urllib.request.urlopen(req, timeout=10) as r: return json.loads(r.read())
state = lambda: site("/_test/state")
reports = lambda: (state()["blob"] or {}).get("reports", [])
rep = ns["REPORTER"]
def queued(): return ns["report_state"]()["queue"]
def disk():
    try: return json.loads(ns["_sealed"](ns["REPORT_FILE"].read_bytes(), False))
    except FileNotFoundError: return None
def let_in():
    end = time.time() + 8
    while time.time() < end and not state()["waiting"]: time.sleep(.05)
    return site("/api/reports", {"let_in": ns["report_code"](ns["report_key"]())}, ADMIN)
def drive():
    try:
        time.sleep(1.5); box = ns["box_ref"][0]; root = box.root; o = ns["options"]; o.update(voice_reply=False, wake=False, safe=False, follow_up=False, quiet_until=0, my_voice=False, local_model="", countdown=0, job_ears=False); busy = ns["busy"]
        def ui(f): done = threading.Event(); root.after(0, lambda: (f(), done.set())); done.wait(15)
        def wait(f, sec=12):
            e = time.time() + sec
            while time.time() < e and not f(): time.sleep(.05)
            return f()
        chat = lambda: [i.get("text", "") for i in box.chat_log]
        q = ns["quick_command"]
        def typed(t):
            def go(): box.open_chat(); box.chat_entry.delete(0, "end"); box.chat_entry.insert(0, t); box.chat_send()
            ui(go)
        site("/_test/reset")
        q("turn on problem reports"); let_in(); wait(lambda: any(r["kind"] == "test" for r in reports()), 8); wait(lambda: not queued())
        MARK, FAULT = ns["MARK_FILE"], ns["FAULT_FILE"]
        mine = json.loads(MARK.read_text())
        check("a running mark with version and start time", mine["version"] == ns["APP_VERSION"] and mine["pid"] == os.getpid() and time.time() - mine["at"] < 90, mine)
        import faulthandler; check("faulthandler is on", faulthandler.is_enabled())
        boot = ns["report_boot"](); check("the boot time is in the past", 0 < time.time() - boot < 400 * 86400, time.time() - boot)
        child = BASE + "\\child.py"
        open(child, "w").write('''import os, sys, time, ctypes, faulthandler
ns = {"__name__": "sa"}; exec(compile(open(os.environ["APP"], encoding="utf-8").read(), "screen_answer", "exec"), ns)
ns["PORTAL_URL"] = "http://127.0.0.1:9"; ns["load_settings"](); ns["report_start"]()
word = "SPOKEN" + "WORDS"
try: raise ValueError(word)
except ValueError: ns["log_error"]("just before")
if sys.argv[1] == "crash": faulthandler._sigsegv()
if sys.argv[1] == "kill": time.sleep(.5); os._exit(1)
if sys.argv[1] == "shutdown":
    ns["tray_window_proc"](None, 0x16, 1, 0); os._exit(0)
if sys.argv[1] == "restart":
    ns["subprocess"].Popen = lambda *a, **k: None; ns["restart"]()
''')
        def run(how):
            MARK.unlink(missing_ok=True)
            return subprocess.run([sys.executable, child, how], timeout=40, capture_output=True, text=True)
        def crashes(): return [r for r in reports() if r["kind"] == "crash"]
        for how, stays in (("normal", False), ("shutdown", False), ("restart", False), ("crash", True)):
            done = run(how)
            check("after a %s end the mark is %s" % (how, "left" if stays else "gone"), MARK.exists() == stays, (MARK.exists(), done.returncode, done.stderr[-500:]))
        ns["report_start"](); r = wait(lambda: crashes(), 10) and crashes()[0]
        check("the next start reports the crash", r and r["where"] == "Ace" and r["version"] == ns["APP_VERSION"], (r, reports()[:2]))
        check("with Python's note and the end of the error log", r and "Python's own note:" in r["error"] and "Fatal Python error" in r["error"].replace("Windows fatal exception", "Fatal Python error") and "just before" in r["error"], r)
        check("without the messages in the log", r and "SPOKENWORDS" not in json.dumps(state()["blob"]), r)
        check("a new mark is this run's", json.loads(MARK.read_text())["pid"] == os.getpid())
        site("/_test/reset"); let_in_again = lambda: None
        q("stop sending problem reports"); q("turn on problem reports"); wait(lambda: state()["waiting"]); let_in(); wait(lambda: not queued(), 8)
        for k in ns["report_state"]()["seen"]: pass
        ns["report_state"]()["seen"].clear()
        n = len(crashes())
        MARK.write_text(json.dumps({"version": "5.55", "at": ns["report_boot"]() - 100, "pid": 999999})); ns["report_start"](); time.sleep(1.5)
        check("after a restart of the PC it is not called a crash", len(crashes()) == n)
        other = subprocess.Popen([sys.executable, "-c", "import time; time.sleep(8)"])
        MARK.write_text(json.dumps({"version": "5.55", "at": time.time(), "pid": other.pid})); FAULT.write_bytes(b"other's notes")
        ns["report_start"](); time.sleep(1.5)
        check("a second copy does not take the first for a crash, or touch its mark", len(crashes()) == n and json.loads(MARK.read_text())["pid"] == other.pid and FAULT.read_bytes() == b"other's notes")
        other.kill(); other.wait()
        MARK.write_text("{broken"); ns["report_start"](); time.sleep(.5); check("a damaged mark is no crash", len(crashes()) == n and json.loads(MARK.read_text())["pid"] == os.getpid())
        MARK.write_text(json.dumps({"version": "5.50", "at": time.time() - 5, "pid": 999999})); ns["report_start"]()
        check("a mark from an older version is reported under that version", wait(lambda: any(r["version"] == "5.50" for r in crashes()), 8), crashes())
    except Exception:
        import traceback; check("ran through", False, traceback.format_exc())
    print("%d/%d END" % (sum(ok), len(ok)), flush=True); os._exit(0)
Box = ns["AnswerBox"]; ns["box_ref"] = []; orig = Box.__init__
def init(self, *a, **k): orig(self, *a, **k); ns["box_ref"].append(self)
Box.__init__ = init
threading.Thread(target=drive, daemon=True).start(); ns["main"]()
