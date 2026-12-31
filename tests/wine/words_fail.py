
import os, time, threading, json, re
ns = {"__name__": "sa"}; exec(compile(open(os.environ.get("APP", r"Z:\home\user\sayace\screen_answer.pyw"), encoding="utf-8").read(), "screen_answer", "exec"), ns)
for n in ("extension_server", "launcher_watch"): ns[n] = lambda *a: None
ns["wake_watch"] = lambda *a: None
ns["wake_loop"] = lambda *a, **k: None; ns["get_speech"] = lambda: None; ns["internet_up"] = lambda: True; ns["tv_hush"] = lambda *a: None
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


FAIL = {"move": None}; whole = []; MOVE = {"ask_at": 0, "wait": .4, "started": 0}; jobs = []; asks = []; ANS = {"boom": False}
def fake_move(client, config, png, ask):
    MOVE["started"] += 1; end = time.time() + MOVE["wait"]
    while time.time() < end: time.sleep(.02)
    job = re.search(r"Job: (.*)", ask)[1]; jobs.append(job); whole.append(ask)
    if FAIL["move"]: raise FAIL["move"]
    if "question" in job and "The user answered" not in ask and MOVE["started"] == MOVE["ask_at"]: return {"action": "ask", "note": "Which file do you mean?", "text": "Which file do you mean?"}, "claude"
    return {"action": "done", "note": "Did " + job}, "claude"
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
def drive():
    try:
        time.sleep(1.5); box = ns["box_ref"][0]; root = box.root; steady(box); o = ns["options"]; o.update(voice_reply=False, calls=True, wake=False, safe=False, follow_up=False, quiet_until=0, my_voice=False, local_model=""); busy = ns["busy"]
        def ui(f):
            done = threading.Event(); out = []
            def go():
                try: out.append(f())
                finally: done.set()
            root.after(0, go); done.wait(15); return out[0] if out else None
        def wait(f, sec=12):
            e = time.time() + sec
            while time.time() < e and not f(): time.sleep(.01)
            return f()
        def typed(t):
            def go(): box.open_chat(); box.chat_entry.delete(0, "end"); box.chat_entry.insert(0, t); box.chat_send()
            ui(go)
        import subprocess, urllib.error
        o["calls"] = False
        real = {n: ns[n] for n in ("hot_look", "find_claude", "record_voice", "run_claude")}
        TYPED = re.compile(r"[A-Za-z]+(Error|Exception|Expired)\b|Traceback|errno|winerror", re.I)
        shown = []
        def answer(): return ui(lambda: box.text.get("1.0", "end")).strip()
        def hud(): return ui(lambda: box.hud_words if box.hud else "") or ""
        def reply(): return ([i["text"] for i in box.chat_log if i["kind"] == "reply"] or [""])[-1]
        def says(name, got, want):
            ok_ = wait(lambda: want in got(), 6); text = got(); shown.append(text)
            print("   [%s] %r" % (name, text[:260]), flush=True)
            check(name, ok_ and not TYPED.search(text), text)
        def clear():
            wait(lambda: not busy.is_set() and not ns["auto_running"], 8)
            ui(lambda: (box.voice_hud(), box.set_text("", "dim")))
        def key(): clear(); ui(box.start_ask)
        def look(x):
            def f(*a, **k):
                if isinstance(x, BaseException): raise x
                return x
            return f
        ns["provider"] = "claude"; box.hide_chat and ui(box.hide_chat)
        ns["grab_screen"] = lambda *a, **k: None; ns["small_jpeg"] = lambda shot: ns["blank_png"]()
        ns["hot_look"] = look((1, "", "Invalid API key \u00b7 Please run /login")); key(); says("hotkey: not signed in", answer, "Claude isn't signed in. Open Settings, AI")
        ns["hot_look"] = look(ConnectionError("getaddrinfo failed")); key(); says("hotkey: no internet", answer, "I can't reach the internet. Check")
        ns["hot_look"] = look(subprocess.TimeoutExpired("claude", 150)); key(); says("hotkey: too slow", answer, "Claude took too long")
        ns["find_claude"] = lambda *a, **k: None; ns["hot_look"] = real["hot_look"]; key(); says("hotkey: Claude Code not installed", answer, "Claude Code is not installed on this PC. Open Settings")
        ns["find_claude"] = real["find_claude"]
        ns["LIMIT"].update(until=time.time() + 3600, check=time.time() + 3600, told=0.0); ns["hot_look"] = look((1, "", "x")); key(); says("hotkey: plan used up", answer, "Your Claude plan has run out")
        ns["LIMIT"].update(until=0.0, check=0.0, told=0.0)
        def job(name, problem, want):
            clear(); FAIL["move"] = problem; typed("open the report " + name); says(name, reply, want); FAIL["move"] = None; wait(lambda: not ns["auto_running"], 8)
            check(name + ": still starts with Stopped", reply().startswith("Stopped"), reply())
        job("job: browser add-on gone", RuntimeError("the browser extension lost its connection"), "The browser add-on disconnected.")
        job("job: full drive", OSError(28, "No space left on device"), "Your drive is full.")
        job("job: file open elsewhere", PermissionError(13, "Permission denied"), "open in another program")
        job("job: no internet", urllib.error.URLError("unreachable"), "I can't reach the internet.")
        job("job: unknown fault", KeyError("zzz"), "I couldn't finish that job.")
        ui(box.hide_chat); clear()
        # the real recorder: there is no microphone here
        ns["speech_ready"] = lambda: False
        ns["record_voice"] = look(RuntimeError("No microphone could be opened. " + ns["MIC_HELP"])); ui(box.start_listening); says("Talk: no microphone", hud, "No microphone could be opened.")
        wait(lambda: not box.listening, 8)
        ns["record_voice"] = lambda *a, **k: None; clear(); ui(box.start_listening); says("Talk: heard nothing", hud, "I didn't hear anything.")
        wait(lambda: not box.listening, 8)
        ns["speech_state"]["note"] = "getting the voice files, 40%"; ns["record_voice"] = look(ValueError("boom")); clear(); ui(box.start_listening); says("Talk: speech files still downloading", hud, "still downloading (40%)")
        wait(lambda: not box.listening, 8); ns["speech_state"]["note"] = ""; ns["record_voice"] = real["record_voice"]
        # the TV, really not there
        clear(); o["tv"] = {"ip": "127.0.0.1", "name": "TV"}; typed("turn the tv up"); says("chat: TV not answering", reply, "The TV did not answer. Check")
        ui(lambda: box.find_tv()); ns_tv = ns["tv_find"]
        ns["tv_find"] = look(KeyError("x")); clear(); ui(box.find_tv); says("Settings: finding the TV failed", answer, "I couldn't reach your TV.")
        # a picked file that is open elsewhere
        ns["filedialog"].askopenfilename = lambda *a, **k: "C:\\x\\report.docx"; ns["file_words"] = look(PermissionError(13, "denied"))
        ui(box.open_chat); ui(box.pick_file); says("chat: picked file is locked", reply, "open in another program")
        ui(box.hide_chat)
        # keys and buttons while busy
        for name, what in (("co-work hotkey while busy", box.start_auto), ("show-me hotkey while busy", box.open_quick), ("follow-up while busy", lambda: box.follow_up("more")),
                           ("Create while busy", lambda: box.start_slides("x")), ("rebind while busy", box.begin_rebind), ("new chat while busy", box.new_chat)):
            clear(); busy.set(); ui(what); says(name, hud, "I'm still on the last one."); busy.clear()
        # screenshot and Create
        ns["grab_screen"] = look(OSError("grab failed")); key(); says("hotkey: screen cannot be captured", answer, "I couldn't take a picture of your screen.")
        ns["grab_screen"] = lambda *a, **k: None
        ns["produce_file"] = look(OSError(28, "No space left on device")); clear(); ui(lambda: box.start_slides("slides about cats")); says("Create: full drive", answer, "Your drive is full.")
        ns["capture_png"] = look(OSError("locked")); clear(); ui(lambda: box.start_guide("how do I print")); says("show me: cannot look", lambda: ui(lambda: str(box.guide["steps"]) if getattr(box, "guide", None) else ""), "I couldn't look at your screen.")
        ui(box.stop_guide); ns["capture_png"] = lambda *a, **k: (ns["blank_png"](), None)
        # typing the answer, dictation
        ns["user32"].SetForegroundWindow; ns["type_text"] = look(OSError("blocked")); clear()
        threading.Thread(target=ns["dictate_out"], args=("hello", None), daemon=True).start(); says("dictation could not type", hud, "I couldn't type that.")
        # Settings: test Claude
        ns["run_claude"] = look((1, "", "API Error: 529 overloaded_error")); clear(); busy.set(); threading.Thread(target=ns["test_claude"], daemon=True).start(); says("Settings Test: Claude busy", answer, "very busy right now")
        ns["run_claude"] = look(KeyError("q")); clear(); busy.set(); threading.Thread(target=ns["test_claude"], daemon=True).start(); says("Settings Test: the test itself failed", answer, "I couldn't test Claude.")
        ns["run_claude"] = real["run_claude"]
        # the phone
        notes = []; ns["portal_tell"] = lambda **k: notes.append(k.get("text", "")); last = lambda: (notes or [""])[-1]
        ns["speech_ready"] = lambda: True; ns["ear_words"] = look(ValueError("x")); ns["hear_here"] = look(ValueError("x"))
        threading.Thread(target=ns["phone_words"], args=(b"\0\0" * 8000,), daemon=True).start(); says("phone: speech not made out", last, "Your PC couldn't make that out.")
        ns["speech_ready"] = lambda: False; ns["speech_state"]["note"] = "getting the voice files, 12%"
        threading.Thread(target=ns["phone_words"], args=(b"\0\0" * 8000,), daemon=True).start(); says("phone: voice files still coming", last, "still downloading (12%)")
        ui(lambda: box.phone_answered(True)); says("phone: late Allow", last, "That question is already closed.")
        # backup, rundown, the window's own handler
        ns["backup_run"] = look(RuntimeError("disk")); clear(); ui(box.hide_chat); threading.Thread(target=ns["backup_worker"], args=({},), daemon=True).start(); says("backup failed", hud, "The backup stopped part way.")
        ns["rundown"] = look(KeyError("x")); clear(); threading.Thread(target=ns["rundown_worker"], daemon=True).start(); says("rundown failed", hud, "I couldn't put your rundown together.")
        clear(); old = box.open_quick; box.open_quick = look(KeyError("x")); ns["events"].put(("guide", None)); says("a hotkey that broke", answer, "Something went wrong. Try again"); box.open_quick = old
        clear(); ui(lambda: root.after(0, look(PermissionError(13, "x")))); says("a button that hit a locked file", hud, "open in another program")
        log = open(str(ns["ERROR_LOG"]), encoding="utf-8").read()
        check("the technical words went to error.log", "KeyError" in log and "PermissionError" in log)
        long = [t for t in shown if len([p for p in re.split(r"(?<=[.!?])\s+", t.split("\n")[-1].strip()) if p]) > 2]
        check("no message is more than two sentences", not long, long)
    except Exception:
        import traceback; check("ran through", False, traceback.format_exc())
    print("%d/%d END" % (sum(ok), len(ok)), flush=True); os._exit(0)
Box = ns["AnswerBox"]; ns["box_ref"] = []; orig = Box.__init__
def init(self, *a, **k): orig(self, *a, **k); ns["box_ref"].append(self)
Box.__init__ = init
threading.Thread(target=drive, daemon=True).start(); ns["main"]()
