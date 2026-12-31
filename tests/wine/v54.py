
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

import tempfile, pathlib
opened = []; os.startfile = lambda p, *a: opened.append(str(p))
PART = os.environ.get("PART", "0")
def drive():
    try:
        time.sleep(1.5); box = ns["box_ref"][0]; root = box.root; steady(box); o = ns["options"]
        o.update(voice_reply=False, calls=True, wake=False, safe=False, follow_up=False, quiet_until=0, my_voice=False, local_model="", reminders=[], schedules=[], my_words=[], sites={}, bookmarks=True)
        busy = ns["busy"]
        def ui(f): done = threading.Event(); root.after(0, lambda: (f(), done.set())); done.wait(15)
        def wait(f, sec=12):
            e = time.time() + sec
            while time.time() < e and not f(): time.sleep(.01)
            return f()
        def typed(t):
            def go(): box.open_chat(); box.chat_entry.delete(0, "end"); box.chat_entry.insert(0, t); box.chat_send()
            ui(go)
        replies = lambda: [i.get("text", "") for i in box.chat_log if i.get("kind") == "reply"]
        said = lambda part: any(part in t for t in replies())
        idle = lambda: not busy.is_set() and not ns["auto_running"]
        ui(box.new_chat); time.sleep(.3)
        if PART == "0":
            # --- answers that need no AI, typed
            n = len(asks); typed("what time is it"); check("typed: the time, at once and with no AI", wait(lambda: said("It's "), 4) and len(asks) == n, (replies(), asks))
            typed("what's 15% of 240"); check("typed: a sum", wait(lambda: said("That's 36."), 4) and len(asks) == n, replies()[-2:])
            typed("how many days until christmas"); check("typed: days until", wait(lambda: said("That's today.") or said(" days. It's on "), 4), replies()[-2:])
            typed("what is the capital of France"); check("an ordinary question still goes to the AI", wait(lambda: said("Answer to what is the capital of France"), 6), (replies()[-2:], asks))
            typed("volume up"); check("typed: volume", wait(lambda: said("olume"), 4), replies()[-2:])
            # --- the user's own words and sites
            typed("Miller is M I L L E R"); check("typed: a word spelled out is kept", wait(lambda: o["my_words"] == ["Miller"], 4), o["my_words"])
            d = pathlib.Path(tempfile.mkdtemp()); os.environ["LOCALAPPDATA"] = str(d); p = d / "Google" / "Chrome" / "User Data" / "Default"; p.mkdir(parents=True)
            (p / "Bookmarks").write_text(json.dumps({"roots": {"bar": {"type": "folder", "children": [{"type": "url", "name": "Housecall Pro - Dashboard", "url": "https://pro.housecallpro.com/app"}, {"type": "url", "name": "Canvas", "url": "https://canvas.school.edu/"}]}}}))
            ns["SITES"].update(at=0, list=[]); ns["apps_found"].update(at=time.time(), list=[("Notepad", "notepad.exe")])
            typed("open housecall pro"); check("open a bookmark by name", wait(lambda: opened == ["https://pro.housecallpro.com/app"] and said("Opening Housecall Pro"), 5), (opened, replies()[-2:]))
            typed("open notepad"); check("an app still wins", wait(lambda: opened[-1:] == ["notepad.exe"], 5), opened)
            typed("my class site is canvas.school.edu"); check("a site is given a name", wait(lambda: o["sites"].get("class") == "https://canvas.school.edu", 4), o["sites"])
            typed("open my class site"); check("and opens by that name", wait(lambda: opened[-1:] == ["https://canvas.school.edu"], 5), opened)
            n = len(opened); typed("open the pod bay doors"); check("something that is no app or site goes on to the AI", wait(lambda: said("Answer to open the pod bay doors") or len(jobs) > 0, 8) and len(opened) == n, (opened, replies()[-2:], jobs))
            wait(idle, 10)
            # --- from the phone
            ns["PORTAL"]["inside"] = True
            n = len(asks); ui(lambda: box.phone_said("what time is it")); check("phone: the time with no AI", wait(lambda: sum("It's " in t for t in replies()) >= 2, 5) and len(asks) == n, (replies()[-2:], asks[n:]))
            ui(lambda: box.phone_said("what is the tallest mountain")); check("phone: a question still goes to the AI", wait(lambda: said("Answer to what is the tallest mountain"), 8), (replies()[-2:], asks[n:]))
            wait(idle, 10); ns["PORTAL"]["inside"] = False
            # --- beside a running job
            MOVE["wait"] = 6; del jobs[:]; ui(lambda: box.start_task("job please tidy the desk")); wait(lambda: ns["auto_running"], 5); time.sleep(.5)
            t = time.time(); typed("set a timer for 5 minutes"); good = wait(lambda: len(o["reminders"]) == 1, 3)
            check("during a job: a timer is set at once", good and time.time() - t < 3 and ns["auto_running"] and not ns["task_notes"], (o["reminders"], ns["task_notes"], time.time() - t))
            ui(lambda: box.job_said("volume down", meant=True)); check("during a job: spoken volume is done beside it", wait(lambda: said("olume down") or sum("olume" in t for t in replies()) >= 2, 3) and not ns["task_notes"], (replies()[-3:], ns["task_notes"]))
            typed("use the blue folder"); check("during a job: anything else is passed to the job", wait(lambda: "use the blue folder" in ns["task_notes"] or any("blue folder" in w for w in whole), 4), ns["task_notes"])
            check("the job ran on", wait(lambda: any("tidy the desk" in j for j in jobs), 12), jobs); wait(idle, 10); MOVE["wait"] = .4
        else:
            # --- repeating jobs
            typed("every monday at 8am check my grades"); check("a weekly job is read", wait(lambda: said("Scheduled: every Monday at 08:00"), 4) and o["schedules"] and o["schedules"][-1]["days"] == "mon" and "Next: " in replies()[-1], (replies()[-1:], o["schedules"]))
            typed("on the 1st of every month at 9am total my hours"); check("a monthly job is read", wait(lambda: said("on the 1st of each month at 09:00"), 4) and len(o["schedules"]) == 2, replies()[-1:])
            del jobs[:]; ui(box.run_schedules); time.sleep(1); check("neither runs before its time", not jobs and idle(), jobs)
            o["schedules"][0]["ran"] = time.time() - 8 * 86400; ui(box.run_schedules); check("a weekly job that was missed runs at the next start", wait(lambda: any("check my grades" in j for j in jobs), 8), jobs); wait(idle, 10)
            del jobs[:]; ui(box.run_schedules); time.sleep(1); check("and only once", not jobs, jobs)
            ui(lambda: (setattr(box, "chat_panel", "plans"), box.show_chat())); time.sleep(.3)
            # --- what did I miss
            M = ns["MISSED"]; tick = [1000]; ns["last_input"] = lambda: tick[0]; ns["idle_seconds"] = lambda: 999.0; time.sleep(1.3)
            check("no input for a while counts as away", M["away"])
            o["reminders"] = [{"at": time.time() - 1, "text": "Reminder: call Mueller"}]; ui(box.ring_reminders); check("a reminder that rang while away is kept", wait(lambda: len(M["list"]) == 1, 3), M)
            hud = []; real_hud = box.voice_hud; box.voice_hud = lambda *a, **k: (hud.append(a[0] if a else ""), real_hud(*a, **k))[1]
            ns["idle_seconds"] = lambda: 1.0; tick[0] = 2000
            check("on the way back it says one line", wait(lambda: any("While you were away: Reminder: call Mueller." in h for h in hud), 4) and not M["away"], hud)
            typed("what did I miss"); check("and \"what did I miss\" repeats it", wait(lambda: said("While you were away: Reminder: call Mueller."), 4), replies()[-1:])
            ns["idle_seconds"] = lambda: 999.0; time.sleep(1.3); ns["auto_running"] = True; tick[0] = 3000; time.sleep(1.3); ns["auto_running"] = False
            o["reminders"] = [{"at": time.time() - 1, "text": "Reminder: bins"}]; ui(box.ring_reminders); time.sleep(1.5)
            check("Ace's own clicks in a job are not the user coming back", M["away"] and len(M["list"]) == 1, M); ns["idle_seconds"] = lambda: 1.0; tick[0] = 4000; time.sleep(1.5)
            # --- the Claude plan runs out
            class Proc:
                def __init__(s, lines): s.stdout = iter(lines); s.stdin = s
                def write(s, *a): pass
                def close(s): pass
                def kill(s): pass
                def poll(s): return None
            took = []
            warm = ns["ClaudeWarm"](1, []); warm.take = lambda model: (took.append(model), Proc(['{"type":"system"}\n', json.dumps({"type": "result", "subtype": "success", "is_error": True, "result": "You've hit your 5-hour limit \u00b7 resets 7:30am (UTC)"}) + "\n"]))[1]
            ns["claude_talk"] = warm; L = ns["LIMIT"]
            typed("what is the capital of Peru"); check("the limit message is recognised and said plainly", wait(lambda: said("Your Claude plan has run out for now. It is back at "), 8) and ns["limited"](), (replies()[-1:], L))
            n = len(took); typed("and of Chile"); check("the next question does not start a Claude, and gets the short line", wait(lambda: said("Claude is out until "), 8) and len(took) == n, (replies()[-1:], took))
            typed("what time is it"); check("quick things still work", wait(lambda: sum("It's " in t for t in replies()) >= 1, 4), replies()[-1:])
            def broke(*a): raise RuntimeError("Claude did not answer")
            ns["task_move"] = broke; ui(lambda: box.start_task("job please file the invoices")); check("a job that stops for it says so and is kept", wait(lambda: said("Stopped: ") and said("pick this up again"), 10) and "file the invoices" in L["job"], (replies()[-1:], L))
            wait(idle, 8); L.update(until=time.time() - 1, check=0.0); check("when the plan is back it says so, with the job", wait(lambda: said("Claude is back. Say \"carry on\" and I will pick up where I stopped: job please file the invoices"), 5) and not ns["limited"](), replies()[-1:])
            # --- getting ready
            calls = []; R = ns["READY"]; R["at"] = 0
            for name in ("claude_talk_ready", "big_ear_warm", "installed_apps", "bookmarks"): ns[name] = (lambda name: lambda *a: calls.append(name))(name)
            ns["get_ready"](); time.sleep(.5); check("the name or the hotkey starts everything side by side", sorted(calls) == ["big_ear_warm", "bookmarks", "claude_talk_ready", "installed_apps"], calls)
            ns["get_ready"](); time.sleep(.3); check("and not twice in a row", len(calls) == 4, calls)
    except Exception:
        import traceback; print("FAIL driver", traceback.format_exc(), flush=True)
    print("%d/%d END" % (sum(ok), len(ok)), flush=True); os._exit(0)
Box = ns["AnswerBox"]; ns["box_ref"] = []; orig = Box.__init__
def init(self, *a, **k): orig(self, *a, **k); ns["box_ref"].append(self)
Box.__init__ = init
threading.Thread(target=drive, daemon=True).start(); ns["main"]()
