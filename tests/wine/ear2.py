"""The name and the Talk key (E_KEY=1) through a real recording device: real_ears.sh starts it with a sound server beside it.
This is the test 5.58 failed while every other one passed, because those stand in for the microphone."""
import os, time, threading, wave, array, subprocess, ctypes as real_ctypes, re
src = open(os.environ.get("APP", r"Z:\home\user\sayace\screen_answer.pyw"), encoding="utf-8").read()
ns = {"__name__": "sa"}
exec(compile(src, "screen_answer", "exec"), ns)
ns["VOICE_FILE"].unlink(missing_ok=True)
ns["extension_server"] = lambda: None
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
def drive_name():
    try:
        time.sleep(2); box = ns["box_ref"][0]; root = box.root; o["voice_reply"] = False; o["calls"] = True; o["wake"] = True; o["safe"] = False; o["wake_ears"] = "whisper"; o["quiet_until"] = 0; o["pause"] = 1.5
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
        time.sleep(2); box = ns["box_ref"][0]; root = box.root; o["voice_reply"] = False; o["calls"] = os.environ.get("E_CALLS", "1") == "1"; o["wake"] = False; o["safe"] = False; o["quiet_until"] = 0; o["pause"] = 1.5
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
drive = drive_key if os.environ.get("E_KEY") else drive_name
Box = ns["AnswerBox"]; ns["box_ref"] = []
orig = Box.__init__
def init(self, *a, **k): orig(self, *a, **k); ns["box_ref"].append(self)
Box.__init__ = init
threading.Thread(target=drive, daemon=True).start()
ns["main"]()
