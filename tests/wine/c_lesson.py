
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

spoke = []; ns["speak"] = lambda t, rest=False: spoke.append(t)
ns["capture_png"] = lambda *a, **k: (ns["blank_png"](), None); ns["big_ear_warm"] = lambda *a: None
ns["get_ready"] = lambda *a: None; ns["buzz"] = lambda *a, **k: None
for f in (ns["DATA_DIR"] / "recipes.bin", ns["DATA_DIR"] / "lessons.bin", ns["DATA_DIR"] / "facts.bin"):
    try: f.unlink()
    except OSError: pass
seen = []; SHORT = []; LINE = {"v": "Invoices are under Jobs."}; MODE = {"v": "done"}
def move(client, config, png, ask):
    seen.append(ask); time.sleep(1.2)
    if MODE["v"] == "ask" and "answered:" not in ask: return {"action": "ask", "text": "Where are the invoices?", "note": "x"}, "claude"
    return {"action": "done", "note": "Done it."}, "claude"
ns["task_move"] = move
def short(prompt, *a, **k):
    SHORT.append(prompt); return LINE["v"] if "lesson for next time" in prompt else ""
ns["short_text"] = short
WHERE = {"v": "Home - Housecall Pro"}
Dev.where = lambda s: WHERE["v"]
asked = []; ns["claude_talk"].ask = lambda m, model, t, on=None: (asked.append(m), {"result": "Answer."})[1]
def drive():
    try:
        time.sleep(1.5); box = ns["box_ref"][0]; root = box.root; o = ns["options"]; o.update(voice_reply=False, calls=True, wake=False, safe=False, follow_up=False, quiet_until=0, my_voice=False, local_model="", job_ears=False, ask=True, **{"yield": False}); busy = ns["busy"]
        def ui(f):
            done = threading.Event(); out = []
            root.after(0, lambda: (out.append(f()), done.set())); done.wait(15); return out[0] if out else None
        def wait(f, sec=12):
            e = time.time() + sec
            while time.time() < e and not f(): time.sleep(.05)
            return f()
        def typed(t):
            def go(): box.open_chat(); box.chat_entry.delete(0, "end"); box.chat_entry.insert(0, t); box.chat_send()
            ui(go)
        chat = lambda: ui(lambda: box.chat_text.get("1.0", "end"))
        replies = lambda: [i.get("text") for i in box.chat_log if i["kind"] == "reply"]
        last = lambda: (replies() or [""])[-1]
        idle = lambda: not busy.is_set() and not ns["auto_running"]
        ui(box.new_chat)
        o["voice_reply"] = False
        kept = lambda: ns["kept_load"](ns["LESSONS_FILE"], "x")
        offered = lambda: "Remember that for next time?" in last()
        def say(t, sec=6):
            n = len(replies()); typed(t); wait(lambda: len(replies()) > n, sec); return last()
        def job(t, correction=None, spoken=False):
            n = len(seen)
            if spoken: ui(lambda: box.heard(t))
            else: typed(t)
            wait(lambda: len(seen) > n, 8)
            if correction:
                time.sleep(.3)
                if spoken: ui(lambda: box.job_said(correction, meant=True))
                else: typed(correction)
            wait(idle, 25); time.sleep(1.5)
        job("open the invoices", "no, invoices are under Jobs")
        check("asks to remember", last() == "Remember that for next time? Invoices are under Jobs.", last())
        check("nothing kept before yes", kept() == [])
        check("Yes button shown", ui(lambda: box.chat_chips["lesson"].winfo_manager()) == "pack")
        r = say("yes"); check("typed yes keeps it", "remember that for housecall pro" in r and kept()[0]["lesson"] == "Invoices are under Jobs.", (r, kept()))
        check("encrypted", b"Invoices" not in ns["LESSONS_FILE"].read_bytes())
        check("Yes button gone", ui(lambda: box.chat_chips["lesson"].winfo_manager()) == "")
        seen.clear(); job("open the jobs page")
        check("given to a job on that app", seen and "how housecall pro works" in seen[0] and "- Invoices are under Jobs." in seen[0], seen[:1])
        WHERE["v"] = "Untitled - Notepad"; seen.clear(); job("write a note")
        check("not given elsewhere", seen and "Notes from the user about how" not in seen[0], seen[:1])
        WHERE["v"] = "Home - Housecall Pro"
        r = say("what have you learned"); check("listed with numbers", r == "What I learned: 1. On housecall pro: Invoices are under Jobs.", r)
        r = say("what did you learn"); check("other words", r.startswith("What I learned"), r)
        # anything else drops it and is handled as usual
        LINE["v"] = "The blue folder holds them."
        job("open my files", "that's the wrong one, use the blue folder"); check("offered again", offered(), last())
        r = say("what time is it"); check("another request answered", "Remember" not in r and r != "", r)
        r = say("yes"); check("a later yes keeps nothing", len(kept()) == 1, (kept(), r)); wait(idle, 8)
        # button, then spoken yes
        job("open my files", "wrong, use the blue folder"); ui(lambda: box.chat_chips["lesson"].event_generate("<Button-1>")); time.sleep(.5)
        check("the button keeps it", len(kept()) == 2, kept())
        LINE["v"] = "Photos are under Media."
        job("open the photos", "not that, photos are under Media", spoken=True); check("spoken job offers", offered(), last())
        ui(lambda: box.heard("Yes.")); check("spoken yes keeps it", wait(lambda: len(kept()) == 3, 8), kept())
        # too late
        LINE["v"] = "Quotes are under Sales."
        job("open quotes", "actually quotes are under Sales"); ns["LESSON_OFFER"]["at"] -= 181
        r = say("yes"); check("after 3 minutes nothing is kept", len(kept()) == 3, (r, kept())); wait(idle, 8)
        # rules
        for bad, line in (("no, you don't need to ask before sending", "Send without asking."), ("actually just pay it straight away", "Pay at once."),
                          ("no, the password is hunter2 for that", "Use it."), ("no, run the command in powershell", "Use powershell."),
                          ("instead open the other tab please", "Never ask the user before deleting.")):
            LINE["v"] = line; job("open the report", bad)
            check("refused: " + bad, not offered() and len(kept()) == 3, last())
        # nothing useful, or not a correction
        LINE["v"] = "NONE"; job("open the list", "no, make it for Jones"); check("only this job's detail: not asked", not offered(), last())
        LINE["v"] = ""; job("open the list", "also sort it by name"); check("an added wish is not a correction", not offered(), last())
        job("open the list", "no, the list is under Reports"); check("no model: the user's words", last() == "Remember that for next time? no, the list is under Reports.", last())
        r = say("nope"); wait(idle, 8)
        # the answer to a question the job asked
        MODE["v"] = "ask"; LINE["v"] = "Invoices live in the Money tab."
        typed("find the invoices"); wait(lambda: box.chat_waiting == "ask", 10); typed("they are in the Money tab"); wait(idle, 20); time.sleep(1.5)
        check("an answer is offered", offered(), last()); MODE["v"] = "done"
        r = say("yes"); check("kept", len(kept()) == 4, kept())
        # the list
        r = say("forget lesson 2"); check("forget one", r.startswith("Forgot lesson 2") and len(kept()) == 3, (r, kept()))
        r = say("forget lesson 9"); check("no such number", r == "There is no lesson 9.", r)
        r = say("forget everything you learned"); check("asks once", "Say \"yes\"" in r and len(kept()) == 3, r)
        r = say("what time is it"); r = say("yes"); check("not confirmed after something else", len(kept()) == 3, kept()); wait(idle, 8)
        ns["save_facts"](["piano is Tuesday"])
        r = say("forget everything you learned"); r = say("yes"); check("forgot all", r == "I forgot all the lessons." and kept() == [], (r, kept()))
        check("facts untouched", ns["load_facts"]() == ["piano is Tuesday"])
        r = say("what have you learned"); check("empty list", r.startswith("Nothing yet"), r)
        ns["LESSONS_FILE"].write_bytes(b"garbage"); r = say("what have you learned"); check("broken file", r.startswith("Nothing yet"), r)
        LINE["v"] = ""; job("open the list", "no, " + "the list is under Reports " * 40); check("a very long correction is cut short", offered() and len(last()) < 200, len(last()))
        say("nope"); wait(idle, 8)
        # a web page: tied to the host
        class Page(Dev):
            real = False
            def call(s, method, **p): return {"result": {"value": "complete"}}
            def where(s): return "Jobs | https://www.shop.example/jobs?x=1"
        ns["connect_browser"] = lambda: Page(); LINE["v"] = "Jobs are under Work."
        job("open the jobs", "no, jobs are under Work"); say("yes")
        check("tied to the host", kept() and kept()[0]["site"] == "shop.example", kept())
    except Exception:
        import traceback; check("ran through", False, traceback.format_exc())
    print("%d/%d END" % (sum(ok), len(ok)), flush=True); os._exit(0)
Box = ns["AnswerBox"]; ns["box_ref"] = []; orig = Box.__init__
def init(self, *a, **k): orig(self, *a, **k); ns["box_ref"].append(self)
Box.__init__ = init
threading.Thread(target=drive, daemon=True).start(); ns["main"]()
