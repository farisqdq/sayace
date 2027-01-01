
import os, time, threading, json, re
ns = {"__name__": "sa"}; exec(compile(open(os.environ.get("APP", r"Z:\home\user\sayace\screen_answer.pyw"), encoding="utf-8").read(), "screen_answer", "exec"), ns)
for n in ("extension_server", "launcher_watch"): ns[n] = lambda *a: None
ns["wake_watch"] = lambda *a: None
ns["door_watch"] = lambda *a, **k: None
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
        acted = []
        ns["system_action"] = lambda a: acted.append(a); ns["press_keys"] = lambda a: acted.append(a)
        ns["look_text"] = lambda p, png: '[{"q": "What is 2 and 2?", "a": "4"}]' if "quiz" in p or "cards" in p else "Some words on the screen."
        ns["weather_line"] = lambda: "Fine."; ns["sports_scores"] = lambda *a, **k: ""
        ns["cite_page"] = lambda style: "cited"; ns["file_to_phone"] = lambda name, when="": "sending " + name
        ns["disk_report"] = lambda *a: "disk ok"; ns["self_check"] = lambda: "all ok"; ns["get_voice_model"] = lambda: None
        ns["page_now"] = lambda: "https://example.edu/course"; ns["proof_now"] = lambda: "proof saved"
        ns["activity_report"] = lambda d: "today: nothing"; ns["screen_text"] = lambda: "copied"
        class Dev2:
            def call(s, m, **k): return {"result": {"value": ["My Page - Site", "Cells are the unit of life. " * 40]}}
            def close(s): pass
        ns["connect_browser"] = lambda: Dev2()
        ns["cards_add"]("biology", [("What makes energy in a cell?", "mitochondria")])
        ns["save_reading"]({"name": "ch", "key": "k1", "parts": ["One.", "Two."], "at": 1})
        ns["SHORT"] = SHORT
        SHORTANS["f"] = lambda p: '[{"q": "Unit of life?", "a": "cell"}]' if "study cards" in p else ""
        # every listed phrase is understood by what it stands for
        expect = {"what time is it": "It's ", "set a timer for 10 minutes": "Timer set", "remind me at 6pm to call home": "remind you at 6:00 PM",
                  "what's up today": "It is ", "read this": "Reading Essay", "read this article": "Reading Essay", "watch this page for new jobs": "browser I work in", "what are you watching": "not watching any pages", "quiz me": "Quiz time", "make cards from this": "card", "read my chapter to me": "Reading ",
                  "study my cards": "Card 1 of", "how long is left on my timer": "left on", "note that the essay needs three sources": "Noted",
                  "read my notes": "Your notes", "what did you do today": "today", "where did I leave off": "", "what did I miss": "",
                  "open the microphone setting": "Settings", "quiet for an hour": "Quiet until", "turn the volume up": "Volume up", "lock my computer": "Locked",
                  "how much space do I have": "disk ok", "what did I copy earlier": "copied since", "translate this screen": "Some words",
                  "remember that my class starts at 9": "remember", "what do you remember": "class starts", "check yourself": "all ok",
                  "read the whole page": "Reading ", "cite this page": "cited", "take notes on this video": "browser I work in", "call this page my class site": "Open my class site",
                  "read this file to me": "Reading ", "close the file": "Closed", "send my essay to my phone": "sending essay",
                  "carry on reading": "Carrying on", "go back a bit": "Going back", "how many cards are due": "due today",
                  "snooze": "remind you again", "snooze for an hour": "1 hour", "remind me again in 5 minutes": "5 minutes",
                  "carry on with that": "Carrying on with \"hand in the lab\"", "remind me on Friday at 5 to hand in the essay": "today" if time.strftime("%w%H") < "517" and time.strftime("%w") == "5" else "remind you on friday at 5:00 PM",
                  "when the download finishes, open Steam": "when the download is done: open Steam", "never look at this app": "won't look at Notes",
                  "never look at chase.com": "won't look at chase.com", "what do you never look at": "I never look at: chase.com"}
        ns["private_in_front"] = lambda wanted: "Okay, I won't look at Notes."
        ns["hunt_places"] = lambda: []  # (what is in this PC's own folders does not matter here)
        def cut_off():  # a job that was cut off, for "carry on with that"
            now = time.time() + 2
            ns["job_write"]({"task": "hand in the lab", "context": "", "began": now - 60, "at": now, "why": "closed", "plan": [], "done": 0,
                             "memory": [], "steps": ["opened the page"], "made": [], "number": 1, "doing": None})
        expect.update({"use Jenny's voice": "how I sound", "talk slower": "slower", "speak Spanish": "español", "call yourself Jarvis": "I'm Jarvis now", "use Opus": "Opus from here on", "who answered that": "did.",
                       "find the chat about the essay": "from ", "what's on my calendar today": "Checking your calendar",
                       "walk me through this": "any steps there", "find my essay about history": "couldn't find a file", "look it up": "heck", "what am I holding": "camera", "brainstorm ideas for a party": "Let me think", "check my essay against the rubric": "Let me look at your screen",
                       "help me plan my essay": "What's the essay about?", "test my microphone": "mic ok"})
        ns["mic_test"] = lambda: "mic ok"  # (n_essay.py runs the real one)
        ns["app_go"] = lambda *a, **k: None  # (no real calendar here)
        phrases, began = [], time.time()
        for group, fits, phrase in ns["SAYINGS"]:
            if phrase not in phrases: phrases.append((phrase))
        for group, fits, phrase in ns["SAYINGS"]:
            words = ns["say_plain"](phrase)
            if fits == "job":
                good = bool(ns["STOP_WORDS"].fullmatch(words) or ns["side_words"](phrase)); check("job phrase understood: " + phrase, good)
                if words != "stop": r = q(phrase); check("  and does its thing: " + phrase, r, r)
            elif phrase == "guest mode": check("understood: " + phrase, ns["GUEST_ON"].fullmatch(words))  # (p_guest.py turns it on for real)
            elif fits == "call":
                check("call phrase understood: " + phrase, ns["call_control"](phrase) or ns["thinks_again"](phrase, "User: x") or ns["GOODBYE"].fullmatch(words), phrase)
            else:
                ns["READING"].update(on=False, hushed=0.0); ns["QUIZ"]["on"] = False; ns["reading_hush"]()
                ns["ATTACHED"].update(name="Essay.txt", text="Plants make food from light. " * 30)
                ns["rang"]([{"at": 0, "text": "Reminder: x."}])
                if "quiet" in words: pass
                if phrase == "carry on with that": cut_off()
                r = q(phrase); want = expect.get(phrase)
                check("understood: " + phrase, r is not None and want is not None and want.lower() in str(r).lower(), r)
                if phrase == "call yourself Jarvis": q("go back to Ace")
                o["quiet_until"] = 0; ns["reading_hush"](); ns["QUIZ"]["on"] = False; o.update(talk_language="en", talk_model="haiku", voice_name="alan", voice_speed="fast")
        time.sleep(1); wait(lambda: any("Stopped" in str(i.get("text")) for i in box.chat_log) or box.chat_log and not ns["auto_running"] and time.time() - began > 45, 50)  # (the job that "carry on with that" began is over)
        ui(box.close_settings); o["used_says"] = []; o["reminders"] = []; o["notes"] = []; q("stop watching"); o["never_look"] = []; ns["save_settings"]()
        wait(lambda: any("finish that job" in str(i.get("text")) for i in box.chat_log), 25); wait(lambda: not ns["auto_running"] and not ns["busy"].is_set(), 25); time.sleep(1)  # (nothing may still come in now)
        # the list itself
        ui(box.new_chat); ns["ATTACHED"].update(name="", text=""); ns["RUNG"].update(at=0, items=[]); (ns["DATA_DIR"] / "readings.bin").unlink(missing_ok=True); (ns["DATA_DIR"] / "cards.bin").unlink(missing_ok=True)
        ns["connect_browser"] = lambda: 1/0; ns["port_open"] = lambda p: False
        r = reply_to("what can I say"); lines = r.split("\n")
        items = [l[2:] for l in lines if l.startswith("- ")]
        check("list: at most 12 with More", len(items) == 12 and lines[-1] == "More", r)
        check("list: said aloud is only three", ns["SAY_SHORT"][r].count(",") == 2 and len(ns["SAY_SHORT"][r]) < 160, ns["SAY_SHORT"].get(r))
        check("list: once in the chat", replies().count(r) == 1, replies())
        tags = ui(lambda: [t for t in box.chat_text.tag_names() if t.startswith("pick_say")]); check("list: lines are clickable", len(tags) == 13, tags)
        def click(tag):
            def go():
                box.side.update(); a = box.chat_text.tag_ranges(tag); box.chat_text.see(a[0]); box.side.update(); x, y, w, h = box.chat_text.bbox(a[0])
                box.chat_text.event_generate("<Motion>", x=x+2, y=y+h//2); box.chat_text.event_generate("<Button-1>", x=x+2, y=y+h//2); box.side.update()
            ui(go)
        n = len(box.chat_log); first = sorted(tags, key=lambda t: int(t.rsplit("_", 1)[1]))[0]; click(first); time.sleep(.3)
        check("click puts it in the box, not sent", ui(box.chat_entry.get) == items[0] and len(box.chat_log) == n, (ui(box.chat_entry.get), items[0], len(box.chat_log) - n))
        last = sorted(tags, key=lambda t: int(t.rsplit("_", 1)[1]))[-1]; click(last); time.sleep(.3)
        check("click More shows the next ones", len(box.chat_log) == n + 1 and box.chat_log[-1]["text"] != r)
        r2 = reply_to("more"); check("say more", r2.startswith("Things you can say"), r2[:100])
        ns["RUNG"].update(at=time.time(), items=[{"at": 0, "text": "Reminder: x."}]); r = reply_to("what can i ask you")
        check("after a reminder, snooze first", r.split("\n")[1:3] == ["For that reminder:", "- snooze"], r)
        ns["auto_running"] = True; r = q("what commands are there"); ns["auto_running"] = False
        check("while working, stop first", "While I work:\n- stop" in r.split("For that")[0], r[:100])
        ns["CALL"]["on"] = True; r = q("show me what I can say"); ns["CALL"]["on"] = False; check("in a call, hang up first", r.split("\n")[2] == "- hang up", r[:100])
        check("not a command: what can i say to my boss", q("what can I say to my boss") is None)
        ui(lambda: box.heard("what can I say")); check("spoken: list in the chat once", wait(lambda: any(x.startswith("Things you can say") for x in replies()[-1:]), 5), replies()[-1:])
        # suggestion
        ui(box.new_chat); ns["RUNG"].update(at=0, items=[]); o.update(used_says=[], suggested=[], suggested_at=0.0)
        def tick(): ns["SUGGEST"]["due"] = 0; ui(lambda: ns["suggest_tick"](box))
        box.chat_log.append({"kind": "you", "text": "hi"}); ui(box.open_chat)
        box.started = time.time(); n = len(box.chat_log); tick(); check("none in the first five minutes", len(box.chat_log) == n)
        box.started = time.time() - 400; ns["idle_seconds"] = lambda: 0.0
        for name, on, off in (("job", lambda: ns.__setitem__("auto_running", True), lambda: ns.__setitem__("auto_running", False)),
                              ("call", lambda: ns["CALL"].update(on=True), lambda: ns["CALL"].update(on=False)),
                              ("quiet time", lambda: o.update(quiet_until=time.time() + 100), lambda: o.update(quiet_until=0))):
            on(); tick(); off(); check("none during " + name, len(box.chat_log) == n)
        tick(); check("one suggestion", len(box.chat_log) == n + 1 and "Something you can try" in box.chat_log[-1]["text"], box.chat_log[-1])
        s1 = box.chat_log[-1]["text"]; o["suggested_at"] -= 2 * 86400; tick(); check("not again within three days", len(box.chat_log) == n + 1)
        o["suggested_at"] -= 2 * 86400; tick(); check("a different one later", len(box.chat_log) == n + 2 and box.chat_log[-1]["text"] != s1, box.chat_log[-1])
        q("what time is it"); check("a used phrase is noted", "what time is it" in o["used_says"], o["used_says"])
        r = q("stop suggesting things"); o["suggested_at"] = 0; tick(); check("stop suggesting", not o["suggest"] and len(box.chat_log) == n + 2, r)
        q("start suggesting things"); check("start again", o["suggest"])
    except Exception:
        import traceback; check("ran through", False, traceback.format_exc())
    print("%d/%d END" % (sum(ok), len(ok)), flush=True); os._exit(0)
Box = ns["AnswerBox"]; ns["box_ref"] = []; orig = Box.__init__
def init(self, *a, **k): orig(self, *a, **k); ns["box_ref"].append(self)
Box.__init__ = init
threading.Thread(target=drive, daemon=True).start(); ns["main"]()
