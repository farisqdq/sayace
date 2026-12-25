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
        n = max(0, int((b - a) * 16000)); out = array.array("h", (random.randint(-60, 60) for _ in range(n)))
        for at, smp in list(s.bits):
            off = int((at - a) * 16000)
            lo, hi = max(0, off), min(n, off + len(smp))
            if hi > lo: out[lo:hi] = smp[lo - off:hi - off]
        return out
    def send(s, cmd, reply, size, cb):
        w = cmd.split()
        if w[0] == "record": s.rec[w[1]] = [time.time(), None]
        elif w[0] == "status": 
            x = s.get(time.time() - 0.05, time.time()); reply.value = str(max((abs(v) for v in x), default=0) // 256)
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

C = r"Z:\opt\ace-rig\voice\crema"
WORDS = {"IEO": "its eleven oclock", "TIE": "thats exactly what happened", "IWW": "i wonder what this is about", "TAI": "the airplane is almost full", "MTI": "maybe tomorrow it will be cold", "IWL": "i would like a new alarm clock", "ITH": "i think i have a doctors appointment", "DFA": "dont forget a jacket", "WSI": "well stop in a couple of minutes"}
def clip(sp, line, mood, gain):
    with wave.open(C + "\\%s_%s_%s_%s.wav" % (sp, line, mood, "MD" if line == "IEO" else "XX")) as w: a = array.array("h", w.readframes(w.getnframes()))
    top = max(map(abs, a)); return array.array("h", (int(v * gain * 32000 / top) for v in a))
def click(): return array.array("h", (max(-30000, min(30000, int(random.gauss(0, 9000)))) if i % 1600 < 420 else 0 for i in range(4000)))
def close(said, want):
    a = re.sub(r"[^a-z0-9 ]", "", said.lower().replace("11", "eleven").replace("o clock", "oclock")).split(); w = want.split(); return sum(x in a for x in w) >= 0.6 * len(w)
PEOPLE = {"1": ["1001", "1003", "1007"], "2": ["1012", "1015", "1020"], "3": ["1024", "1029", "1040"]}[os.environ.get("PART", "1")]
def drive():
    try:
        time.sleep(2); box = ns["box_ref"][0]; root = box.root; steady(box); o["voice_reply"] = False; o["calls"] = True; o["pause"] = 1.5; o["wake"] = True; o["safe"] = False; o["wake_ears"] = "whisper"; o["my_voice"] = True
        got = []; box.heard = lambda w, failed=False: got.append(w)
        ns["set_wake"](True); time.sleep(1.5); engine = ns["voice_engine"](); V = ns["VOICE"]; print("engine", bool(engine), flush=True)
        def wait(f, sec=9):
            e = time.time() + sec
            while time.time() < e and not f(): time.sleep(0.05)
            return f()
        for n, sp in enumerate(PEOPLE):
            other = clip("1044" if n % 2 else "1050", "IWL", "NEU", .9).tobytes(); look = engine.look(other)
            V.update(mine=list(look) if n else None, now=look, weak=False, count=9); EAR["voice"] = 110
            mic.play(click()); ns["events"].put(("talk", None)); time.sleep(1.0)
            for k, (line, mood, gain) in enumerate((("IWW", "NEU", .25), ("TAI", "HAP", .3), ("MTI", "SAD", .2), ("WSI", "ANG", .5))):
                got.clear(); mic.play(clip(sp, line, mood, gain)); wait(lambda: got, 8); said = " ".join(got)
                check("person %s, thing %d after the hotkey is heard" % (sp, k + 1), close(said, WORDS[line]), (said, "wanted", WORDS[line])); time.sleep(.3)
            time.sleep(.8); ns["events"].put(("talk", None)); check("person %s: the hotkey hangs up" % sp, wait(lambda: not CALL["on"], 3)); time.sleep(.5)
    except Exception:
        import traceback; print("FAIL driver", traceback.format_exc(), flush=True)
    print("%d/%d END" % (sum(ok), len(ok)), flush=True); os._exit(0)
Box = ns["AnswerBox"]; ns["box_ref"] = []
orig = Box.__init__
def init(self, *a, **k): orig(self, *a, **k); ns["box_ref"].append(self)
Box.__init__ = init
threading.Thread(target=drive, daemon=True).start()
ns["main"]()
