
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
        saved = {k: o[k] for k in ("auto_copy", "sound", "pause", "awake", "portal")}
        def rows():
            def go():
                sheet = box.find_sheet if box.find_sheet is not None and box.find_sheet.winfo_exists() else box.settings_rows
                out = []
                for line in sheet.winfo_children():
                    if line.winfo_class() != "Frame" or not line.winfo_children(): continue
                    words = [w for w in line.winfo_children() if w.winfo_class() == "Frame"]
                    if not words: continue
                    labels = [l.cget("text") for l in words[0].winfo_children()]
                    out.append((line, labels))
                return out
            return ui(go)
        names = lambda: [l[1][1] if len(l[1]) > 1 and l[1][0] in box.SETTINGS_PAGES else l[1][0] for l in rows()]
        def titles():
            def go():
                out = []; w = [box.settings]
                while w:
                    x = w.pop()
                    if x.winfo_class() == "Label": out.append(x.cget("text"))
                    w += x.winfo_children()
                return out
            return ui(go)
        def search(text):
            def go(): box.find_var.set(text)
            ui(go); time.sleep(.6)
        box.started = time.time()
        ui(box.open_settings); time.sleep(1)
        normal = names(); check("empty box: the first page as before", normal and normal[0] == "Answers from" and "Search settings" in titles(), normal)
        search("mic"); got = rows(); n = names(); check("mic: only microphone rows, from Voice and elsewhere", "Wake word" in n and "Only listens to you" in n and "Speech model" in n and "Answers from" not in n and "Samsung TV" not in n, n)
        check("each row has its page name", all(l[1][0] in box.SETTINGS_PAGES for l in got), [l[1][:2] for l in got])
        check("title says results", "Search results" in titles())
        for q_, want in (("sign in and password", "Saved sign-ins"), ("sign in", "Add a sign-in"), ("password", "Back up Ace"), ("dark", "Opacity"), ("colour", "Blur behind"), ("hotkey", None), ("shortcut", None), ("start with windows", "Start with Windows"), ("startup", "Start with Windows"), ("talk", "Voice calls"), ("phone", "Phone portal"), ("voice", "Speaking speed")):
            search(q_); n = names(); check("search %r finds %s" % (q_, want or "hotkeys"), (want in n) if want else len(n) >= 3 and "Answers from" not in n, n[:12])
        search("zzzqqq"); check("nothing matches", any("Nothing matches" in t for t in titles()), titles()[:6])
        search("   "); check("only spaces: pages as before", names() == normal, names())
        search("(.*[")  ; check("odd characters do no harm", any("Nothing matches" in t for t in titles()), titles()[:6])
        # clicking in the results
        def control(name):
            for line, labels in rows():
                if name in labels:
                    return [w for w in line.winfo_children() if w.winfo_class() == "Label"][0]
        def press(name):
            def go():
                c = control_w[0]; c.update(); c.event_generate("<Button-1>", x=5, y=5)
            control_w[:] = [control(name)]; ui(go); time.sleep(.7)
        control_w = []
        search("copy"); before = o["auto_copy"]; press("Copy every answer"); check("a switch works in the results", o["auto_copy"] != before and "Copy every answer" in names() and ui(box.find_var.get) == "copy", (before, o["auto_copy"], names()))
        press("Copy every answer"); check("and again", o["auto_copy"] == before)
        search("pause"); before = o["pause"]; press("Waits after you pause"); check("a choice button works in the results", o["pause"] != before, (before, o["pause"]))
        search("awake"); before = o["awake"]; press("Stays awake for jobs"); check("a phone page switch works", o["awake"] != before)
        # every row's control is bound, whichever page it is from
        search("s"); n = names(); total = len(ns["FIND_ROWS"]); check("a wide search lists most rows", len(n) > 50, (len(n), total))
        bound = ui(lambda: [bool([w for w in l.winfo_children() if w.winfo_class() == "Label" and w.bind("<Button-1>")]) for l in box.find_sheet.winfo_children() if l.winfo_class() == "Frame" and l.winfo_children()])
        check("every listed row has its click", all(bound), bound.count(False))
        def scroll_info():
            s = box.find_sheet; return (s.winfo_reqheight(), s.master.winfo_height(), box.find_offset, s.winfo_y())
        a = ui(scroll_info); ui(lambda: [box.find_sheet.winfo_children()[0].event_generate("<MouseWheel>", delta=-120) for _ in range(5)]); time.sleep(.3); b = ui(scroll_info)
        check("the wheel moves a long list", a[0] > a[1] and b[2] > 0 and b[3] == -b[2], (a, b))
        ui(lambda: [box.find_sheet.winfo_children()[0].event_generate("<MouseWheel>", delta=-120) for _ in range(200)]); b = ui(scroll_info); check("it stops at the end", b[2] == b[0] - b[1], b)
        ui(lambda: [box.find_sheet.winfo_children()[0].event_generate("<MouseWheel>", delta=120) for _ in range(200)]); b = ui(scroll_info); check("and at the top", b[2] == 0, b)
        # typing with the keys
        search(""); check("emptied: the first page again", names() == normal)
        def keys(text):
            def go():
                box.find_field.focus_force(); box.root.update()
                for ch in text: box.find_field.event_generate("<Key>", keysym=ch); 
            ui(go); time.sleep(.7)
        keys("tv"); check("typed with the keys", ui(box.find_var.get) == "tv" and "Samsung TV" in names(), (ui(box.find_var.get), names()))
        check("the box keeps the keyboard after the rows are made again", ui(lambda: box.root.focus_get() == box.find_field), ui(lambda: str(box.root.focus_get())))
        ui(lambda: box.find_field.event_generate("<Escape>")); time.sleep(.6); check("Esc empties it", ui(box.find_var.get) == "" and names() == normal)
        search("tv")
        def tab(name):
            def go():
                w = [box.settings]
                while w:
                    x = w.pop()
                    if x.winfo_class() == "Canvas" and any(x.itemcget(i, "text") == name for i in x.find_all() if x.type(i) == "text"):
                        x.update(); x.event_generate("<Button-1>", x=10, y=10); return True
                    w += x.winfo_children()
            ui(go); time.sleep(.6)
        tab("AI"); check("a page tab clears the search, even the one you were on", ui(box.find_var.get) == "" and names() == normal, (ui(box.find_var.get), names()[:3]))
        search("tv"); ui(box.close_settings); time.sleep(.8); check("closing clears it", ui(box.find_var.get) == "")
        # by voice and typed
        r = reply_to("open the microphone setting"); wait(lambda: box.view == "settings", 8); time.sleep(1.2)
        check("typed: settings open with it filled in", r == "Here it is in Settings." and box.view == "settings" and ui(box.find_var.get) == "microphone" and "Wake word" in names() and ui(box.settings.winfo_viewable), (r, box.view, ui(box.find_var.get), names()))
        ui(box.close_settings); time.sleep(.8)
        ui(lambda: box.heard("Ace, show me the voice settings")); wait(lambda: box.view == "settings", 8); time.sleep(1.2); check("spoken: voice settings", box.view == "settings" and ui(box.find_var.get) == "voice" and "Speaking speed" in names(), (box.view, ui(box.find_var.get)))
        ui(box.close_settings); time.sleep(.8)
        r = q("open settings for the phone"); time.sleep(1.5); check("settings for the phone", r and "Phone portal" in names(), (r, names()))
        ui(box.close_settings); time.sleep(.5)
        for t in ("open the bluetooth settings", "open windows sound settings", "open the display settings", "show me the settings for chrome", "open the unicorn settings", "open settings", "what are the best camera settings", "open the sound settings"):
            r = ns["find_command"](ns["say_plain"](t)); check("left alone: " + t, r is None, r)
        o.update(saved); ns["save_settings"]()
    except Exception:
        import traceback; check("ran through", False, traceback.format_exc())
    print("%d/%d END" % (sum(ok), len(ok)), flush=True); os._exit(0)
Box = ns["AnswerBox"]; ns["box_ref"] = []; orig = Box.__init__
def init(self, *a, **k): orig(self, *a, **k); ns["box_ref"].append(self)
Box.__init__ = init
threading.Thread(target=drive, daemon=True).start(); ns["main"]()
