"""Saying the name in the first moment after Ace starts, and over what Ace itself says (E_OVER=1), through a real recording device.
first_ears.sh starts it: ECHO_VOL is how much of Ace's own voice comes back into the microphone, in percent."""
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
def ready():
    box = first_box(); o.update(voice_reply=False, calls=True, wake=True, safe=False, wake_ears="whisper", quiet_until=0, pause=1.5)
    return box, box.root
def wait(f, sec):
    e = time.time() + sec
    while time.time() < e and not f(): time.sleep(0.05)
    return bool(f())
def finish(): print("%d/%d END" % (sum(ok), len(ok)), flush=True); os._exit(0)
def drive_first():
    try:
        box, root = ready(); line = say("Hey Ace."); real = ns["ear_ready"]; slow = [0]
        def ear_ready(*a, **k):  # a PC that takes its time to load the speech program
            if a and a[0] == "name" and not ns["name_box"]["proc"]: time.sleep(slow[0])
            return real(*a, **k)
        ns["ear_ready"] = ear_ready
        for at, lag in eval(os.environ.get("E_AT", "((0.1, 0), (0.35, 0), (0.6, 0), (1.0, 0), (4.0, 0), (0.6, 4))")):
            ns["set_wake"](False); time.sleep(1.3); b = ns["name_box"]
            if b["proc"]: b["proc"].kill(); b["proc"].wait(); b["proc"] = None
            EAR.update(floor=None, voice=None); slow[0] = lag
            ns["set_wake"](True); time.sleep(at); mic.play(line)
            check("Hey Ace %.2f s after it starts to listen%s" % (at, ", with the speech program %d s late" % lag if lag else ""), wait(lambda: CALL["on"], 6 + lag))
            if CALL["on"]: time.sleep(.4); root.after(0, box.end_call); time.sleep(1.0)
            CALL.update(on=False)
    except Exception:
        import traceback; check("ran through", False, traceback.format_exc())
    finish()
LONG = "Here is a fairly long answer about the weather. It will be cloudy in the morning, with some light rain before lunch. After that the sun comes out, and the evening should stay dry and warm for everyone."
def drive_over():
    try:
        box, root = ready(); o["voice_reply"] = True; got = []; box.heard = lambda w, failed=False: got.append(w); talking = lambda: ns["ace_talking"]()
        for words in ("Hey Ace.", "So how was your day?", "Stop.", "What is the capital of France?"): say(words)
        ns["speech_ready"](); ns["set_wake"](True); time.sleep(2.0)
        def says(text, sec=2.6): wait(lambda: not talking(), 12); time.sleep(.6); threading.Thread(target=ns["speak"], args=(text,), daemon=True).start(); wait(talking, 6); wait(lambda: ns["echo_now"]() > .02, 5); time.sleep(sec)
        def shut():
            if CALL["on"]: root.after(0, box.end_call); time.sleep(1.2)
            CALL.update(on=False); ns["speaking"] and ns["speaking"].kill()
        says("To call me, just say hey Ace and I am right there. Hey Ace opens a call. Yo Ace works as well, and so does Ace."); t = time.time(); cut = [0]
        real_barge = ns["barge_in"]; ns["barge_in"] = lambda: (cut.__setitem__(0, cut[0] + 1), real_barge())[1]
        wait(lambda: CALL["on"] or not talking(), 12); time.sleep(2.0); check("saying its own name does not open a call", not CALL["on"]); print("      stopped itself %d times" % cut[0], flush=True); shut()
        says(LONG); mic.play(say("Hey Ace.")); check("Hey Ace over what it says, outside a call", wait(lambda: CALL["on"], 6)); shut()
        says(LONG); mic.play(say("So how was your day?")); check("other words over it open nothing", not wait(lambda: CALL["on"], 4.5)); check("   and it says the rest", wait(talking, 4)); shut()
        got.clear(); says(LONG); mic.play(say("Stop.")); quiet = wait(lambda: not talking(), 2.5); time.sleep(4.0); check("stop over it ends it, for good", quiet and not talking() and not CALL["on"], (quiet, talking(), CALL["on"])); shut()
        EAR["voice"] = 20000; ns["ECHO"].update(gain=None); ns["ECHO"]["ratios"].clear(); root.after(0, box.start_call); wait(lambda: CALL["on"], 4); time.sleep(1.0); got.clear()
        says(LONG, 2.0); mic.play(say("What is the capital of France?")); check("in a call, once it knows how loud you are", wait(lambda: any("capital" in g.lower() for g in got), 8), got)
    except Exception:
        import traceback; check("ran through", False, traceback.format_exc())
    finish()
drive = drive_over if os.environ.get("E_OVER") else drive_first
Box = ns["AnswerBox"]; ns["box_ref"] = []
orig = Box.__init__
def init(self, *a, **k): orig(self, *a, **k); ns["box_ref"].append(self)
Box.__init__ = init
threading.Thread(target=drive, daemon=True).start()
ns["main"]()
