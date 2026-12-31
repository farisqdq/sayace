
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
PHONE = []; ns["phone_speak"] = lambda text, kind="whole", turn=None: PHONE.append((time.time(), text, kind))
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

LOOK = {"pieces": [], "gap": .3, "cut_at": None, "asked": 0, "finished": 0, "code": 0}
def fake_look(prompt, png, timeout=150, on_text=None, model=None):
    LOOK["asked"] += 1; said = ""
    for piece in LOOK["pieces"]:
        time.sleep(LOOK["gap"])
        if getattr(threading.current_thread(), "read_cut", lambda: False)(): LOOK["cut_at"] = len(said); return 1, "", "stopped"
        said += piece
        if on_text: on_text(piece)
    LOOK["finished"] = time.time(); return LOOK["code"], said, ""
real_look = ns["claude_look"]; ns["claude_look"] = fake_look; ns["add_usage"] = lambda *a, **k: None
SENT = ["The first line of the screen is here. ", "Then a second sentence follows it. ", "A third one is written after that. "] + ["Sentence number %d carries on with a long document about gardens and the plants that live in them. " % n for n in range(4, 16)] + ["And this is the very last one."]
FULL = "".join(SENT).strip()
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
        R = ns["READING"]; q = ns["quick_command"]
        replies = lambda n=0: [i.get("text", "") for i in box.chat_log[n:] if i["kind"] == "reply"]
        def settle():
            ns["reading_hush"](); time.sleep(.4); SAID.clear(); PHONE.clear(); R["hushed"] = 0.0
        # ---- the page's own words
        ns["front_title"] = lambda: "Bridge to be rebuilt - Google Chrome"
        for k, how in enumerate(("typed", "spoken", "it")):
            settle(); ns["SPOKE"]["at"] = 0; n = len(box.chat_log); t0 = time.time()
            if how == "typed": typed("read this")
            elif how == "spoken": ui(lambda: box.heard("read this page"))
            else: typed("read it to me")
            good = wait(lambda: SAID, 6); first = SAID[0] if SAID else (0, "")
            print("   first word after %.2f s (%s)" % (first[0] - t0, how), flush=True)
            check("page, %s: speaking within about a second" % how, good and first[0] - t0 < 1.0, first[0] - t0)
            check("page, %s: the title first, then a short part" % how, first[1].startswith("Bridge to be rebuilt.") and len(first[1].split()) <= 45, first[1])
        time.sleep(1); check("page: only one thing said at the start, no 'Reading ...' line", not any("Say stop" in s for _, s in SAID), [s[:40] for _, s in SAID])
        check("page: the AI was not asked", LOOK["asked"] == 0)
        TALK["secs"] = .2; settle(); typed("read this article"); wait(lambda: any("end of Bridge" in s for _, s in SAID), 30)
        parts = [s for _, s in SAID if "end of" not in s]; joined = " ".join(" ".join(parts).split())
        check("page: every sentence, in order, to the end, well past 900 characters", all("Sentence %d of part %d " % (s, p) in joined for p in range(5) for s in range(9)) and len(joined) > 3000 and joined.index("part 0") < joined.index("part 4"), (len(joined), parts[:2]))
        check("page: later parts are the usual size", len(parts) > 2 and max(len(p.split()) for p in parts[1:]) > 90, [len(p.split()) for p in parts])
        TALK["secs"] = 2; settle(); typed("read this"); wait(lambda: SAID, 5); time.sleep(.3); typed("stop"); time.sleep(3)
        check("page: stop stops it", not R["on"] and len(SAID) == 1 and any("Stopped at part 1" in r for r in replies()[-3:]), (len(SAID), replies()[-3:]))
        SAID.clear(); typed("carry on reading"); check("page: carry on reading goes on", wait(lambda: any("Sentence" in s for _, s in SAID), 8), SAID[:3])
        # quiet time and a call with the voice off: shown, not said
        settle(); o["quiet_until"] = time.time() + 300; r = q("read this"); time.sleep(.8); check("page, quiet time: the words are given, nothing said", r.startswith("Bridge to be rebuilt.\n") and "part 4" in r and not SAID and not R["on"], (r[:60], SAID)); o["quiet_until"] = 0
        # the phone
        settle(); ns["PORTAL"].update(inside=True, aloud=True); told = []
        class Link:
            def note(s, **w): told.append(w)
        ns["PORTAL"]["link"] = Link(); n = len(box.chat_log); ui(lambda: box.phone_said("read this", True))
        wait(lambda: any("part 4" in str(p) for p in PHONE), 8); time.sleep(1)
        check("page, from the phone: said on the phone, not in the room", any("part 4" in p[1] for p in PHONE) and not SAID and not R["on"], (len(PHONE), [s[:30] for _, s in SAID]))
        ns["PORTAL"].update(inside=False, aloud=False, link=None)
        # fewer than 200 letters in the article: all the page's words, as before
        settle(); PAGE.update(text="Short.", whole="These are all the words of the whole page, taken as before. " * 3); typed("read this"); wait(lambda: SAID, 5)
        check("page: falls back to all the words of the page", SAID and "as before" in SAID[0][1], SAID[:1]); PAGE.update(text=ARTICLE, whole="")
        # ---- not the browser: the file, else the screen
        settle(); ns["front_title"] = lambda: "essay.pdf - Acrobat Reader"; ns["ATTACHED"].update(name="My Essay.txt", text="Plants make food from light in their leaves. " * 30)
        t0 = time.time(); typed("read this"); wait(lambda: SAID, 5); check("no page in front, a file open: the file is read, no AI", SAID and SAID[0][1].startswith("My Essay.") and LOOK["asked"] == 0, SAID[:1])
        print("   first word after %.2f s (file)" % (SAID[0][0] - t0), flush=True)
        settle(); ns["ATTACHED"].update(name="", text="")
        # ---- the screen: said as it is written
        TALK["secs"] = .3; LOOK.update(pieces=SENT, gap=.25, finished=0, cut_at=None); n = len(box.chat_log); t0 = time.time(); typed("read this")
        wait(lambda: SAID, 8); print("   first word after %.2f s (screen; the stand-in AI takes 0.25 s for a sentence)" % (SAID[0][0] - t0), flush=True)
        check("screen: the first sentence is said while the rest is being written", SAID and SAID[0][1] == SENT[0].strip() and not LOOK["finished"], SAID[:1])
        wait(lambda: any(s == ns["READ_MORE"] for _, s in SAID), 40); time.sleep(1)
        spoken = " ".join(s for _, s in SAID if s != ns["READ_MORE"])
        check("screen: all of it, in order, once, no cut at 900", spoken.split() == FULL.split() and len(spoken) > 1200, (len(spoken), len(FULL), [s[:30] for _, s in SAID]))
        check("screen: ends with the line about scrolling", SAID[-1][1] == ns["READ_MORE"])
        got = replies(n); check("screen: the words are in the chat, once", sum("very last one" in r for r in got) == 1 and sum("first line of the screen" in r for r in got) == 1 and got[-1].endswith(ns["READ_MORE"]), got)
        check("screen: it says it is over", not R["on"] and not ns["screen_reading"]())
        settle(); LOOK.update(pieces=["One short note on the screen."], gap=.1); typed("read this"); wait(lambda: SAID, 5); time.sleep(1.5)
        check("screen, a short one: no line about scrolling", [s for _, s in SAID] == ["One short note on the screen."], SAID)
        settle(); LOOK.update(pieces=["NONE"]); typed("read this"); wait(lambda: SAID, 5); check("screen with nothing to read", SAID and SAID[0][1] == "I could not find anything to read on the screen.", SAID)
        def long_one(): settle(); LOOK.update(pieces=SENT, gap=.5, cut_at=None, finished=0); TALK["secs"] = 1.0; typed("read this"); wait(lambda: SAID, 8); time.sleep(.3)
        def stopped(name):
            t = time.time(); cut = wait(lambda: LOOK["cut_at"] is not None, 4); n = len(SAID); time.sleep(2)
            check(name, cut and len(SAID) == n and not ns["screen_reading"]() and not LOOK["finished"], (cut, n, len(SAID), LOOK["finished"]))
        long_one(); typed("stop"); stopped("screen: typed stop ends the voice and the AI call")
        check("  and says so plainly", any(r == "Stopped reading." for r in replies()[-3:]), replies()[-3:])
        long_one(); ui(lambda: box.heard("stop")); stopped("screen: spoken stop")
        long_one(); typed("what is number 7"); stopped("screen: a new typed request ends it")
        long_one(); ui(lambda: box.heard("what is number 8")); stopped("screen: a new spoken request ends it")
        ns["ask_any"] = lambda png: (time.sleep(.3), ns["busy"].clear())
        long_one(); ui(lambda: box.handle("ask", None)); stopped("screen: the answer hotkey ends it"); wait(lambda: not ns["busy"].is_set(), 5); box.waiting = False
        long_one(); ns["speaking"].kill(); stopped("screen: the voice cut off (Esc while it talks) ends it")
        settle(); LOOK.update(pieces=SENT, gap=2.0, cut_at=None, finished=0); typed("read this"); time.sleep(.6)
        keys = ns["user32"].GetAsyncKeyState
        def esc():
            for down in (0x8000, 0, 0x8000): ns["user32"].GetAsyncKeyState = lambda k, d=down: d; box.watch_escape()
            ns["user32"].GetAsyncKeyState = keys
        ui(esc); stopped("screen: Esc twice while the AI is still writing its first sentence")
        settle(); o["quiet_until"] = time.time() + 300; LOOK.update(pieces=SENT[:3], gap=.1); n = len(box.chat_log); typed("read this")
        check("screen, quiet time: shown, not said", wait(lambda: any("third one" in r for r in replies(n)), 8) and not SAID, (replies(n), SAID)); o["quiet_until"] = 0
        # in a call
        ui(box.start_call); time.sleep(.5); call = ns["CALL"]["id"]; settle(); TALK["secs"] = .3; LOOK.update(pieces=SENT[:3], gap=.2)
        ui(lambda: box.call_said(call, "read this")); check("screen, in a call: said", wait(lambda: any("third one" in s for _, s in SAID), 8), SAID)
        settle(); ui(lambda: box.call_press("quiet")); n = len(box.chat_log); ui(lambda: box.call_said(call, "read this"))
        check("screen, call with the voice off: shown only", wait(lambda: any("third one" in r for r in replies(n)), 8) and not SAID, (replies(n), SAID))
        ui(box.end_call); time.sleep(.5)
        # the phone, the screen
        settle(); ns["PORTAL"].update(inside=True, aloud=True, link=Link()); told.clear(); LOOK.update(pieces=SENT[:3], gap=.2); ui(lambda: box.phone_said("read this", True))
        wait(lambda: any(p[2] == "end" for p in PHONE), 8); said = [p[1] for p in PHONE if p[2] == "part"]
        check("screen, from the phone: sentence by sentence on the phone, none in the room", " ".join(said).split() == "".join(SENT[:3]).split() and len(said) >= 2 and not SAID, (PHONE, SAID))
        check("  and the phone gets the words once as text", wait(lambda: sum("third one" in str(w.get("text")) for w in told if w.get("t") == "say") == 1, 4), told)
        ns["PORTAL"].update(inside=False, aloud=False, link=None)
        # a follow-up is not listened for before the reading is heard
        settle(); o["follow_up"] = True; heard_at = []; real_listen = box.start_listening; box.start_listening = lambda **k: heard_at.append((time.time(), k))
        ns["ATTACHED"].update(name="", text=""); LOOK.update(pieces=SENT[:2], gap=3.0); TALK["secs"] = .8; ui(lambda: box.heard("read this")); wait(lambda: heard_at and SAID, 15)
        check("screen, spoken: no listening before the first word, then one that can be talked over", SAID and heard_at and heard_at[0][0] >= SAID[0][0] and heard_at[0][1].get("over"), (SAID, heard_at))
        box.start_listening = real_listen; o["follow_up"] = False
        # the user's own browser, joined by the extension
        settle(); ns["front_title"] = lambda: "Bridge to be rebuilt - Google Chrome"; ns["ATTACHED"].update(name="", text=""); gone = []; real_ext = ns["ExtensionBrowser"], ns["let_go"]
        ns["ExtensionBrowser"] = Device; ns["let_go"] = lambda d: gone.append(d); ns["extension_link"]["socket"] = object()
        got = ns["front_browser"](); check("own browser in front: its page is used", got and got[1] == "own" and not gone, got)
        ns["front_title"] = lambda: "Another page - Google Chrome"; PAGE["on"] = False; got = ns["front_browser"](); check("  another tab in front: not used, and let go", got is None and len(gone) == 1, (got, gone))
        ns["front_title"] = lambda: "Bridge to be rebuilt - Notepad"; check("  not a browser in front: nothing is attached", ns["front_browser"]() is None and len(gone) == 1)
        ns["ExtensionBrowser"], ns["let_go"] = real_ext; ns["extension_link"]["socket"] = None; PAGE["on"] = True
        # the plan has run out
        settle(); ns["limited"] = lambda: True; key = ns["api_key"]; ns["api_key"] = ""; n = LOOK["asked"]; r = q("read this"); check("plan used up and no Gemini key: says so, asks nothing", r == ns["limit_line"]() and LOOK["asked"] == n, r); ns["limited"] = lambda: False; ns["api_key"] = key
        # ---- the real claude_look and ClaudeWarm, with a stand-in process: the call is really ended
        settle(); ns["claude_look"] = real_look; ns["claude_warm_ok"] = lambda: True; o["claude_model"] = "sonnet"; killed = []
        class Proc:
            def __init__(s, gap):
                s.gap = gap; s.dead = False; s.stdin = s
                def lines():
                    for n in range(200):
                        time.sleep(s.gap)
                        if s.dead: return
                        yield json.dumps({"type": "stream_event", "event": {"delta": {"type": "text_delta", "text": "Sentence %d is here. " % n}}}) + "\n"
                s.stdout = lines()
            def write(s, *a): pass
            def close(s): pass
            def kill(s): s.dead = True; killed.append(time.time())
            def poll(s): return None
        for gap, name in ((.02, "while it writes without a pause"), (1.5, "while it is thinking")):
            settle(); killed.clear(); ns["claude_warm"].take = lambda model, g=gap: Proc(g); typed("read this"); wait(lambda: SAID, 8); time.sleep(.3); t = time.time(); typed("stop")
            check("real AI call, stop %s: the process is ended within a second" % name, wait(lambda: killed, 4) and killed[0] - t < 1.2, (killed, t))
        # ---- words that only look like it
        for words in ("read this email and write a reply to it", "read my mind", "can you read this and tell me if it is rude", "read this to the kids tonight",
                      "read the room", "read it and weep", "how do i read this page aloud", "read this article about cats and summarise it"):
            check("left alone: " + words, not ns["EXTRA_WORDS"].match(ns["say_plain"](words)) , words)
        check("selection words are as they were", ns["selection_kind"]("explain this") == "read" and ns["selection_kind"]("read this") is None)
    except Exception:
        import traceback; check("ran through", False, traceback.format_exc())
    print("%d/%d END" % (sum(ok), len(ok)), flush=True); os._exit(0)
Box = ns["AnswerBox"]; ns["box_ref"] = []; orig = Box.__init__
def init(self, *a, **k): orig(self, *a, **k); ns["box_ref"].append(self)
Box.__init__ = init
threading.Thread(target=drive, daemon=True).start(); ns["main"]()
