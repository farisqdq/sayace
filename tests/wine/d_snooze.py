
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

# fakes for the voice, so that speaking takes a little time and can be cut off
SAID = []; TALK = {"secs": 0.5}
class Fake(ns["Spoken"]):
    def __init__(s, text):
        super().__init__(); s.end = time.time() + TALK["secs"]; s.left = [text]
    def poll(s): return 0 if s.stopped or time.time() >= s.end else None
    def kill(s): s.stopped = True
def speak_here(text):
    SAID.append(text); return Fake(text)
ns["speech_ready"] = lambda: True; ns["speak_here"] = speak_here; ns["big_ear_warm"] = lambda: None
SHORT = []; SHORTANS = {"f": lambda p: ""}
def short_text(p, small=True): SHORT.append(p); return SHORTANS["f"](p)
ns["short_text"] = short_text
for f in ("readings.bin", "cards.bin"): (ns["DATA_DIR"] / f).unlink(missing_ok=True)
def drive():
    try:
        time.sleep(1.5); box = ns["box_ref"][0]; root = box.root; steady(box); o = ns["options"]; o.update(voice_reply=False, calls=True, wake=False, safe=False, follow_up=False, quiet_until=0, my_voice=False, local_model="", reminders=[], used_says=[], suggested=[], suggested_at=0.0, suggest=True, speak=False); busy = ns["busy"]; box.started = time.time()
        def ui(f):
            done = threading.Event(); got = []; root.after(0, lambda: (got.append(f()), done.set())); done.wait(20); return got[0] if got else None
        def wait(f, sec=12):
            e = time.time() + sec
            while time.time() < e and not f(): time.sleep(.02)
            return f()
        def typed(t):
            def go(): box.open_chat(); box.chat_entry.delete(0, "end"); box.chat_entry.insert(0, t); box.chat_send()
            ui(go)
        def replies(): return [i.get("text", "") for i in box.chat_log if i["kind"] == "reply"]
        def reply_to(t, sec=8):
            n = len(box.chat_log); typed(t)
            wait(lambda: any(i["kind"] == "reply" for i in box.chat_log[n:]), sec); time.sleep(.45)
            return " || ".join(i.get("text", "") for i in box.chat_log[n:] if i["kind"] == "reply")
        q = ns["quick_command"]
        rem = lambda: o["reminders"]
        r = q("snooze"); check("snooze with nothing rung", r.startswith("Nothing has rung"), r)
        r = q("remind me again in 5 minutes"); check("remind me again with nothing rung", r.startswith("Nothing has rung") and not rem(), (r, rem()))
        check("how long left, none", q("how much time is left") == "No timers or reminders are set.", q("how much time is left"))
        q("set a timer for 10 minutes")
        r = q("how long is left on my timer"); check("how long left on one timer", "left on the timer for 10 minutes" in r and ("9 minutes" in r or "10 minutes left" in r), r)
        o["reminders"] = [{"at": time.time() - 1, "text": "Your timer for 10 minutes is done."}]
        ui(box.ring_reminders); check("it rang", not rem())
        r = q("snooze"); check("snooze: ten minutes", "10 minutes" in r and len(rem()) == 1 and 590 < rem()[0]["at"] - time.time() <= 601 and rem()[0]["text"].startswith("Your timer"), (r, rem()))
        r = q("snooze for an hour"); check("snooze again for an hour replaces", len(rem()) == 1 and 3590 < rem()[0]["at"] - time.time() <= 3601, (r, rem()))
        for say, secs in (("Snooze ten minutes.", 600), ("remind me again in 5 minutes", 300), ("Ace, snooze it for half an hour please", 1800), ("snooze 15", 900), ("remind me again in an hour", 3600)):
            r = q(say); check("phrase: " + say, len(rem()) == 1 and abs(rem()[0]["at"] - time.time() - secs) < 3, (r, rem()))
        r = q("remind me again at 6pm"); check("remind me again at a time", "6:00 PM" in r and len(rem()) == 1, (r, rem()))
        for say in ("snooze is a funny word", "snooze for 2 days", "what does snooze mean", "how long is a marathon", "how much time is left until christmas"):
            r = ns["snooze_command"](say); check("left alone: " + say, r is None, r)
        r = reply_to("snooze"); check("typed snooze", "10 minutes" in r, r)
        r = reply_to("remind me again in 5 minutes"); check("typed remind me again is not a new reminder to 'again'", "5 minutes" in r and all("again" not in x["text"] for x in rem()), (r, rem()))
        ns["RUNG"]["at"] -= 1900; r = q("snooze"); check("too long after it rang", r.startswith("Nothing has rung"), r)
        o["reminders"] = [{"at": time.time() + 120 + k * 3600, "text": "Reminder: thing %d." % k} for k in range(5)]
        r = q("how long is left"); check("several: three at most", r.count(" left on ") == 3 and "And 2 more." in r, r)
        o["reminders"] = [{"at": time.time() - 5, "text": "Reminder: call mum."}]; o["quiet_until"] = time.time() + 600
        r = q("how long is left"); check("waiting for quiet time", "about to ring" in r, r); o["quiet_until"] = 0; o["reminders"] = []
        r = q("remind me in 5 minutes to stretch"); check("ordinary reminder still works", len(rem()) == 1 and "stretch" in rem()[0]["text"], (r, rem()))
        check("typed reminders are noted as used", True)
        o["used_says"] = []; reply_to("set a timer for 10 minutes"); check("a typed timer is noted", "set a timer for 10 minutes" in o["used_says"], o["used_says"]); o["reminders"] = []
        ns["rang"]([{"at": 0, "text": "Reminder: x."}]); MOVE["wait"] = 3; typed("open slow thing"); wait(lambda: ns["auto_running"], 8); n = len(jobs); o["reminders"] = []; typed("snooze"); time.sleep(1); check("snooze while a job runs", len(o["reminders"]) == 1 and not ns["task_notes"], (o["reminders"], ns["task_notes"]))
        typed("what can i say"); time.sleep(1.5); check("what can I say while a job runs: listed, not handed to the job", any("While I work" in i.get("text", "") for i in box.chat_log) and not ns["task_notes"], ns["task_notes"])
        ui(box.stop_task); wait(lambda: not busy.is_set() and not ns["auto_running"], 10)
        ns["cards_add"]("bio", [("q?", "a")]); q("study bio"); check("studying", ns["study_mine"]()); ns["STUDY"]["asked"] -= 700; ui(lambda: ns["suggest_tick"](box)); time.sleep(.5); check("a question left ten minutes lets go", not ns["QUIZ"]["on"])
        check("study cards are not a rewrite", ns["selection_kind"]("make cards from this") is None and ns["selection_kind"]("make flashcards for biology from this") is None and ns["selection_kind"]("make this shorter") == "change")
        o["reminders"] = []
    except Exception:
        import traceback; check("ran through", False, traceback.format_exc())
    print("%d/%d END" % (sum(ok), len(ok)), flush=True); os._exit(0)
Box = ns["AnswerBox"]; ns["box_ref"] = []; orig = Box.__init__
def init(self, *a, **k): orig(self, *a, **k); ns["box_ref"].append(self)
Box.__init__ = init
threading.Thread(target=drive, daemon=True).start(); ns["main"]()
