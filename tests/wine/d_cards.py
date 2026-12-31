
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
        box.started = time.time(); TALK["secs"] = 0.2
        import json
        day = ns["today_number"]()
        CARDS = [("What makes energy in a cell?", "mitochondria"), ("Where is DNA kept?", "The nucleus"), ("What do plants make?", "glucose and oxygen"), ("How many chambers in a human heart?", "4"), ("What is the process of cell division called?", "mitosis")]
        LOOK = []
        def fake(p):
            if "study cards" in p: return "Here you go: " + json.dumps([{"q": a, "a": b} for a, b in CARDS])
            if "Reply with only yes or no" in p: return "yes" if "powerhouse" in p else "no"
            return ""
        SHORTANS["f"] = fake
        def look(p, png): LOOK.append(p); return json.dumps([{"q": "On screen?", "a": "yes"}])
        ns["look_text"] = look
        ns["ATTACHED"].update(name="Cells.txt", text="Cells are the basic unit of life and have many parts. " * 10)
        r = q("how many cards are due"); check("none yet", r.startswith("You have no study cards yet"), r)
        r = q("study my cards"); check("study with none", r.startswith("You have no study cards yet") and not ns["QUIZ"]["on"], r)
        r = reply_to("make cards for biology from this"); check("make cards for a class from the file", r.startswith("Added 5 cards to biology."), r)
        check("from the file's text, not the screen", any("basic unit of life" in p for p in SHORT) and not LOOK)
        r = reply_to("make flashcards for biology from this"); check("no doubles", r == "You already have those cards in biology.", r)
        raw = (ns["DATA_DIR"] / "cards.bin").read_bytes(); check("kept encrypted", b"mitochondria" not in raw and b"biology" not in raw)
        r = q("make cards from this"); check("without a class, the file's title", "to cells." in r, r)
        ns["ATTACHED"].update(name="", text=""); ns["connect_browser"] = lambda: 1 / 0
        r = q("make cards for history from this"); check("nothing open: a picture of the screen", r.startswith("Added 1 card to history.") and len(LOOK) == 1 and "open test" in LOOK[0], (r, len(LOOK)))
        class Page:
            def call(s, m, **k): return {"result": {"value": ["Volcanoes | Site", "Lava is molten rock that comes out of a volcano. " * 10]}}
            def close(s): pass
        ns["connect_browser"] = lambda: Page(); SHORT.clear()
        r = q("make cards from this page"); check("a web page, deck named by its title", "to volcanoes." in r and "molten rock" in SHORT[0], r)
        ns["look_text"] = lambda p, png: "[]"; ns["connect_browser"] = lambda: 1 / 0
        r = q("make cards from this"); check("an open test on screen: none made", "open test" in r, r)
        ns["look_text"] = lambda p, png: ""; r = q("make cards from this"); check("no AI: plain answer", "could not reach" in r, r)
        decks = ns["load_decks"](); del decks["cells"], decks["history"], decks["volcanoes"]; ns["save_decks"](decks)
        r = reply_to("how many cards are due"); check("how many are due", r == "5 cards are due today: 5 biology.", r)
        for t in ("study tips for tomorrow", "make cards for mum", "study chemistry", "quiz me on the french revolution", "how many cards are in a deck", "make a birthday card from this"):
            r = ns["card_command"](ns["say_plain"](t)); check("left alone: " + t, r is None, r)
        r = q("study chemistry cards"); check("no such deck, said so", r.startswith("You have no chemistry cards yet"), r)
        SAID.clear(); r = reply_to("study biology"); check("first card asked", r == "Card 1 of 5, biology: What makes energy in a cell?", r); time.sleep(1); check("asked aloud though typed", any("What makes energy" in s for s in SAID), SAID)
        SHORT.clear(); r = reply_to("Mitochondria."); check("exact answer, no AI", r.startswith("Right.") and "Card 2 of 5" in r and not [p for p in SHORT if "yes or no" in p], (r, SHORT))
        r = reply_to("its in the nucleus"); check("near answer in code", r.startswith("Right.") and not [p for p in SHORT if "yes or no" in p], (r, SHORT))
        r = reply_to("sugar"); check("wrong: says the answer", "Not quite. The answer is glucose and oxygen." in r and "Card 4 of 5" in r, r)
        r = reply_to("I was right"); check("i was right", r.startswith("Okay, counted as right.") and "Card 4 of 5" in r, r)
        d = ns["load_decks"]()["biology"]; check("counted right: waits 2 days", d[2]["due"] == day + 2 and d[2]["step"] == 1, d[2])
        r = reply_to("5"); check("a different number is wrong", r.startswith("Not quite") or "Not quite" in r, r)
        r = reply_to("meiosis"); check("mitosis is not meiosis; session ends with the score", "Not quite. The answer is mitosis." in r and "You got 3 of 5 right." in r and not ns["QUIZ"]["on"], r)
        d = ns["load_decks"]()["biology"]; check("missed comes back tomorrow, known waits 2", [c["due"] - day for c in d] == [2, 2, 2, 1, 1], [c["due"] - day for c in d])
        r = q("i was right"); check("i was right after the last card", r == "Okay, counted as right.", r); check("...", ns["load_decks"]()["biology"][4]["due"] - day == 2)
        check("nothing due now", q("how many cards are due") == "No cards are due today." and q("study biology") == "No biology cards are due today.")
        # spacing 2, 4, 8, 16, 35, 90
        got = []
        for k in range(8):
            d = ns["load_decks"](); c = d["biology"][0]; step = c["step"] if k else 0
            ns["card_mark"]("biology", 0, step, True); got.append(ns["load_decks"]()["biology"][0]["due"] - day)
        check("waits 2, 4, 8, 16, 35, 90 days", got == [2, 4, 8, 16, 35, 90, 90, 90], got)
        def due_all():
            d = ns["load_decks"]()
            for c in d["biology"]: c["due"] = day
            ns["save_decks"](d)
        due_all(); SHORT.clear(); q("quiz me on my biology cards"); r = q("the powerhouse thing"); check("otherwise the small model says yes or no", r.startswith("Right.") and len([p for p in SHORT if "yes or no" in p]) == 1, (r, SHORT))
        r = q("i dont know"); check("i dont know counts as missed", "Not quite" in r, r)
        r = q("stop studying"); check("stop studying", "You got 1 of 2 right." in r and not ns["QUIZ"]["on"], r)
        r = q("stop studying"); check("when not studying", r == "We are not studying right now.", r)
        # never both
        due_all(); ns["QUIZ"].update(on=True, items=[("Screen quiz?", "blue")], at=0, right=0)
        r = q("study biology"); check("a screen quiz keeps its answers", "That is the end" in r and not ns["study_mine"](), r)
        q("study biology"); r = q("quiz me"); check("while studying, 'quiz me' is taken as the answer only", ns["study_mine"]() and ("Card 2" in r), r); ui(box.new_chat); check("new chat ends it", not ns["QUIZ"]["on"] and not ns["study_mine"]())
        ns["look_text"] = lambda p, png: json.dumps([{"q": "Real quiz q?", "a": "a"}]); r = q("quiz me"); r = q("a"); check("the screen quiz works after", "That is the end" in r and "Card" not in r, r)
        # spoken and call
        due_all(); time.sleep(3); ui(box.new_chat); n0 = len(replies()); print("    after new chat", n0, busy.is_set(), flush=True); SAID.clear(); ui(lambda: box.heard("study my biology cards")); wait(lambda: ns["study_mine"](), 8); time.sleep(1.2)
        check("spoken: card in the chat once and aloud", sum("Card 1 of" in x for x in replies()[n0:]) == 1 and any("Card 1 of" in s for s in SAID), (replies(), SAID))
        ui(lambda: box.heard("mitochondria")); check("spoken answer: verdict in the chat", wait(lambda: any("Card 2 of" in x for x in replies()[n0:]), 8), replies())
        ui(box.start_call); time.sleep(.3); call = ns["CALL"]["id"]; ui(lambda: box.call_said(call, "stop")); time.sleep(.8); check("stop in a call ends studying", not ns["QUIZ"]["on"] and any("Done studying" in x for x in replies()), replies()[-2:]); ui(box.end_call)
        (ns["DATA_DIR"] / "cards.bin").write_bytes(b"junk"); ns["look_text"] = lambda p, png: json.dumps([{"q": "New?", "a": "a"}]); r = q("make cards from this"); check("damaged deck file: not overwritten", (ns["DATA_DIR"] / "cards.bin").read_bytes() == b"junk" and "left them alone" in r, r)
        (ns["DATA_DIR"] / "cards.bin").unlink()
    except Exception:
        import traceback; check("ran through", False, traceback.format_exc())
    print("%d/%d END" % (sum(ok), len(ok)), flush=True); os._exit(0)
Box = ns["AnswerBox"]; ns["box_ref"] = []; orig = Box.__init__
def init(self, *a, **k): orig(self, *a, **k); ns["box_ref"].append(self)
Box.__init__ = init
threading.Thread(target=drive, daemon=True).start(); ns["main"]()
