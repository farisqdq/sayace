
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
        box.started = time.time(); TALK["secs"] = 2
        text = "\n".join("Paragraph %d begins here. " % p + " ".join("Sentence %d of paragraph %d talks about cells and energy in a plain way." % (s, p) for s in range(8)) for p in range(6))
        ns["ATTACHED"].update(name="Chapter 3.txt", text=text)
        parts = ns["reading_parts"](text); R = ns["READING"]
        check("parts: about 150 words, never over, under 880 letters", len(parts) > 3 and all(len(p.split()) <= 150 and len(p) <= 880 for p in parts), [(len(p.split()), len(p)) for p in parts])
        check("parts: every word, in order", " ".join(" ".join(parts).split()) == " ".join(text.split()))
        check("parts: cut at ends of sentences", all(p.rstrip()[-1] in ".!?" for p in parts))
        long = ns["reading_parts"]("word " * 5000); check("one huge sentence is still cut", all(len(p.split()) <= 150 and len(p) <= 880 for p in long) and sum(len(p.split()) for p in long) == 5000, len(long))
        check("empty text: no parts", ns["reading_parts"]("  \n \n") == [])
        read = lambda: [s for s in SAID if s in parts]
        saved = lambda: ns["load_readings"]()
        r = reply_to("read my chapter to me"); check("starts", r.startswith("Reading Chapter 3 in %d parts" % len(parts)), r)
        wait(lambda: len(read()) >= 2, 14); check("reads the parts in order as written", read()[:2] == parts[:2], [s[:40] for s in SAID])
        check("shows where it is", wait(lambda: any("part 2 of %d" % len(parts) in x for x in replies()), 3), replies()[-3:])
        r = reply_to("stop"); n = len(read()); time.sleep(2); check("typed stop keeps the place", "Stopped at part 2 of" in r and len(read()) == n and not R["on"] and saved()[-1]["at"] == 1, (r, saved()[-1]["at"]))
        raw = (ns["DATA_DIR"] / "readings.bin").read_bytes(); check("kept encrypted", b"Paragraph" not in raw and b"Chapter" not in raw)
        chats = "".join(p.read_text(encoding="utf-8") for p in ns["CHATS_DIR"].glob("%s.json" % box.chat_id)); check("the text is not copied into the chat file", "talks about cells" not in chats)
        r = reply_to("stop"); check("stop with nothing being read is left to the rest", "Stopped at" in r, r) if time.time() - R["hushed"] < 20 else None
        R["hushed"] = 0.0; check("stop, long after, is not mine", ns["reading_command"]("stop") is None)
        ns["ATTACHED"].update(name="", text=""); R["rec"] = None; SAID.clear(); TALK["secs"] = 0.4
        r = reply_to("carry on reading"); check("carry on, later, with the file closed", r == "Carrying on with Chapter 3 at part 2 of %d." % len(parts), r)
        wait(lambda: len(read()) >= 1, 8); check("goes on from the part it stopped at", read()[0] == parts[1], [s[:40] for s in SAID])
        wait(lambda: len(read()) >= 3, 8); ns["reading_hush"](); at = saved()[-1]["at"]; SAID.clear()
        r = reply_to("go back a bit"); wait(lambda: len(read()) >= 1, 8); check("go back a bit repeats the part before", read()[0] == parts[at - 1], (at, r, [s[:30] for s in SAID]))
        wait(lambda: any("That is the end of Chapter 3" in s for s in SAID), 25); check("reads to the end", read() == parts[at - 1:] and saved()[-1]["at"] == len(parts), (at, len(read())))
        r = reply_to("keep reading my chapter"); check("nothing left to carry on", r.startswith("I have nothing to carry on"), r)
        # talking over it
        ns["ATTACHED"].update(name="Chapter 3.txt", text=text); TALK["secs"] = 3; SAID.clear()
        def begin():
            SAID.clear(); q("read this whole file to me"); wait(lambda: len(read()) == 1, 8); time.sleep(.5)
        begin(); ui(ns["barge_in"]); ui(lambda: box.heard("stop")); time.sleep(3.5); check("talked over with stop: stops, place kept", not R["on"] and len(read()) == 1 and saved()[-1]["at"] == 0, (R["on"], len(read())))
        check("and says so", any("Stopped at part 1" in x for x in replies()[-2:]), replies()[-2:])
        begin(); ui(ns["barge_in"]); ui(lambda: box.heard("what is the capital of France")); time.sleep(3.5); check("talked over with a question: stops", not R["on"] and len(read()) == 1 and saved()[-1]["at"] == 0)
        wait(lambda: not busy.is_set() and not ns["auto_running"], 15)
        TALK["secs"] = 8; begin(); ui(ns["barge_in"]); time.sleep(.5); ui(ns["false_alarm"]); wait(lambda: len(read()) >= 3, 30); TALK["secs"] = 3; check("only a noise: says the rest and goes on", R["on"] and read()[1:3] == [parts[0], parts[1]], (R["on"], [s[:30] for s in SAID])); ns["reading_hush"]()
        begin(); ui(ns["barge_in"]); time.sleep(14); check("cut off and nothing heard: stops and keeps the place", not R["on"] and saved()[-1]["at"] == 0)
        begin(); ns["speaking"].kill(); time.sleep(1); check("speech cut by Esc or a button: stops", not R["on"] and saved()[-1]["at"] == 0)
        ui(box.start_call); time.sleep(.3); call = ns["CALL"]["id"]
        begin(); ui(lambda: box.call_said(call, "stop")); time.sleep(1); check("in a call, stop works", not R["on"] and any("Stopped at part 1" in x for x in replies()[-3:]), (R["on"], box.call_panel is not None, call, ns["CALL"]["id"], ns["CALL"]["on"], ns["CALL"]["muted"], replies()[-3:]))
        begin(); ui(lambda: box.call_press("quiet")); time.sleep(1.5); check("voice off in a call: stops", not R["on"] and saved()[-1]["at"] == 0)
        ui(box.end_call); TALK["secs"] = 2
        begin(); ns["speak"]("Reminder: tea."); wait(lambda: len(read()) >= 3, 12); TALK["secs"] = 0.4; check("something else said over it: that part again, then on", read()[:3] == [parts[0], parts[0], parts[1]], [s[:30] for s in SAID]); ns["reading_hush"]()
        o["quiet_until"] = time.time() + 300; r = q("read my chapter to me"); check("quiet time: does not start", "quiet time" in r and not R["on"], r)
        r = q("carry on reading"); check("quiet time: does not carry on", "quiet time" in r, r); o["quiet_until"] = 0
        # web page
        class Page:
            def call(s, m, **k): return {"result": {"value": ["Long Article - News Site", text.replace("cells", "rivers")]}}
            def close(s): pass
        ns["connect_browser"] = lambda: Page(); ns["ATTACHED"].update(name="", text=""); SAID.clear()
        r = q("read the whole page"); check("reads a web page", r.startswith("Reading Long Article in"), r); wait(lambda: any("rivers" in s for s in SAID), 8); check("page words said", any("rivers" in s for s in SAID)); ns["reading_hush"]()
        check("carry on by name", q("keep reading my chapter").startswith("Carrying on with"), ""); ns["reading_hush"]()
        r = q("continue reading the long article"); check("carry on the named one", "Long Article" in r, r); ns["reading_hush"]()
        ns["connect_browser"] = lambda: 1 / 0; r = q("read the whole page"); check("no page and no file: plain answer", r.startswith("I could not find anything to read"), r)
        ns["ATTACHED"].update(name="empty.txt", text="   "); r = q("read this whole file to me"); check("empty file", r.startswith("I could not find anything"), r); ns["ATTACHED"].update(name="", text="")
        for t in ("read my mind", "read this", "read the page", "keep reading that book recommendation list", "go back", "carry on", "read my notes", "how do i get kids to read the whole book"):
            r = ns["reading_command"](ns["say_plain"](t)) if t != "keep reading that book recommendation list" else None
            check("left alone: " + t, r is None, r)
        for k in range(25): ns["save_reading"]({"name": "r%d" % k, "key": "k%d" % k, "parts": ["a."], "at": 0})
        check("twenty are kept", len(saved()) == 20 and saved()[-1]["name"] == "r24", len(saved()))
        (ns["DATA_DIR"] / "readings.bin").write_bytes(b"rubbish"); check("a damaged file is no crash", saved() == [] and q("carry on reading").startswith("I have nothing"))
        # check me as we go
        (ns["DATA_DIR"] / "readings.bin").unlink(); TALK["secs"] = 0.3; SHORT.clear(); SAID.clear()
        def fake(p):
            if "Write ONE short question" in p: return "What do cells use?"
            if "listener answered" in p: return "Yes, that is right, cells use energy."
            return ""
        SHORTANS["f"] = fake; ns["ATTACHED"].update(name="Chapter 3.txt", text=text)
        r = q("check me as we go"); check("asked before reading", r.startswith("Okay. I will ask"), r)
        ui(lambda: box.heard("read my chapter to me")); wait(lambda: ns["QUIZ"]["on"], 12); time.sleep(1.5)
        check("one question after the first part", ns["QUIZ"]["on"] and not R["on"] and len(read()) == 1 and "What do cells use?" in SAID, ([s[:30] for s in SAID], ns["QUIZ"]["on"]))
        check("about that part only", parts[0] in SHORT[0] and parts[1] not in SHORT[0])
        check("the question is in the chat", any("What do cells use?" in x for x in replies()), replies()[-2:])
        r = reply_to("they use energy, which they get from the food that is made by the plant in the daytime and stored"); check("a long typed answer is judged and it reads on", "cells use energy" in r and R["on"], r)
        wait(lambda: ns["QUIZ"]["on"], 12); check("next part then next question", ns["QUIZ"]["on"] and len(read()) == 2 and read()[1] == parts[1], len(read()))
        ui(lambda: box.heard("just read")); wait(lambda: len(read()) >= 4, 12); check("just read: no more questions", not ns["QUIZ"]["on"] and not R["check"] and len(read()) >= 4 and read()[2] == parts[2], [s[:30] for s in SAID]); ns["reading_hush"]()
        q("check me as we go"); q("carry on reading"); wait(lambda: ns["QUIZ"]["on"], 12)
        r = q("stop"); check("stop at a question", "stopped" in r and not ns["QUIZ"]["on"] and not R["on"], r)
        ns["QUIZ"].update(on=True, items=[("Real quiz?", "yes")], at=0, right=0); ns["reading_command"]("carry on reading"); time.sleep(3); check("never two waiting: a real quiz keeps its answers", ns["QUIZ"]["on"] and ns["QUIZ"]["items"][0][0] == "Real quiz?" , ns["QUIZ"]); 
        r = q("yes"); check("the answer goes to the quiz", "That is the end" in r, r); ns["reading_hush"]()
        SHORTANS["f"] = lambda p: ""; SAID.clear(); q("read my chapter to me"); wait(lambda: len(read()) >= 2, 8); check("no AI: just reads on", len(read()) >= 2 and not ns["QUIZ"]["on"]); ns["reading_hush"](); R["check"] = False
    except Exception:
        import traceback; check("ran through", False, traceback.format_exc())
    print("%d/%d END" % (sum(ok), len(ok)), flush=True); os._exit(0)
Box = ns["AnswerBox"]; ns["box_ref"] = []; orig = Box.__init__
def init(self, *a, **k): orig(self, *a, **k); ns["box_ref"].append(self)
Box.__init__ = init
threading.Thread(target=drive, daemon=True).start(); ns["main"]()
