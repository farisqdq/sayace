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
        time.sleep(.5)
        import socket, urllib.error
        def crashes(): return [r for r in reports() if r["kind"] == "crash"]
        def fresh():
            site("/_test/reset"); q("stop sending problem reports"); ns["report_state"]()["seen"].clear(); ns["report_state"]().update(n=0)
            rep["early"].clear(); rep["network"].clear(); q("turn on problem reports"); wait(lambda: state()["waiting"]); let_in()
            wait(lambda: not queued() and not rep["inbox"], 10); time.sleep(.3)
        blob = lambda: json.dumps(state()["blob"])
        last = lambda r: (r["error"].strip().splitlines() or [""])[-1]
        # before anything has been heard, an error keeps its message
        fresh(); rep["mic"] = False
        try: raise ValueError("a typed problem " + "with words")
        except ValueError: ns["log_error"]("typed thing")
        r = wait(lambda: [x for x in reports() if x["where"] == "typed thing"], 8)
        check("with nothing heard yet, the message is sent", r and "a typed problem with words" in r[0]["error"], r)
        # a spoken quick command that fails: through box.heard
        real = ns["recipe_command"]
        def boom(words, said):
            if "ban" + "ana" in words: raise KeyError(said)
            return real(words, said)
        ns["recipe_command"] = boom
        ui(lambda: box.heard("my secret " + "ban" + "ana diary plan"))
        r = wait(lambda: [x for x in reports() if x["where"] == "quick command"], 8); ns["recipe_command"] = real
        check("a spoken quick command's error is sent without what was said", r and "ban" + "ana" not in blob() and last(r[0]) == "KeyError" and "boom" in r[0]["error"], r)
        for where in ("tv command", "a quick command beside a job", "a quick command from the phone"):
            try: raise KeyError("ban" + "ana " + where)
            except KeyError: ns["log_error"](where)
        r = wait(lambda: len([x for x in reports() if x["kind"] == "error"]) >= 5, 8)
        check("nor later from the other quick command places", r and "ban" + "ana" not in blob(), [(x["where"], last(x)) for x in reports()])
        for name, feed in (("the recogniser", lambda: ns["ear_ask"](b"x")), ("hear()", lambda: ns["hear"]("no-such-file"))):
            rep["mic"] = False; real_ready = ns["ear_ready"]
            ns["ear_ready"] = lambda big=False: (_ for _ in ()).throw(RuntimeError("stop here"))
            try: feed()
            except Exception: pass
            ns["ear_ready"] = real_ready
            check("words coming through %s count as heard" % name, rep["mic"])
        rep["mic"] = False; old = ns["PORTAL"]["inside"]; ns["PORTAL"]["inside"] = True
        ui(lambda: box.phone_said("zzz", aloud=True)); ns["PORTAL"]["inside"] = old
        check("so do words said into the phone", rep["mic"])
        # errors in threads: the same filters
        fresh(); rep["mic"] = False
        def mind(): raise ValueError("TRAN" + "SCRIPT heard by the microphone")
        threading.Thread(target=mind, name="ear_mind").start()
        r = wait(lambda: [x for x in reports() if x["where"] == "thread ear_mind"], 8)
        check("a thread's error is sent without its message", r and "TRAN" + "SCRIPT" not in blob() and last(r[0]) == "ValueError" and "mind" in r[0]["error"], r)
        def offline(): raise urllib.error.URLError("no internet")
        def run_offline():
            t = threading.Thread(target=offline, name="news"); t.start(); t.join(); time.sleep(1.2)
        run_offline(); run_offline()
        check("only-the-network-is-away in a thread is left out", not [x for x in reports() if x["where"] == "thread news"], reports())
        run_offline()
        r = wait(lambda: [x for x in reports() if x["where"] == "thread news"], 8)
        check("the third time in an hour it is reported as a connection", r and r[0]["kind"] == "link", r)
        # the speech program on this PC is not the internet
        fresh()
        dead = socket.socket(); dead.bind(("127.0.0.1", 0)); port = dead.getsockname()[1]; dead.close()
        real_ready, real_run = ns["ear_ready"], subprocess.run
        ns["ear_ready"] = lambda big=False: "http://127.0.0.1:%d/inference" % port
        wav = BASE + "\\x.wav"; open(wav, "wb").write(b"RIFF0000WAVE")
        class Done: returncode = 0; stdout = b"hello"
        ns["subprocess"].run = lambda *a, **k: Done()
        heard = ns["hear_here"](wav)
        ns["subprocess"].run = real_run; ns["ear_ready"] = real_ready
        r = wait(lambda: [x for x in reports() if x["where"] == "the loaded speech program"], 8)
        check("the speech program refusing is reported at once, as voice", heard == "hello" and r and r[0]["kind"] == "voice" and "speech program" in r[0]["what"], (heard, r))
        for where, problem in (("speech to text", TimeoutError("timed out")), ("hearing with whisper", ConnectionResetError("reset"))):
            try: raise problem
            except OSError: ns["log_error"](where)
        r = wait(lambda: len([x for x in reports() if x["kind"] == "voice"]) == 3, 8)
        check("so are its timeouts and dropped connections", r, [(x["kind"], x["where"]) for x in reports()])
        try: raise urllib.error.URLError("no internet")
        except OSError: ns["log_error"]("fetching news")
        time.sleep(1.2)
        check("the internet being away is still left out", not [x for x in reports() if x["where"] == "fetching news"])
        # the old process id is now some other program's
        fresh()
        MARK, FAULT = ns["MARK_FILE"], ns["FAULT_FILE"]
        def marked(pid, ago=0.0, fault=b"Fatal Python error: x"):
            ns["report_state"]()["seen"].clear(); site("/_test/reset"); q("stop sending problem reports"); q("turn on problem reports")
            wait(lambda: state()["waiting"]); let_in(); wait(lambda: not queued() and not rep["inbox"], 10)
            MARK.write_text(json.dumps({"version": "5.56", "at": time.time() - ago, "pid": pid})); FAULT.write_bytes(fault)
            ns["report_start"](); time.sleep(1.5)
        nap = [sys.executable, "-c", "import time; time.sleep(40)"]
        older = subprocess.Popen(nap); time.sleep(1.5)
        marked(older.pid)
        check("the program that was there when the mark was written is left alone", not crashes() and json.loads(MARK.read_text())["pid"] == older.pid, (crashes(), MARK.read_text()))
        older.kill(); older.wait()
        marked(older.pid)
        check("once it has ended, that is a crash", len(crashes()) == 1, crashes())
        other = subprocess.Popen(nap)
        marked(other.pid, ago=5)
        check("a crash is seen when a newer program has the old id", len(crashes()) == 1, crashes())
        check("and this run gets its own running mark", json.loads(MARK.read_text())["pid"] == os.getpid(), MARK.read_text())
        other.kill(); other.wait()
        marked(os.getpid(), ago=2)
        check("a crash is seen when this run got the same id", len(crashes()) == 1, crashes())
        older = subprocess.Popen(nap); time.sleep(1.5)
        marked(older.pid, ago=time.time() - ns["report_boot"]() + 100)
        check("a mark from before a restart of the PC is replaced, whoever has its id", not crashes() and json.loads(MARK.read_text())["pid"] == os.getpid(), (crashes(), MARK.read_text()))
        older.kill(); older.wait()
        # the end of a long error in the log
        long = "diary" + "word diary" + "word\n"
        ns["ERROR_LOG"].write_text("2026-12-25 10:00:00  v5.56  hearing\nTraceback (most recent call last):\nValueError: " + long * 400 + "\n"
                                   + "2026-12-25 10:00:01  v5.56  later thing\nTraceback (most recent call last):\nKeyError: 'x'\n\n", encoding="utf-8")
        t = ns["report_crash_text"]("")
        check("a cut-off message in the error log is left out of a crash report", "diary" + "word" not in t and "later thing" in t and "KeyError" in t, repr(t[:300]))
    except Exception:
        import traceback; check("ran through", False, traceback.format_exc())
    print("%d/%d END" % (sum(ok), len(ok)), flush=True); os._exit(0)
Box = ns["AnswerBox"]; ns["box_ref"] = []; orig = Box.__init__
def init(self, *a, **k): orig(self, *a, **k); ns["box_ref"].append(self)
Box.__init__ = init
threading.Thread(target=drive, daemon=True).start(); ns["main"]()
