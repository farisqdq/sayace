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
        q("turn on problem reports"); let_in(); check("on and let in", wait(lambda: any(r["kind"] == "test" for r in reports()), 8), state())
        # planted secrets
        ns["save_signins"]({"school": {"user": "kid-login-77", "secret": "Tr0ub4dor&Zebra", "host": "x"}})
        ns["api_key"] = "AIza" "SyPLANTEDAPIKEY0123456789abcdef"
        mykey = ns["report_key"]()
        SECRETS = ["hunter2horse", "sk-" "ant-api03-PLANTED1234567890", "Tr0ub4dor&Zebra", "kid-login-77", "AIza" "SyPLANTEDAPIKEY0123456789abcdef",
                   "someone@example.com", "4111111111111111", "555-123-4567", "90210777", "zelda", mykey, "ghp_PLANTEDabcdefghij1234567890"]
        dirty = "password=hunter2horse %s | %s | user %s | %s | %s | card 4111111111111111 | tel 555-123-4567 | id 90210777 | C:\\Users\\zelda\\Documents\\tax.txt | #k=%s | token: %s" % (
            SECRETS[1], SECRETS[2], SECRETS[3], SECRETS[4], SECRETS[5], mykey, SECRETS[11])
        blob = lambda: json.dumps(state()["blob"])
        leaks = lambda: [s for s in SECRETS if s in blob()]
        def has(kind, where): return [r for r in reports() if r["kind"] == kind and r["where"] == where]
        def got(kind, where, sec=8): return wait(lambda: has(kind, where), sec) and has(kind, where)[0]
        # log_error
        try: raise ValueError(dirty)
        except ValueError: ns["log_error"]("planted " + dirty[:40])
        check("log_error reports the traceback", wait(lambda: any("Traceback" in r["error"] and r["where"].startswith("planted") for r in reports()), 8), reports()[:2])
        check("with every planted secret out", not leaks(), leaks())
        e = next((r["error"] for r in reports() if r["where"].startswith("planted")), "")
        check("line numbers are kept, long numbers are not", re.search(r'File "[^"]+", line \d+', e) and "(number)" in e, e)
        secretly = "WHISPERED" + "WORDS"
        try: raise ValueError(secretly + " open my diary")
        except ValueError: ns["log_error"]("listening")
        r = got("error", "listening")
        check("near the microphone only the kind of error goes, not its message", r and "WHISPEREDWORDS" not in blob() and r["error"].strip().endswith("ValueError"), r)
        try: raise ValueError("kept in error log")
        except ValueError: ns["log_error"]("reading something")
        check("error.log itself is unchanged", "kept in error log" in ns["ERROR_LOG"].read_text(encoding="utf-8"))
        ns["log_error"]("nothing wrong"); time.sleep(.5)
        check("log_error with no exception reports nothing", not has("error", "nothing wrong"))
        # network only
        def net(exc):
            try: raise exc
            except Exception: ns["log_error"]("fetching news")
        import urllib.error
        net(urllib.error.URLError("no route")); net(urllib.error.URLError("no route")); net(TimeoutError("timed out")); time.sleep(1)
        check("the network being away is not reported", not has("link", "fetching news") and not has("error", "fetching news"))
        net(urllib.error.URLError("no route")); r = got("link", "fetching news")
        check("the same one three times in an hour is", r, reports()[:2])
        net(urllib.error.HTTPError("http://x", 500, "boom", {}, None))
        check("an error answer from a server is reported", got("error", "fetching news"))
        # thread and window errors
        threading.Thread(target=lambda: {}["gone"], name="worker9").start()
        r = got("error", "thread worker9"); check("a crashed thread is reported with its traceback", r and "KeyError" in r["error"], r)
        ui(lambda: root.after(0, lambda: 1 / 0))
        r = got("error", "window callback"); check("an error in a window callback is reported", r and "ZeroDivisionError" in r["error"], r)
        # jobs
        o["folder"] = BASE; o["reach"] = "pc"; idle = lambda: not busy.is_set() and not ns["auto_running"]
        def job(words, moves):
            n = {"i": 0}
            def move(client, config, png, ask):
                m = moves[min(n["i"], len(moves) - 1)]; n["i"] += 1
                if isinstance(m, BaseException): raise m
                if callable(m): return m(), "claude"
                return dict(m), "claude"
            ns["task_move"] = move; before = len(chat()); typed(words); wait(lambda: n["i"] > 0, 10); wait(lambda: idle() and len(chat()) > before + 1, 20); wait(idle, 5); time.sleep(.5)
        job("open the thing for me", [{"action": "launch", "text": "qqzzsecretapp", "note": "private note"}, TypeError(dirty)])
        r = got("job", "a job"); check("a job that stopped on an error is reported, with its last steps", r and "Last steps:" in r["error"] and "launch did not work" in r["error"] and "TypeError" in r["error"], (r, chat()[-3:]))
        check("without the job's words, what was typed, or secrets", r and not leaks() and "private note" not in r["error"] and "qqzz" not in r["error"] and "open the thing" not in json.dumps(r), r)
        check("one failed step is not a report of its own", not has("step", "job steps"))
        nope = [{"action": "launch", "text": "qqzz%d" % k, "note": "n"} for k in range(3)]
        job("open three things", nope + [{"action": "done", "note": "All done."}])
        r = got("step", "job steps"); check("three failed steps of one job are reported", r and r["error"].count("launch did not work") == 3 and "qqzz" not in r["error"], (r, chat()[-3:]))
        check("the job that finished is not reported as stopped", sum(r["count"] for r in has("job", "a job")) == 1)
        def stop():
            ui(box.stop_task); time.sleep(.3); raise_ = None; return {"action": "launch", "text": "zz", "note": "n"}
        job("open and stop", [stop]); time.sleep(1)
        check("not when the user stopped it", sum(r["count"] for r in has("job", "a job")) == 1, has("job", "a job"))
        ns["LIMIT"].update(until=time.time() + 3600, check=time.time() + 1800)
        ns["report_job"]("Stopped: Claude is out until 5:00 PM.", ["click x (y)"]); time.sleep(1)
        check("not when the Claude plan ran out", sum(r["count"] for r in has("job", "a job")) == 1)
        ns["LIMIT"].update(until=0.0, check=0.0)
        check("steps are cut to their kind", [ns["report_step"](s) for s in ['type SPOKEN (n)', 'asked the user "x" and they answered: SPOKEN', 'the user added "SPOKEN"', 'searched the news for "SPOKEN"', 'click did not work: TimeoutError: SPOKEN']]
              == ["type", "asked the user something", "the user added or did something", "searched", "click did not work: TimeoutError"], [ns["report_step"](s) for s in ['type SPOKEN (n)', 'searched the news for "SPOKEN"']])
        # the listener for the name
        real = {n: ns[n] for n in ("wake_trouble", "set_wake", "ear_rest")}
        trouble = {"on": 1}; tries = []
        ns["wake_trouble"] = lambda: "the listener stopped" if trouble["on"] else ""
        ns["set_wake"] = lambda on: (tries.append(1), trouble.update(on=len(tries) < 1)); ns["ear_rest"] = lambda: None
        threading.Thread(target=REAL_WATCH, args=(0.1,), daemon=True).start(); time.sleep(1)
        check("one failure of the listener is not reported", tries == [1] and not has("voice", "listening for the name"))
        trouble["on"] = 1; ns["set_wake"] = lambda on: tries.append(1)
        r = got("voice", "listening for the name"); check("dead twice in a row is", r and "the listener stopped" in r["error"], r)
        trouble["on"] = 0; o["wake"] = False; time.sleep(.3); ns.update(real)
        # a slow recording
        ns["REPORT_SLOW"] = 0.5
        real = {n: ns[n] for n in ("record_voice", "hear")}
        ns["record_voice"] = lambda **k: ns["DATA_DIR"] / "none.wav"; ns["hear"] = lambda p: (time.sleep(.1), "")[1]
        ns["listen_once"](False); time.sleep(.8); check("a quick one is not reported", not has("voice", "speech to words"))
        ns["hear"] = lambda p: (time.sleep(.9), "")[1]; ns["listen_once"](False)
        check("a recording that waited too long is", got("voice", "speech to words"), reports()[:2]); ns.update(real); ns["REPORT_SLOW"] = 15
        # the speech model stuck on a word
        class Ear(http.server.BaseHTTPRequestHandler):
            def do_POST(s):
                s.rfile.read(int(s.headers["content-length"])); s.send_response(200); s.end_headers(); s.wfile.write(b"Zebraword " * 9)
            def log_message(s, *a): pass
        server = http.server.HTTPServer(("127.0.0.1", 0), Ear); threading.Thread(target=server.serve_forever, daemon=True).start()
        ns["ear_ready"] = lambda big=False: "http://127.0.0.1:%d/" % server.server_port
        words = ns["ear_ask"](b"RIFF", prompt="hint")
        r = got("voice", "speech model"); check("a stuck repeated word is reported, without the word", words.strip() == "Zebraword" and r and "zebraword" not in blob().lower(), (words, r))
        # updates
        real_open = urllib.request.urlopen
        class Bad:
            def __enter__(s): return s
            def __exit__(s, *a): pass
            def read(s): return b"def broken(:"
        urllib.request.urlopen = lambda *a, **k: Bad()
        said = ns["update_now"](); urllib.request.urlopen = real_open
        r = got("update", "downloading the update"); check("an update that could not be downloaded is reported", "could not reach" in said and r and "SyntaxError" in r["error"], (said, r))
        def fail(): raise OSError("no such program")
        ns["restart"] = fail; ns["events"].put(("self_update", None))
        r = got("update", "starting the update"); check("an update that could not be started is reported", r and "OSError" in r["error"], r)
        # failures inside the reporter
        check("nothing planted anywhere at the end", not leaks(), leaks())
        ns["auto_stop"].clear(); ns["spoken_job"] = True
        try: raise ValueError("SPOKEN" + "JOBWORDS")
        except ValueError: ns["log_error"]("task")
        ns["report_job"]("Stopped: ValueError: " + "SPOKEN" + "JOBWORDS", ["click x (y)"]); ns["spoken_job"] = False
        r = wait(lambda: has("error", "task") and len(has("job", "a job")) >= 2, 8)
        check("a job asked aloud sends the kind of error only", r and "SPOKENJOBWORDS" not in blob(), [x["error"][-200:] for x in reports()[:3]])
        check("a kind the server would refuse is never queued", (ns["report"]("nonsense", "w"), time.sleep(.5), not queued() and not rep["inbox"])[-1], queued())
        count = {"n": 0}; real_log = ns["log_error"]
        def counting(w): count["n"] += 1; real_log(w)
        ns["log_error"] = counting
        real_scrub = ns["scrub_report"]
        def broken_scrub(t):
            try: raise RuntimeError("scrub broke")
            except RuntimeError: ns["log_error"]("inside the reporter")
            raise RuntimeError("scrub broke")
        ns["scrub_report"] = broken_scrub; n = len(state()["log"])
        try: raise ValueError("while scrub is broken")
        except ValueError: ns["log_error"]("trigger")
        time.sleep(2)
        check("cleaning that breaks sends nothing and cannot loop", count["n"] == 2 and len(state()["log"]) == n and not queued() and not rep["inbox"], (count, len(state()["log"]) - n))
        ns["scrub_report"] = real_scrub
        real_seal = ns["_sealed"]
        def broken_seal(d, s): raise OSError("cannot seal")
        ns["_sealed"] = broken_seal; count["n"] = 0
        try: raise KeyError("while disk is broken")
        except KeyError: ns["log_error"]("trigger two")
        time.sleep(2); first = count["n"]; time.sleep(2); ns["_sealed"] = real_seal
        check("a queue that cannot be written cannot loop", 1 <= first == count["n"] < 30 and len(state()["log"]) - n <= 3, (first, count, len(state()["log"]) - n))
        real_send = ns["report_send"]
        def broken_send(): raise RuntimeError("send broke")
        ns["report_send"] = broken_send; count["n"] = 0
        ns["report"]("error", "send breaks", "x", "ValueError: send"); time.sleep(1.5)
        check("sending that breaks ends the thread quietly", rep["thread"] is None and count["n"] == 0, (rep["thread"], count))
        ns["report_send"] = real_send
        ns["report"]("error", "after all that", "x", "ValueError: after")
        check("and it works again afterwards", got("error", "after all that") and got("error", "send breaks"))
        for bad in ((None, None, None, None), ("error", "w", object(), 12345)):
            ns["report"](*bad)
        ns["report_error"]("x"); ns["report_job"](None, None); check("report never raises", True)
        time.sleep(2); wait(lambda: not queued() and not rep["inbox"], 8); site("/_test/fail"); ns["report"]("error", "server down", "x", "ValueError: down"); time.sleep(1)
        check("a server that cannot store keeps it queued", [i["where"] for i in queued()] == ["server down"], queued())
        site("/_test/ok"); check("and takes it later", got("error", "server down") and wait(lambda: not queued()))
    except Exception:
        import traceback; check("ran through", False, traceback.format_exc())
    print("%d/%d END" % (sum(ok), len(ok)), flush=True); os._exit(0)
Box = ns["AnswerBox"]; ns["box_ref"] = []; orig = Box.__init__
def init(self, *a, **k): orig(self, *a, **k); ns["box_ref"].append(self)
Box.__init__ = init
threading.Thread(target=drive, daemon=True).start(); ns["main"]()
