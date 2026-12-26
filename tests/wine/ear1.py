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
    """Sound against the clock: what is 'said' is laid on a timeline of faint room noise."""
    def __init__(s): s.t0 = time.time(); s.bits = []; s.rec = {}
    def play(s, samples, at=None): at = at if at is not None else time.time(); s.bits.append((at, samples)); return at + len(samples) / 16000
    def get(s, a, b):
        n = max(0, int((b - a) * 16000)); g = float(os.environ.get("E_GAIN", "1")); z = int(float(os.environ.get("E_NOISE", "60"))); out = array.array("h", (random.randint(-z, z) for _ in range(n)))
        for at, smp in list(s.bits):
            off = int((at - a) * 16000)
            lo, hi = max(0, off), min(n, off + len(smp))
            if hi > lo: out[lo:hi] = array.array("h", (int(v * g) for v in smp[lo - off:hi - off]))
        return out
    def send(s, cmd, reply, size, cb):
        w = cmd.split()
        if w[0] == "record": s.rec[w[1]] = [time.time(), None]
        elif w[0] == "status": 
            
            mode = os.environ.get("E_LEVEL", "old"); x = s.get(time.time() - 0.05, time.time()); top = max((abs(v) for v in x), default=0)
            if mode == "error": return 263
            reply.value = "0" if mode == "dead" else str(top) if mode == "raw" else str(top // 256)
        elif w[0] == "stop" and w[1] in s.rec: s.rec[w[1]][1] = time.time()
        elif w[0] == "save":
            a, b = s.rec[w[1]]
            with wave.open(cmd.split('"')[1], "wb") as f: f.setnchannels(1); f.setsampwidth(2); f.setframerate(16000); f.writeframes(s.get(a, b).tobytes())
        return 0
mic = Mic()
class Fn:
    def __call__(s, *a): return mic.send(*a)
class WM: mciSendStringW = Fn()
class WD:
    winmm = WM()
    def __getattr__(s, n): return getattr(real_ctypes.windll, n)
class CT:
    windll = WD()
    def __getattr__(s, n): return getattr(real_ctypes, n)
ns["ctypes"] = CT()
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
def drive():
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
Box = ns["AnswerBox"]; ns["box_ref"] = []
orig = Box.__init__
def init(self, *a, **k): orig(self, *a, **k); ns["box_ref"].append(self)
Box.__init__ = init
threading.Thread(target=drive, daemon=True).start()
ns["main"]()
