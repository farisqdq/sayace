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
        check("off by default", o["reports"] is False)
        line = "I can now send a report by myself when something breaks"
        check("the first start says once that reports exist", wait(lambda: any(line in t for t in chat()), 18), chat())
        check("and remembers that it said so", o["reports_told"] is True)
        for k in range(25): ns["report"]("error", "early", "before it was on %d" % k, "ValueError: early %s" % "abcdefghijklmnopqrstuvwxy"[k])
        time.sleep(.5)
        check("off: the last 20 are only in memory", len(rep["early"]) == 20 and not rep["inbox"] and rep["thread"] is None and not ns["REPORT_FILE"].exists() and not ns["REPORT_KEY_FILE"].exists())
        check("off: nothing was sent", not state()["log"], state()["log"])
        check("off: no code yet", "no code yet" in q("what is my report code"))
        check("off: the page needs it turned on", "Turn on problem reports first" in q("open the reports page"))
        check("off: stopping says so", q("stop sending problem reports") == "Problem reports are already off.")
        for p in ("how do I turn on problem reports for my team", "open the reports page on my bank site", "what is my report code for the class",
                  "send problem reports to bob", "stop sending me emails", "turn on the lights", "the reports page"):
            check("left alone: " + p, ns["report_command"](ns["bare_words"](p)) is None)
        check("the old problem report command is untouched", ns["report_command"]("problem report") is None and ns["report_command"]("report a problem") is None)
        typed("Ace, turn on problem reports")
        check("typed: turn on says the code once", wait(lambda: any(t.startswith("Problem reports are on. Tell Claude this code once: ") for t in chat())), chat()[-3:])
        key = ns["report_key"](); code = ns["report_code"](key)
        check("the key is 32 random bytes, sealed on disk", len(key) == 43 and key.encode() not in ns["REPORT_KEY_FILE"].read_bytes(), len(key))
        check("the code is the server's", code.replace(" ", "") in [w[1]["code"] for w in state()["waiting"]] or wait(lambda: code.replace(" ", "") in [w[1]["code"] for w in state()["waiting"]]), (code, state()["waiting"]))
        check("it is in what was said", any(code in t for t in chat()[-3:]))
        check("waiting: nothing stored on the server", state()["blob"] is None and any(r["status"] == 202 for r in state()["log"]))
        check("waiting: the queue holds the test and the 20 from before", wait(lambda: len(queued()) == 21) and queued()[0]["kind"] == "test", len(queued()))
        check("waiting: the hint shows the code", ns["report_hint"]() == "On, waiting to be let in. Tell Claude this code once: %s." % code, ns["report_hint"]())
        check("what is my report code", q("what's my report code") == "Your report code is %s." % code, q("what's my report code"))
        check("turning it on again", "already on" in q("turn on problem reports"))
        n = len(state()["log"]); time.sleep(3)
        check("it asks again with growing pauses, not in a loop", 1 <= len(state()["log"]) - n <= 5, len(state()["log"]) - n)
        check("let in", let_in()["let_in"])
        check("after that everything waiting arrives", wait(lambda: len(reports()) == 21, 10) and wait(lambda: not queued()), (len(reports()), len(queued())))
        check("then no thread is left", wait(lambda: rep["thread"] is None))
        check("the hint says when the last went", ns["report_hint"]().startswith("On. The last report was sent "), ns["report_hint"]())
        import webbrowser; opened = []; webbrowser.open = lambda url, *a: opened.append(url)
        check("open the reports page", q("open the reports page") == "Opening your reports page on this PC." and wait(lambda: opened == [SITE + "/reports#k=" + key]), opened)
        # offline and back
        ns["PORTAL_URL"] = "http://127.0.0.1:9"
        ns["report"]("error", "offline", "while offline", "OSError: offline")
        check("offline: kept, and sealed on disk", wait(lambda: disk() and [i["where"] for i in disk()["queue"]] == ["offline"]) and b"offline" not in ns["REPORT_FILE"].read_bytes(), disk())
        time.sleep(1.5); check("offline: still there, one thread", len(queued()) == 1 and rep["thread"].is_alive() and sum(t.is_alive() and t is rep["thread"] for t in threading.enumerate()) == 1)
        rep["state"] = None  # as after a restart: read back from disk
        check("the queue is read back from disk", [i["where"] for i in queued()] == ["offline"])
        ns["PORTAL_URL"] = SITE
        check("back online: sent", wait(lambda: any(r["where"] == "offline" for r in reports()), 8) and wait(lambda: not queued()))
        # dedupe
        ns["PORTAL_URL"] = "http://127.0.0.1:9"
        for k in range(10): ns["report"]("error", "same", "same thing", "Traceback\n  line %d\nValueError: bad number %d" % (k, k * 77))
        check("the same problem is queued once, with its count", wait(lambda: len(queued()) == 1 and queued()[0]["count"] == 10), queued())
        ns["PORTAL_URL"] = SITE
        check("and sent", wait(lambda: not queued()) and [r["count"] for r in reports() if r["where"] == "same"] == [10])
        for k in range(5): ns["report"]("error", "same", "same thing", "ValueError: bad number 5")
        time.sleep(1.5)
        check("again within 6 hours: held back", not queued() and [r["count"] for r in reports() if r["where"] == "same"] == [10])
        for seen in ns["report_state"]()["seen"].values(): seen["at"] -= 6 * 3600 + 5
        ns["report"]("error", "same", "same thing", "ValueError: bad number 5")
        check("after 6 hours: one with the count of those held", wait(lambda: sorted(r["count"] for r in reports() if r["where"] == "same") == [6, 10], 8), [r["count"] for r in reports() if r["where"] == "same"])
        # daily limit
        st = ns["report_state"](); used = st["n"]
        before = len(reports())
        for k in range(45): ns["report"]("error", "many", "many", "ValueError: kind " + "x" * (k + 1))
        check("at most 30 a day", wait(lambda: not queued() and not rep["inbox"], 20) and wait(lambda: len(reports()) - before == 30 - used, 8) and ns["report_state"]()["n"] == 30, (used, len(reports()) - before, ns["report_state"]()["n"]))
        st["day"] = "2000-01-01"
        ns["report"]("error", "tomorrow", "next day", "ValueError: next day")
        check("the next day it goes on", wait(lambda: any(r["where"] == "tomorrow" for r in reports()), 8))
        # settings
        def rows():
            found = []
            def walk(w):
                if w.winfo_class() == "Label" and w.cget("text"): found.append(str(w.cget("text")))
                for c in w.winfo_children(): walk(c)
            walk(box.settings); return found
        pages = []
        def look():
            for page in box.SETTINGS_PAGES:
                box.settings_page = page; box.build_settings(); r = rows()
                if "Sends problem reports" in r: pages.append((page, r)); return
        ui(look)
        check("there is a settings row, right after Problem report", pages and pages[0][1].index("Sends problem reports") > pages[0][1].index("Problem report") and pages[0][1][pages[0][1].index("Problem report") + 3] == "Sends problem reports", pages and pages[0][1])
        check("its hint", pages and any(t.startswith("On. The last report was sent") for t in pages[0][1]))
        # off
        ns["PORTAL_URL"] = "http://127.0.0.1:9"
        ns["report"]("error", "never", "queued then turned off", "ValueError: never")
        wait(lambda: queued())
        typed("stop sending problem reports")
        check("off: says so", wait(lambda: "Okay. I will not send problem reports any more." in chat()), chat()[-3:])
        check("off: what waited is thrown away and the thread ends", not queued() and not disk()["queue"] and wait(lambda: rep["thread"] is None, 5) and o["reports"] is False)
        ns["PORTAL_URL"] = SITE; n = len(state()["log"])
        ns["report"]("error", "after off", "x", "ValueError: after off"); time.sleep(1)
        check("off: nothing is sent", len(state()["log"]) == n and rep["thread"] is None)
        check("the switch and the told line are not in backups", "reports" in ns["BACKUP_SKIP"] and "reports_told" in ns["BACKUP_SKIP"])
        saved = json.loads(ns["SETTINGS_FILE"].read_text(encoding="utf-8"))
        check("saved as off, key not in settings", saved["reports"] is False and key not in ns["SETTINGS_FILE"].read_text(encoding="utf-8"))
        check("turning it on again keeps the same code", code in q("turn on problem reports"))
        ui(lambda: box.heard("stop sending problem reports"))
        check("spoken: stop sending problem reports", wait(lambda: o["reports"] is False, 8), chat()[-3:])
        time.sleep(1.5); ui(lambda: box.heard("turn on problem reports"))
        check("spoken: turn on problem reports", wait(lambda: o["reports"] is True, 8), chat()[-3:])
    except Exception:
        import traceback; check("ran through", False, traceback.format_exc())
    print("%d/%d END" % (sum(ok), len(ok)), flush=True); os._exit(0)
Box = ns["AnswerBox"]; ns["box_ref"] = []; orig = Box.__init__
def init(self, *a, **k): orig(self, *a, **k); ns["box_ref"].append(self)
Box.__init__ = init
threading.Thread(target=drive, daemon=True).start(); ns["main"]()
