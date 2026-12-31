
"""The review's fixes under Wine (the reviewer's ir_wine.py, with more cases added)."""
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

# a voice that takes a little time and can be cut off; speak_here is what really says it
SAID = []; TALK = {"secs": 0.4}
class Fake(ns["Spoken"]):
    def __init__(s): super().__init__(); s.end = time.time() + TALK["secs"]
    def poll(s): return 0 if s.stopped or time.time() >= s.end else None
    def kill(s): s.stopped = True
def speak_here(text): SAID.append((time.time(), text)); return Fake()
ns["speech_ready"] = lambda: True; ns["speak_here"] = speak_here; ns["big_ear_warm"] = lambda: None
PHONE = []; REAL_PHONE_SPEAK_ = ns["phone_speak"]; ns["phone_speak"] = lambda text, kind="whole", turn=None: PHONE.append((time.time(), text, kind))
for f in ("readings.bin", "watches.bin"): (ns["DATA_DIR"] / f).unlink(missing_ok=True)

ARTICLE = "\n".join("Heading %d" % p + "\n" + " ".join("Sentence %d of part %d talks about bridges and rivers in a plain way." % (s, p) for s in range(9)) for p in range(5))
PAGE = {"title": "Bridge to be rebuilt", "text": ARTICLE, "url": "https://news.example/bridge", "whole": "", "calls": 0, "on": True}
class Device:
    title = "Bridge to be rebuilt"
    def call(s, method, **k):
        PAGE["calls"] += 1; code = k.get("expression")
        if code == ns["ARTICLE_SCRIPT"]: return {"result": {"value": [PAGE["title"], PAGE["text"], PAGE["url"]]}}
        if code == ns["PAGE_WORDS_SCRIPT"]: return {"result": {"value": [PAGE["title"], PAGE["whole"]]}}
        return {"result": {}}
    def close(s): pass
ns["port_open"] = lambda p: PAGE["on"]; ns["Browser"].tabs = classmethod(lambda cls: [{"id": "t1", "title": PAGE["title"]}]); ns["browser_tab"] = lambda tab: Device()

REAL_PHONE_SPEAK = REAL_PHONE_SPEAK_
LOOK = {"pieces": [], "gap": .3, "cut_at": None, "asked": 0, "finished": 0, "code": 0}
def fake_look(prompt, png, timeout=150, on_text=None, model=None):
    LOOK["asked"] += 1; said = ""
    for piece in LOOK["pieces"]:
        time.sleep(LOOK["gap"])
        if getattr(threading.current_thread(), "read_cut", lambda: False)(): LOOK["cut_at"] = len(said); return 1, "", "stopped"
        said += piece
        if on_text: on_text(piece)
    LOOK["finished"] = time.time(); return LOOK["code"], said, ""
REAL_LOOK = ns["claude_look"]; ns["claude_look"] = fake_look; ns["add_usage"] = lambda *a, **k: None
SENT = ["The first line of the screen is here. ", "Then a second sentence follows it. ", "A third one is written after that. "] + ["Sentence number %d carries on with a long document about gardens and the plants that live in them. " % n for n in range(4, 16)] + ["And this is the very last one."]
FULL = "".join(SENT).strip()
import subprocess
def drive():
    try:
        time.sleep(1.5); box = ns["box_ref"][0]; root = box.root; steady(box); o = ns["options"]; o.update(voice_reply=False, calls=True, wake=False, safe=False, follow_up=False, quiet_until=0, my_voice=False, local_model="", suggest=False, speak=False)
        def ui(f):
            done = threading.Event(); got = []; root.after(0, lambda: (got.append(f()), done.set())); done.wait(20); return got[0] if got else None
        def wait(f, sec=12):
            e = time.time() + sec
            while time.time() < e and not f(): time.sleep(.02)
            return f()
        def typed(t):
            def go(): box.open_chat(); box.chat_entry.delete(0, "end"); box.chat_entry.insert(0, t); box.chat_send()
            ui(go)
        R = ns["READING"]; q = ns["quick_command"]; new = "read_this" in ns
        replies = lambda n=0: [i.get("text", "") for i in box.chat_log[n:] if i["kind"] == "reply"]
        def settle():
            ns["reading_hush"](); time.sleep(.6); SAID.clear(); PHONE.clear(); R["hushed"] = 0.0
        real_look, real_take = REAL_LOOK, ns["claude_warm"].take
        ns["front_title"] = lambda: "essay.pdf - Acrobat Reader"; ns["ATTACHED"].update(name="", text="")
        GEM = []
        class Chunk: text = "These are the words Gemini read off the screen."
        class Models:
            def generate_content(s, **k): GEM.append(1); return Chunk()
            def generate_content_stream(s, **k): GEM.append(1); return iter([Chunk()])
        class FakeGenai:
            class Client:
                def __init__(s, **k): s.models = Models()
        ns["genai"] = FakeGenai; ns["api_key"] = "k"; ns["provider"] = "auto"; ns["count_gemini"] = lambda r: None
        ns["claude_look"] = real_look; TALK["secs"] = .2
        # 1. the Claude plan is known to be used up and there is a Gemini key
        ns["LIMIT"].update(until=time.time() + 3600, check=time.time() + 1800, told=0.0)
        settle(); n = len(box.chat_log); typed("read this"); wait(lambda: GEM, 5); wait(lambda: any("Gemini read" in r for r in replies(n)), 8); time.sleep(.5)
        check("plan used up, Gemini key set: the screen is still read (by Gemini)", GEM and any("Gemini read" in r for r in replies(n)), (len(GEM), replies(n), [s[:60] for _, s in SAID]))
        ns["LIMIT"].update(until=0.0, check=0.0, told=0.0)
        # 2. the plan runs out on this very question: the notice arrives as text, as claude_warm.ask expects it can
        class Proc:
            def __init__(s):
                s.stdin = type("I", (), {"write": lambda self, x: None, "close": lambda self: None})(); s.stdout = s.lines()
            def lines(s):
                yield json.dumps({"type": "stream_event", "event": {"delta": {"type": "text_delta", "text": "You've hit your limit. It resets 3pm."}}}, separators=(",", ":")) + "\n"
                time.sleep(.2); yield '{"type":"stream_event","event":{"type":"message_stop"}}\n'
            def kill(s): pass
            def poll(s): return None
        ns["claude_warm"].take = lambda model: Proc(); GEM.clear()
        settle(); n = len(box.chat_log); typed("read this"); wait(lambda: GEM, 6); time.sleep(2)
        got = replies(n)
        check("the limit notice is not read out as what is on the screen; Gemini takes over", GEM and not any("hit your limit" in s for _, s in SAID) and not any("hit your limit" in r for r in got), (len(GEM), got, [s[:60] for _, s in SAID]))
        ns["claude_warm"].take = real_take; ns["LIMIT"].update(until=0.0, check=0.0, told=0.0); ns["api_key"] = ""; ns["provider"] = "claude"
        if not new:
            print("%d/%d END" % (sum(ok), len(ok)), flush=True); os._exit(0)
        # 3. the AI call runs out of time half way through a long screen
        def half(prompt, png, timeout=150, on_text=None, model=None):
            for n_ in range(8): on_text("Sentence number %d of a long page about gardens and the many plants that grow in them. " % n_); time.sleep(.1)
            raise subprocess.TimeoutExpired("claude", timeout)
        ns["claude_look"] = half; settle(); n = len(box.chat_log); typed("read this"); wait(lambda: SAID, 8); wait(lambda: not ns["screen_reading"](), 40); time.sleep(1); print("   said %d things, the AI call raised TimeoutExpired" % len(SAID), flush=True)
        check("a reading cut off by a failed AI call is not announced as all there is", not any("That is all I can see" in s for _, s in SAID), [s[:50] for _, s in SAID][-3:])
        # 4. stop while the page is still being fetched
        real_words = ns["front_page_words"]
        ns["front_page_words"] = lambda: (time.sleep(3), ("A page", "Words of a page that took a while to fetch. " * 20))[1]
        TALK["secs"] = 1; settle(); typed("read this"); time.sleep(1); typed("stop"); time.sleep(4)
        check("stop said before the page's words have come: no reading starts after it", not SAID and not R["on"], ([s[:40] for _, s in SAID], R["on"]))
        ns["front_page_words"] = real_words
        # 5. 'go back a bit' after a screen reading
        settle(); (ns["DATA_DIR"] / "readings.bin").unlink(missing_ok=True)
        ns["save_reading"]({"name": "Old letter from last week", "key": "old", "parts": ["The old letter, part one.", "The old letter, part two."], "at": 1})
        rows = ns["load_readings"](); rows[0]["when"] = time.time() - 3 * 86400
        (ns["DATA_DIR"] / "readings.bin").write_bytes(ns["_sealed"](json.dumps(rows).encode(), True))
        ns["claude_look"] = lambda prompt, png, timeout=150, on_text=None, model=None: (on_text("Words on the screen just now. ") or (0, "Words on the screen just now.", ""))
        typed("read this"); wait(lambda: SAID, 5); time.sleep(.8); SAID.clear(); r = q("go back a bit"); time.sleep(3.5)
        check("'go back a bit' after a screen reading does not start an unrelated old document", not any("old letter" in s for _, s in SAID), (r, [s[:40] for _, s in SAID]))
        # 6. twenty pages read this way push the saved place in a chapter out
        settle(); (ns["DATA_DIR"] / "readings.bin").unlink(missing_ok=True)
        ns["save_reading"]({"name": "My chapter", "key": "chap", "parts": ["Chapter part one.", "Chapter part two."], "at": 1})
        for k in range(20):
            ns["front_page_words"] = lambda k=k: ("Page %d" % k, "Some words of web page number %d, read once and done with. " % k * 3)
            q("read this")
        settle()
        check("after 20 'read this' the place in the chapter is still there", any(x["name"] == "My chapter" for x in ns["load_readings"]()), [x["name"] for x in ns["load_readings"]()][:3])
        ns["front_page_words"] = real_words
        # 7. the phone is told to be quiet (hush) during a screen reading
        def slow(prompt, png, timeout=150, on_text=None, model=None):
            for n_ in range(6): on_text("Phone sentence %d is here. " % n_); time.sleep(.5)
            return 0, "", ""
        ns["claude_look"] = slow; ns["phone_speak"] = REAL_PHONE_SPEAK
        class Link:
            def note(s, **w): pass
        ns["PORTAL"].update(inside=True, aloud=True, link=Link()); pv = ns["PHONE_VOICE"]
        while not pv["queue"].empty(): pv["queue"].get_nowait()
        settle(); ui(lambda: box.phone_said("read this", True)); wait(lambda: any("sentence 1" in str(x) for x in list(pv["queue"].queue)), 8)
        pv["turn"] += 1; hushed_at = pv["turn"]   # what the phone's "hush" does
        time.sleep(4)
        later = [x for x in list(pv["queue"].queue) if x[0] == hushed_at and x[2] == "part"]
        check("after the phone's hush, no more of the reading is sent to be spoken", not later, later[:3])
        ns["PORTAL"].update(inside=False, aloud=False, link=None)
        # 8. 'never mind the download' when no download is being watched
        ns["save_watches"]([{"id": "a", "url": "https://x.example/j", "title": "Jobs", "what": "a plumber job", "browser": "task", "plain": True, "seen": [], "told": [], "last": time.time(), "next": time.time() + 3600, "fails": 0, "paused": "", "waiting": []}])
        r = q("never mind the download")
        check("'never mind the download' leaves the page watch alone", len(ns["load_watches"]()) == 1, r)
        # ---- more on the same fixes
        ns["front_page_words"] = lambda: (time.sleep(3), ("A page", "Words of a page that took a while to fetch. " * 20))[1]
        settle(); n = len(box.chat_log); typed("read this"); time.sleep(1); ui(lambda: box.heard("stop")); time.sleep(4)
        check("stop SPOKEN while the page is being fetched: nothing is read", not SAID and not R["on"] and not ns["screen_reading"](), ([s[:40] for _, s in SAID], replies(n)))
        settle(); typed("read this"); time.sleep(1); typed("what is number 3"); time.sleep(4)
        check("a new request while the page is being fetched: nothing is read", not any("fetch" in s for _, s in SAID) and not R["on"], [s[:40] for _, s in SAID])
        big = "A long page of words about rivers and the towns beside them, one sentence after another. " * 4500
        ns["front_page_words"] = lambda: ("A very long page", big[:400000])
        settle(); t0 = time.time(); typed("read this"); wait(lambda: SAID, 8); took = SAID[0][0] - t0 if SAID else 99
        print("   first word after %.2f s on a page of %d letters" % (took, len(big[:400000])), flush=True)
        check("a page of 400,000 letters: speaking within about a second", took < 1.5, took)
        ns["front_page_words"] = real_words
        settle(); ns["claude_look"] = lambda prompt, png, timeout=150, on_text=None, model=None: (on_text("Words on the screen. ") or (0, "Words on the screen.", ""))
        typed("read this"); wait(lambda: SAID, 5); time.sleep(.8); SAID.clear()
        r1, r2 = q("go back a bit"), q("carry on reading")
        check("after a screen reading, go back and carry on say to say read this again", r1 == ns["NO_PLACE"] == r2 and not SAID, (r1, r2))
        ns["save_reading"]({"name": "My chapter", "key": "chap", "parts": ["Chapter part one.", "Chapter part two."], "at": 1})
        r = q("carry on reading my chapter"); wait(lambda: SAID, 6)
        check("  but a saved reading asked for by name still carries on", r.startswith("Carrying on with My chapter") and SAID, (r, SAID))
        settle(); r = q("go back a bit"); check("  and go back works again after it", r.startswith("Going back to"), r)
        # the AI fails at once: not said to be an empty screen
        settle(); ns["claude_look"] = lambda prompt, png, timeout=150, on_text=None, model=None: (1, "", "no")
        typed("read this"); wait(lambda: SAID, 6)
        check("the AI failing outright is said as that", SAID and "couldn't read the screen" in SAID[0][1], SAID)
        for words in ("cancel the watch", "stop watching"):
            ns["save_watches"]([{"id": "a", "url": "https://x.example/j", "title": "Jobs", "what": "a plumber job", "browser": "task", "plain": True, "seen": [], "told": [], "last": time.time(), "next": time.time() + 3600, "fails": 0, "paused": "", "waiting": []}])
            r = q(words); check("'%s' still ends the only page watch" % words, not ns["load_watches"](), r)
        (ns["DATA_DIR"] / "watches.bin").unlink(missing_ok=True); (ns["DATA_DIR"] / "readings.bin").unlink(missing_ok=True)
    except Exception:
        import traceback; check("ran through", False, traceback.format_exc())
    print("%d/%d END" % (sum(ok), len(ok)), flush=True); os._exit(0)
Box = ns["AnswerBox"]; ns["box_ref"] = []; orig = Box.__init__
def init(self, *a, **k): orig(self, *a, **k); ns["box_ref"].append(self)
Box.__init__ = init
threading.Thread(target=drive, daemon=True).start(); ns["main"]()
