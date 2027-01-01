"""The name and the Talk key (E_KEY=1) through a real recording device: real_ears.sh starts it with a sound server beside it.
This is the test 5.58 failed while every other one passed, because those stand in for the microphone."""
import os, time, threading, wave, array, subprocess, ctypes as real_ctypes, re
src = open(os.environ.get("APP", r"Z:\home\user\sayace\screen_answer.pyw"), encoding="utf-8").read()
ns = {"__name__": "sa"}
exec(compile(src, "screen_answer", "exec"), ns)
ns["VOICE_FILE"].unlink(missing_ok=True)
ns["extension_server"] = lambda: None; ns["check_for_update"] = lambda announce: None  # (another version than the one that is out: trying it holds all up)
ok = []
def check(name, good, extra=""): ok.append(bool(good)); print(("PASS " if good else "FAIL ") + name, extra if not good else "", flush=True)
ns["launcher_watch"] = lambda: None; ns["wake_watch"] = lambda *a: None
S = ns["SPEECH_DIR"]; piper = next(S.glob("piper/**/piper.exe")); voice = next(S.glob("*.onnx")); T = os.environ["TEMP"]
def say(text):
    out = os.path.join(T, "ln%d.wav" % abs(hash(text)))
    if not os.path.exists(out):
        subprocess.run([str(piper), "-m", str(voice), "-f", out], input=text.encode(), capture_output=True, creationflags=0x08000000)
    with wave.open(out) as w: a = array.array("h", w.readframes(w.getnframes())); r = w.getframerate()
    n = int(len(a) * 16000 / r); return array.array("h", (a[int(i * r / 16000)] for i in range(n)))
import random
class Mic:
    """Plays into the virtual microphone of this machine, which Windows' own recording calls then pick up."""
    def play(s, samples, at=None):
        name = "p%d.wav" % int(time.time() * 1000); g = float(os.environ.get("E_GAIN", "1"))
        with wave.open(r"Z:\\tmp\\ace-room\\say\\" + name + ".part", "wb") as f: f.setnchannels(1); f.setsampwidth(2); f.setframerate(16000); f.writeframes(array.array("h", (int(v * g) for v in samples)).tobytes())
        os.rename(r"Z:\\tmp\\ace-room\\say\\" + name + ".part", r"Z:\\tmp\\ace-room\\say\\" + name)
        return time.time() + len(samples) / 16000
mic = Mic()
CALL, EAR = ns["CALL"], ns["EAR"]; o = ns["options"]
C = ns["call_control"]
want = {"Hang up.": "hang up", "Ace, hang up please": "hang up", "bye": "hang up", "Mute.": "mute", "mute my mic": "mute", "Unmute": "unmute", "un-mute": "unmute", "stop talking": "quiet", "voice on": "talk", "Start a new chat.": "new chat", "new chat": "new chat", "how do I mute Zoom": None, "mute the computer": None, "end the paragraph": None}
got = {k: C(k) for k in want}; check("spoken buttons", got == want, {k: v for k, v in got.items() if v != want[k]})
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
real_mine = ns["wav_mine"]; real_near = ns["ear_ask"]
def wrap_mine(path, **how): d = len(ns["wav_sound"](path)) / 32000; r = real_mine(path, **how); print("      piece %.1fs mine %s usual %s" % (d, r, ns["EAR"]["voice"]), flush=True); return r
def near(*a, **k): r = real_near(*a, **k); print("      heard %r" % r[:90], flush=True); return r
ns["wav_mine"] = wrap_mine; ns["ear_ask"] = near
def first_box():
    e = time.time() + 40
    while time.time() < e and not ns["box_ref"]: time.sleep(.1)
    time.sleep(2); return ns["box_ref"][0]
def drive_name():
    try:
        box = first_box(); root = box.root; o["voice_reply"] = False; o["calls"] = True; o["wake"] = True; o["safe"] = False; o["wake_ears"] = "whisper"; o["quiet_until"] = 0; o["pause"] = 1.5
        lines = {k: say(k) for k in ("Hey Ace, what is seven times eight?", "Hey Ace.", "Yo Ace.", "Ace.", "What is the capital of France?")}
        got = []; box.heard = lambda w, failed=False: got.append(w)
        def wait(f, sec):
            e = time.time() + sec
            while time.time() < e and not f(): time.sleep(0.05)
            return bool(f())
        ns["set_wake"](True); time.sleep(4.0)
        for name in ("Hey Ace.", "Yo Ace.", "Ace."):
            t = time.time(); end = mic.play(lines[name]); hit = wait(lambda: CALL["on"], 11)
            check("%s opens a call" % name, hit); print("      after %.1f s" % (time.time() - end), flush=True)
            if hit:
                time.sleep(1.0); got[:] = []; end = mic.play(lines["What is the capital of France?"]); wait(lambda: got, 14)
                check("   and the question after it arrives", any("capital" in w.lower() for w in got), got); print("      after %.1f s" % (time.time() - end), got, flush=True)
                root.after(0, box.end_call); time.sleep(2.0)
            CALL.update(on=False)
        got[:] = []; end = mic.play(lines["Hey Ace, what is seven times eight?"]); wait(lambda: got, 14)
        check("name and question in one breath", any("7" in w or "seven" in w.lower() for w in got), got); print("      after %.1f s" % (time.time() - end), got, flush=True)
    except Exception:
        import traceback; print("FAIL driver", traceback.format_exc(), flush=True)
    print("%d/%d END" % (sum(ok), len(ok)), flush=True); os._exit(0)
def drive_key():
    try:
        box = first_box(); root = box.root; o["voice_reply"] = False; o["calls"] = os.environ.get("E_CALLS", "1") == "1"; o["wake"] = False; o["safe"] = False; o["quiet_until"] = 0; o["pause"] = 1.5
        got = []; box.heard = lambda w, failed=False: got.append(w)
        def wait(f, sec):
            e = time.time() + sec
            while time.time() < e and not f(): time.sleep(0.05)
            return bool(f())
        for n, words in enumerate(("What is the capital of France?", "Open the calculator for me please.")):
            voice = say(words); got[:] = []; root.after(0, box.start_listening); time.sleep(1.0); end = mic.play(voice)
            check("Talk key, then: " + words, wait(lambda: any(words.split()[-2].lower() in g.lower() for g in got), 12), got); print("      after %.1f s %r" % (time.time() - end, got), flush=True)
            time.sleep(1)
            if CALL["on"]: root.after(0, box.end_call); time.sleep(1.5)
            CALL["on"] = False
    except Exception:
        import traceback; print("FAIL driver", traceback.format_exc(), flush=True)
    print("%d/%d END" % (sum(ok), len(ok)), flush=True); os._exit(0)
def drive_flow():
    """No pause after the name (E_FLOW=1): the call opens while they are still talking, all of it is the question, and nothing is
    lost where one recording ends and the next begins."""
    try:
        box = first_box(); root = box.root; o["voice_reply"] = False; o["calls"] = True; o["wake"] = True; o["safe"] = False; o["wake_ears"] = "whisper"; o["quiet_until"] = 0; o["pause"] = 1.5
        got = []; box.heard = lambda w, failed=False: got.append((w, time.time()))
        def wait(f, sec):
            e = time.time() + sec
            while time.time() < e and not f(): time.sleep(0.03)
            return bool(f())
        def over():
            time.sleep(.8)
            if CALL["on"]: root.after(0, box.end_call); time.sleep(1.2)
            CALL["on"] = False; got[:] = []; time.sleep(.8)
        quiet = lambda sec: array.array("h", [0] * int(sec * 16000))
        ns["set_wake"](True); time.sleep(4.0)
        long = "what is the tallest mountain in Africa and how long does it take to climb it?"
        for name in ("Hey Ace, ", "Yo Ace, ", "Ace, "):
            clip = say(name + long); t = time.time(); end = mic.play(clip); opened = wait(lambda: CALL["on"], 8); at = time.time()
            check(name + "the call opens while they are still talking", opened and at < end - .5, "%.1f s before the end" % (end - at)); print("      %.1f s after they began, %.1f s before they ended" % (at - t, end - at), flush=True)
            wait(lambda: got, 9); w = " ".join(g[0] for g in got).lower(); check("   and all of it is the question, without the name", "tallest mountain in africa" in w and "climb" in w and "ace" not in w.split()[0:2], got)
            print("      answered %.1f s after the last word: %r" % (got[0][1] - end if got else 99, [g[0] for g in got]), flush=True); over()
        for gap in (.15, .4, .7, .8, .95, 1.1, 1.4):  # wherever the recording is cut, the first words after it are there
            end = mic.play(say("Hey Ace.") + quiet(gap) + say("Seven green bottles are standing on the wall.")); wait(lambda: got, 11); w = " ".join(g[0] for g in got).lower()
            check("%.2f s between the name and the rest: nothing is lost" % gap, re.search(r"(seven|7) green", w), got); over()
        end = mic.play(say("The last two days of the trip were the best ones of the whole year.")); check("somebody else talking opens nothing", not wait(lambda: CALL["on"], 7), got); over()
        real = ns["quick_words"]; asked = []
        ns["quick_words"] = lambda path, hint: "Hey Ace." if not asked.append(1) and len(asked) == 1 else real(path, hint)
        mic.play(say("He asked me about the weather yesterday.")); a = wait(lambda: CALL["on"], 5); check("opened by mistake: it closes again and answers nothing", a and wait(lambda: not CALL["on"], 6) and not got, (a, got)); ns["quick_words"] = real
    except Exception:
        import traceback; print("FAIL driver", traceback.format_exc(), flush=True)
    print("%d/%d END" % (sum(ok), len(ok)), flush=True); os._exit(0)
def drive_ahead():
    """How soon the answer is heard after the last word (E_AHEAD=1), with a model that needs half a second for its first words."""
    try:
        box = first_box(); root = box.root; o.update(voice_reply=True, calls=True, wake=True, safe=False, wake_ears="whisper", quiet_until=0, pause=1.5, pause_add=0.0, follow_up=False, local_model="")
        ns["provider"] = "claude"; ns["claude_warm_ok"] = lambda: True; talk = ns["claude_talk"]; talk.refill = lambda model: None; asks, played, jobs = [], [], []
        class Ready: poll = kill = lambda s: None
        talk.ready = [Ready()]; ns["short_text"] = lambda p, *a, **k: "Short."; box.start_task = lambda *a, **k: jobs.append(a)
        def ask(message, model, wait, piece):
            words = message.split("The user says: ")[-1].split('"}')[0]; one = [time.time(), words, "ran"]; asks.append(one); answer = ["It is number %d, " % len(asks), "and that is all there is to say about it."]
            for n, text in enumerate(answer):
                e = time.time() + (.55 if n == 0 else .15)
                while time.time() < e:
                    if getattr(talk, "halt", lambda: False)(): one[2] = "dropped"; return {"result": "", "is_error": True, "halted": True}
                    time.sleep(.02)
                piece(text)
            return {"result": "".join(answer)}
        talk.ask = ask
        class Sound:
            SND_FILENAME = SND_NODEFAULT = SND_PURGE = 1; SND_ASYNC, SND_NOSTOP = 2, 0; cut = threading.Event(); Beep = staticmethod(lambda *a: None)
            def PlaySound(s, path, how):
                if path is None: s.cut.set(); return
                with wave.open(path) as w: sec = w.getnframes() / w.getframerate()
                s.cut.clear(); played.append(time.time()); how & 2 or s.cut.wait(sec)
        ns["winsound"] = Sound()
        def wait(f, sec):
            e = time.time() + sec
            while time.time() < e and not f(): time.sleep(0.02)
            return bool(f())
        def over():
            wait(lambda: not ns["ace_talking"](), 8); time.sleep(1.2); asks[:] = []; played[:] = []; jobs[:] = []
        quiet = lambda sec: array.array("h", [0] * int(sec * 16000)); times = []; steps = []; put = ns["events"].put; hear = ns["ear_ask"]; loud = ns["speak_here"]
        ns["events"].put = lambda e, *a: (steps.append((e[0], time.time())) if e[0] in ("call_ahead", "call_said", "call_start") else None, put(e, *a))[1]
        def timed(name, f):
            def g(*a, **k):
                t = time.time(); r = f(*a, **k); steps.append(("%s %.2f" % (name, time.time() - t), time.time())); return r
            return g
        ns["ear_ask"] = timed("ears", hear); ns["speak_here"] = timed("voice", loud)
        ns["set_wake"](True); ns["voice_ready"](); time.sleep(4.0)
        def told(name, end, words, only=True):  # end: when the clip is over
            heard = wait(lambda: played, 9); time.sleep(.4); real = [a for a in asks if a[2] == "ran"]
            check(name, heard and real and words(real[-1][1].lower()) and (not only or len(real) == 1), (asks, played)); times.append(played[0] - end if played else 99)
            print("      first sound %.2f s after the last word; asked %s" % (times[-1], [("%.2f" % (a[0] - end), a[1], a[2]) for a in asks]), flush=True); print("         " + ", ".join("%s @%.2f" % (n, t - end) for n, t in steps if t > end - 1), flush=True); steps[:] = []; over()
        end = mic.play(say("Hey Ace, what is the tallest mountain in Africa?")); told("name and question in one breath", end, lambda w: "mountain" in w)
        for n, q in () if os.environ.get("E_SHORT") else enumerate(("What is a good name for a small brown dog?", "How many ounces are there in a pound?", "I think cats are better than dogs.")):
            if not CALL["on"]: mic.play(say("Hey Ace.")); wait(lambda: CALL["on"], 6); time.sleep(1.5)
            end = mic.play(say(q)); told("in the call: " + q, end, lambda w: q.split()[-1].strip("?.") in w)
        shown = []; real_text = box.call_tick
        def watched(): real_text(); shown.append(str(getattr(box, "call_shown", "") or "")); shown[:] = sorted(set(shown))
        box.call_tick = watched
        for gap in () if os.environ.get("E_SHORT") else (.45, .7, .9):
            if not CALL["on"]: mic.play(say("Hey Ace.")); wait(lambda: CALL["on"], 6); time.sleep(1.5)
            end = mic.play(say("How high is the tallest mountain?") + quiet(gap) + say("And how long does it take to climb it?")); time.sleep(max(0, end - time.time() - .1)); early = len(played)
            told("they go on after %.2f s: nothing is said in between, and both are answered together" % gap, end, lambda w: "tallest" in w and "climb" in w, only=False); check("   (quiet until they had finished)", early == 0, early)
            if gap == .9: check("   and the first half was in the call window while they were still talking", any("How high" in w and "climb" not in w for w in shown), shown)
            shown.clear()
        if not CALL["on"]: mic.play(say("Hey Ace.")); wait(lambda: CALL["on"], 6); time.sleep(1.5); over()
        end = mic.play(say("Open the calculator for me please.")); wait(lambda: jobs, 8); check("something to do is done, and looked at once at most (was it for Ace?)", jobs and len(asks) <= 1, (jobs, asks))
        print("      middle of the plain ones: %.2f s" % sorted(times[:4])[len(times[:4]) // 2 - (len(times[:4]) > 1)], flush=True)
        # On a PC that makes out words in 0.3 s the answer is asked for during the pause, and that one is used.
        root.after(0, box.end_call); time.sleep(2); over(); now = [""]; real_ears = ns["ear_ask"]
        times2 = []
        for _ in range(2):  # (a busy machine may need longer for the name)
            if not CALL["on"]: mic.play(say("Hey Ace.")); wait(lambda: CALL["on"], 10)
        time.sleep(2.0); over()
        def quick(sound, *a, **k): time.sleep(.3); return now[0]
        ns["ear_ask"] = quick
        for q in ("What is a good name for a small brown dog?", "How many ounces are there in a pound?", "I think cats are better than dogs."):
            print("      before:", CALL["on"], box.call_thinking, box.chat_waiting, ns["auto_running"], ns["busy"].is_set(), box.call_queue, repr(box.call_note), jobs, flush=True)
            now[0] = q; end = mic.play(say(q)); told("a quick PC: " + q, end, lambda w: q.split()[-1].strip("?.") in w); times2.append(times[-1])
        print("      middle on a quick PC: %.2f s" % sorted(times2)[1], flush=True); ns["ear_ask"] = real_ears
        # Windows is locked in the middle of the call, then the name is said; then the same with "Answers while locked" on.
        check("the PC is not taken for locked here", not ns["pc_locked"]()); real_lock = ns["pc_locked"]; ns["pc_locked"] = lambda: True
        check("locking Windows ends the call", wait(lambda: not CALL["on"], 4)); over(); mic.play(say("Hey Ace.")); check("locked: the name opens nothing", not wait(lambda: CALL["on"], 6))
        o["locked_voice"] = True; time.sleep(1); mic.play(say("Hey Ace.")); check("locked, and allowed: it does", wait(lambda: CALL["on"], 7))
        ns["pc_locked"] = real_lock; check("a job that cannot see the screen says that the PC is locked", "locked" not in ns["why_failed"](OSError("screen grab failed")))
        ns["pc_locked"] = lambda: True; check("   (and only then)", "Unlock it" in ns["why_failed"](OSError("screen grab failed")))
    except Exception:
        import traceback; print("FAIL driver", traceback.format_exc(), flush=True)
    print("%d/%d END" % (sum(ok), len(ok)), flush=True); os._exit(0)
def drive_own():
    """A name of their own (E_OWN=1): it wakes Ace, Ace still does beside it, and the three samples are learned. (5.74)"""
    try:
        box = first_box(); root = box.root; o["voice_reply"] = False; o["calls"] = True; o["wake"] = True; o["safe"] = False; o["wake_ears"] = "whisper"; o["quiet_until"] = 0; o["pause"] = 1.5
        lines = {k: say(k) for k in ("Hey Jarvis, what is seven times eight?", "Jarvis.", "Hey Jarvis.", "Hey Ace.", "What is the capital of France?", "I left my keys on the table.")}
        got, told = [], []; box.heard = lambda w, failed=False: got.append(w)
        def wait(f, sec):
            e = time.time() + sec
            while time.time() < e and not f(): time.sleep(0.05)
            return bool(f())
        ns["set_wake"](True); time.sleep(4.0)
        three = lines["Jarvis."] + array.array("h", [0] * 7000) + lines["Hey Jarvis."] + array.array("h", [0] * 7000) + lines["Jarvis."]
        record, t0 = ns["record_voice"], time.time()
        def listen(*a, **how):
            if how.get("name") == "sa_name": print("      listens for the name after %.1f s" % (time.time() - t0), flush=True); threading.Timer(1.6, mic.play, (three,)).start()
            return record(*a, **how)
        ns["record_voice"] = listen
        threading.Thread(target=lambda: told.append(ns["own_command"]("call yourself jarvis", "Call yourself Jarvis")), daemon=True).start()
        check("it asks for the name three times", wait(lambda: ns["MIC_TEST"]["on"], 5))
        wait(lambda: told, 60); check("  and has learned it", told and "Got it" in told[0] and o["own_name"] == "Jarvis", (told, o["own_spelled"])); print("     ", told, o["own_spelled"], flush=True)
        check("  nothing of it is kept", not list(ns["DATA_DIR"].glob("sa_name*"))); time.sleep(3)
        for name in ("Jarvis.", "Hey Jarvis.", "Hey Ace."):
            end = mic.play(lines[name]); hit = wait(lambda: CALL["on"], 11)
            check("%s opens a call" % name, hit); print("      after %.1f s" % (time.time() - end), flush=True)
            if hit and name != "Hey Ace.":
                time.sleep(1.0); got[:] = []; mic.play(lines["What is the capital of France?"]); wait(lambda: got, 14)
                check("   and the question after it arrives", any("capital" in w.lower() for w in got), got)
            root.after(0, box.end_call); time.sleep(2.0); CALL.update(on=False)
        got[:] = []; mic.play(lines["Hey Jarvis, what is seven times eight?"]); wait(lambda: got, 14)
        check("name and question in one breath", any("7" in w or "seven" in w.lower() for w in got) and not any("jarvis" in w.lower() for w in got), got)
        root.after(0, box.end_call); time.sleep(2.0); CALL.update(on=False); got[:] = []
        mic.play(lines["I left my keys on the table."]); check("plain talk doesn't", not wait(lambda: CALL["on"] or got, 6), got)
        ns["own_command"]("only listen to jarvis"); time.sleep(3)
        mic.play(lines["Hey Ace."]); check("only Jarvis: Ace doesn't", not wait(lambda: CALL["on"] or got, 6), got)
        mic.play(lines["Hey Jarvis."]); check("  and Jarvis does", wait(lambda: CALL["on"], 11))
    except Exception:
        import traceback; print("FAIL driver", traceback.format_exc(), flush=True)
    finally:
        o.update(own_name="", own_spelled=[], own_also=True); ns["save_settings"](); print("%d/%d END" % (sum(ok), len(ok)), flush=True); os._exit(0)
drive = drive_own if os.environ.get("E_OWN") else drive_ahead if os.environ.get("E_AHEAD") else drive_key if os.environ.get("E_KEY") else drive_flow if os.environ.get("E_FLOW") else drive_name
Box = ns["AnswerBox"]; ns["box_ref"] = []
orig = Box.__init__
def init(self, *a, **k): orig(self, *a, **k); ns["box_ref"].append(self)
Box.__init__ = init
threading.Thread(target=drive, daemon=True).start()
ns["main"]()
