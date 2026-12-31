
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
        time.sleep(1.5); box = ns["box_ref"][0]; root = box.root; o = ns["options"]; o.update(voice_reply=False, calls=True, wake=False, safe=False, follow_up=False, quiet_until=0, my_voice=False, local_model=""); busy = ns["busy"]
        def ui(f):
            done = threading.Event(); out = []
            def go():
                try: out.append(f())
                except Exception as e:
                    import traceback; traceback.print_exc(); out.append("EXC %r" % e)
                finally: done.set()
            root.after(0, go); done.wait(15); return out[0] if out else None
        def wait(f, sec=12):
            e = time.time() + sec
            while time.time() < e and not f(): time.sleep(.01)
            return f()
        from PIL import ImageGrab
        SHOTS = "Z:\\tmp\\"
        CALL, EAR = ns["CALL"], ns["EAR"]
        def pill(): return ui(lambda: box.grip.cget("text") if box.grip.winfo_manager() else "")
        def label(): return ui(lambda: (box.hud_state.cget("text"), box.hud_label.cget("text")) if box.hud else None)
        def state(): return ui(lambda: ns["ace_state"](box)[0])
        import wave
        from pathlib import Path
        from ctypes import wintypes
        def wav(*a, **k):
            path = Path(ns["DATA_DIR"]) / "g_talk.wav"
            path.parent.mkdir(parents=True, exist_ok=True)
            with wave.open(str(path), "wb") as w:
                w.setnchannels(1); w.setsampwidth(2); w.setframerate(16000); w.writeframes(b"\x10\x10" * 16000)
            return path
        def until_stop(*a, **k):
            e = time.time() + 8
            while time.time() < e and not ns["voice_stop"].is_set(): time.sleep(.02)
            return wav()
        def hud(): return ui(lambda: box.hud_label.cget("text") if box.hud else None)
        def two(text): return len(re.findall(r"[.?!](?:\s|$)", text or "")) <= 2
        ns["voice_open"] = lambda *a: None; CALL, EAR = ns["CALL"], ns["EAR"]; o["calls"] = False
        real32 = ns["user32"]; held = {0x4A: False, 0x1B: False}
        class U:
            def __getattr__(s, n): return getattr(real32, n)
            def GetAsyncKeyState(s, vk): return (0x8000 if held[vk] else 0) if vk in held else real32.GetAsyncKeyState(vk)
        ns["user32"] = U()
        told, clicked = [], []
        ns["portal_tell"] = lambda **k: told.append(k)
        ns["point_work"] = lambda *a: clicked.append(a)
        P = ns["PORTAL"]
        # 1. Allow on a tapped button, from the phone
        def allow(age, job=False, yes=True):
            told.clear(); clicked.clear(); ns["auto_running"] = job
            P["ask"] = {"at": time.time() - age, "point": (10, 10), "name": 'button "Delete"'}
            ui(lambda: box.phone_answered(yes)); time.sleep(.4); ns["auto_running"] = False
            return [t["text"] for t in told if t.get("t") == "note"]
        said = allow(0); check("Allow in time: clicked once, no note", len(clicked) == 1 and not said, (clicked, said))
        said = allow(90); check("late Allow: not clicked, told it was too long ago", not clicked and "too long ago" in str(said), (clicked, said))
        said = allow(0, job=True)
        check("Allow during a job: not clicked, told a job is running", not clicked and "A job is running" in str(said) and two(said[0]), (clicked, said))
        said = allow(0, yes=False); check("Don't: nothing clicked, nothing said", not clicked and not said, (clicked, said))
        # 2. the Talk key held down (the real hold_watcher)
        ns["record_voice"] = until_stop
        def slow_hear(p): time.sleep(1.2); return ""
        ns["hear"] = slow_hear; ns["speech_ready"] = lambda: True
        ui(box.hide_chat); ui(lambda: box.collapse()); held[0x4A] = True
        ui(lambda: box.start_listening()); time.sleep(1.2)
        s, p, l = state(), pill(), label()
        check("held Talk key, recording: state, pill and label say Listening", s == p == "Listening" and l and l[0] == "Listening" and "let go" in l[1], (s, p, l))
        def grab():
            root.update()
            ImageGrab.grab((340, 0, 940, 130)).resize((1200, 260)).save(SHOTS + "shot_held.png")
        ui(grab)
        held[0x4A] = False
        check("let go: Thinking while the words are made out", wait(lambda: state() == "Thinking" and pill() == "Thinking", 1.5), (state(), pill()))
        # 5. nothing made out: a release, a second press, then the two ways of calling it off
        wait(lambda: not box.listening, 20); time.sleep(.4)
        check("held, let go, nothing made out: says so", "didn't hear anything" in str(hud()), hud())
        ui(lambda: box.voice_hud()); ns["hear"] = lambda p: ""
        ui(lambda: box.start_listening()); time.sleep(.8); ui(lambda: box.start_listening()); wait(lambda: not box.listening, 20); time.sleep(.4)
        check("Talk pressed again, nothing made out: says so", "didn't hear anything" in str(hud()), hud())
        ui(lambda: box.voice_hud())
        ui(lambda: box.start_listening()); time.sleep(.8)
        for down in (True, False, True, False): held[0x1B] = down; time.sleep(.2)
        wait(lambda: not box.listening, 20); time.sleep(.4)
        check("Esc twice: called off without a message", not box.listening and hud() is None, (box.listening, hud()))
        ui(lambda: box.start_listening()); time.sleep(.8); EAR["running"] = True
        ui(box.start_call); time.sleep(1.0)
        check("a call opening: the single listen gives way without a message", ui(lambda: box.call_note) in ("", None), ui(lambda: box.call_note))
        ui(box.end_call); time.sleep(1.5); ui(lambda: box.voice_hud())
        # 6. voice files still downloading
        ns["speech_ready"] = lambda: False; ns["speech_state"]["note"] = "getting the voice files, 40%"; ns["api_key"] = ""
        def released(*a, **k): time.sleep(.3); ns["voice_stop"].set(); return wav()
        ns["record_voice"] = released
        def once():
            ui(lambda: box.voice_hud()); got = []; real = box.voice_hud
            box.voice_hud = lambda words=None: (got.append(words), real(words))[1]  # (an older timer can clear the label early)
            ui(lambda: box.start_listening()); wait(lambda: not box.listening, 30); time.sleep(.4); del box.voice_hud
            return ([w for w in got if w and w not in ("Listening...", "Got it...")] or [None])[-1]
        said = once(); check("downloading at 40%: says so, in two sentences", said and "40%" in said and "download" in said and two(said), said)
        ns["api_key"] = "dummy"; o["ears"] = "gemini"
        said = once(); check("Gemini ears: the download is not blamed", said and "download" not in said, said)
        o["ears"] = "auto"; ns["api_key"] = ""; ns["speech_ready"] = lambda: True
        said = once(); check("files here: the microphone message", said and "mic isn't muted" in said, said)
        ui(lambda: box.voice_hud()); ns["user32"] = real32
        # 3. a Submit left unpressed
        def finish():
            box.cursor_home = wintypes.POINT(5, 5); box.finish_auto([("q", "a")], "Left ready for you to submit.", (100, 100))
        def waiting(style):
            ui(finish); time.sleep(.6)
            check(style + ": Submit button on screen: Needs you", state() == "Needs you", (state(), pill()))
            ns["record_voice"] = until_stop
            ui(lambda: box.start_listening()); time.sleep(.6)
            check(style + ": talking to it then still shows Listening", state() == "Listening", state())
            ns["voice_cancel"].set(); ns["voice_stop"].set(); time.sleep(.8); ui(lambda: box.voice_hud())
            ui(box.hide); time.sleep(.8)
            check(style + ": box put away: no longer Needs you", state() == "" and box.pending_submit == (100, 100), (state(), pill()))
        waiting("notch"); check("notch: the pill is quiet", pill() == "", pill())
        ui(box.start_call); time.sleep(.4)
        class Voice:
            def poll(s): return None
            def kill(s): pass
        ns["speaking"] = Voice(); time.sleep(.4)
        c = ui(lambda: box.call_state.cget("text"))
        check("unpressed Submit: the call window says Talking while Ace talks", c == "Talking", c)
        ns["speaking"] = None; ui(box.end_call); time.sleep(1.0)
        ui(lambda: box.new_chat()); ui(lambda: box.open_chat()); time.sleep(.5)
        check("unpressed Submit: not Needs you after New chat", state() != "Needs you", state())
        ui(box.hide_chat); ui(lambda: setattr(box, "pending_submit", None))
        # 4. box style: the co-work line and its stop key
        def small(): return ui(lambda: box.status_label.cget("text") if box.status.winfo_viewable() else "")
        def over(sec):
            seen = []
            for _ in range(int(sec * 10)): time.sleep(.1); seen.append(small())
            return sorted(set(seen))
        ui(lambda: box.handle("toggle_notch", None)); time.sleep(1.0); ui(box.hide); ui(box.hide_chat); time.sleep(.5)
        waiting("box")
        ui(lambda: setattr(box, "pending_submit", None)); ui(box.hide_ask)
        ns["provider"] = "gemini"; ns["api_key"] = "dummy"; ns["port_open"] = lambda *a: False
        def run_auto(rect):
            ns["events"].put(("auto_status", "Ace: answering question 3 of 10")); time.sleep(3)
            ns["busy"].clear(); ns["events"].put(("auto_done", ([], "note", None)))
        ns["run_auto"] = run_auto
        ui(box.start_auto); time.sleep(.5); seen = over(2)
        check("box style: the run's progress line and stop key stay up", len(seen) == 1 and seen[0].startswith("Ace: answering question 3") and "stops" in seen[0], seen)
        time.sleep(1.5); ui(box.hide); time.sleep(.6)
        check("box style: after the run the small window is gone", small() == "", small())
        ns["type_out"] = lambda window, text: (time.sleep(2.5), ns["busy"].clear(), ns["events"].put(("typed", "Typed.")))
        ui(lambda: (setattr(box, "write_into", 1), box.answer_finished("claude"))); time.sleep(.4); seen = over(1.2)
        check("box style: the typing line stays up", len(seen) == 1 and seen[0].startswith("Ace: typing"), seen)
        time.sleep(1.8); ui(box.hide); ui(lambda: ns.__setitem__("speaking", Voice())); time.sleep(.6)
        check("box style: afterwards the state word shows again", small() == "Talking", small())
        ns["speaking"] = None; time.sleep(.4)
        ui(lambda: box.handle("toggle_notch", None)); time.sleep(1.0); ui(box.hide); ui(box.hide_chat)
        ns["provider"] = "claude"
        # 7. the plan is used up: only what was asking Claude says so
        ns["LIMIT"].update(until=time.time() + 3600, check=time.time() + 1800, told=0.0); why = ns["why_failed"]
        for name, problem, doing in (("TV", OSError(10061, "Connection refused"), "reach your TV"), ("backup", ValueError("x"), "finish the backup"),
                                     ("sign-in save", OSError(22, "bad"), "save that sign-in"), ("undo", RuntimeError("x"), "undo that")):
            said = ui(lambda: why(problem, doing)); check("plan out, %s fails: not blamed on the plan" % name, "Claude" not in said, said)
        check("and the full plan message is not marked as told", ns["LIMIT"]["told"] == 0.0, ns["LIMIT"]["told"])
        o["tv"] = {}
        def boom(): raise ValueError("no")
        ns["tv_find"] = boom; ui(box.find_tv); time.sleep(1.5)
        text = ui(lambda: box.text.get("1.0", "end"))
        check("plan out, Settings Find TV fails: says TV", "TV" in text and "Claude" not in text, text)
        said = ui(lambda: why(RuntimeError("x"), "answer that", asked=True))
        check("plan out, a Claude request fails: says the plan", "Claude plan has run out" in said, said)
        said = ui(lambda: why(OSError(28, "No space left on device"), "make that file", asked=True))
        check("plan out, a full drive during a Claude request: says the drive", "drive is full" in said, said)
        ns["LIMIT"].update(until=0.0, check=0.0, told=0.0)
    except Exception:
        import traceback; check('ran through', False, traceback.format_exc())
    print("%d/%d END" % (sum(ok), len(ok)), flush=True); os._exit(0)
Box = ns["AnswerBox"]; ns["box_ref"] = []; orig = Box.__init__
def init(self, *a, **k): orig(self, *a, **k); ns["box_ref"].append(self)
Box.__init__ = init
threading.Thread(target=drive, daemon=True).start(); ns["main"]()
