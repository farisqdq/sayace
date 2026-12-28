import os, time, threading, wave, array, subprocess, ctypes as real_ctypes, re
src = open(os.environ.get("APP", r"Z:\home\user\sayace\screen_answer.pyw"), encoding="utf-8").read()
ns = {"__name__": "sa"}
exec(compile(src, "screen_answer", "exec"), ns)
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
            if hi > lo: out[lo:hi] = array.array('h', (max(-32000, min(32000, x + y)) for x, y in zip(out[lo:hi], smp[lo - off:hi - off])))
        return out
    def send(s, cmd, reply, size, cb):
        w = cmd.split()
        if w[0] == "record": s.rec[w[1]] = [time.time(), None]
        elif w[0] == "status": 
            x = s.get(time.time() - 0.05, time.time()); reply.value = str(max((abs(v) for v in x), default=0))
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


CALL, EAR, ECHO, VOICE = ns["CALL"], ns["EAR"], ns["ECHO"], ns["VOICE"]; o = ns["options"]; stop = {"n": 0}; ROOM = {"echo": 0.3}; played = []
class WS:
    """Windows' player as Microsoft describes it: a sound played the plain way blocks and cannot be ended by anybody; one played in
    the background (SND_ASYNC) returns at once and is ended by PlaySound(None). ROOM["late"]: how late the speakers are."""
    now, lock = None, threading.Lock()
    def __getattr__(s, n): return getattr(__import__("winsound"), n)
    def Beep(s, *a): time.sleep(.06)
    def PlaySound(s, path, flags):
        late = ROOM.get("late", .12)
        if path is None:
            with s.lock:
                stop["n"] += 1; one, s.now = s.now, None
                if one and one[2] and time.time() < one[1]: one[0][1] = one[0][1][:max(0, int((time.time() + late - one[0][0]) * 16000))]; played.append(-time.time())
            return
        with s.lock:
            if s.now and time.time() < s.now[1]:
                if flags & 0x10: raise RuntimeError("Failed to play sound")  # SND_NOSTOP
                if s.now[2]: s.now[0][1] = s.now[0][1][:max(0, int((time.time() + late - s.now[0][0]) * 16000))]
            with wave.open(str(path)) as w: a = array.array("h", w.readframes(w.getnframes())); r = w.getframerate()
            n = int(len(a) * 16000 / r); snd = array.array("h", (int(a[int(i * r / 16000)] * ROOM["echo"]) for i in range(n))); entry = [time.time() + late, snd]; mic.bits.append(entry); played.append(time.time())
            s.now = (entry, time.time() + n / 16000, bool(flags & 1))
        if not flags & 1: time.sleep(n / 16000)
ns["winsound"] = WS()
LONG = "Here is a fairly long answer about the weather. It will be cloudy in the morning, with some light rain before lunch. After that the sun comes out, and the evening should stay dry and warm for everyone."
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

import sys
LIB = r"tv\lib.onnx"
def scale(a, k): return array.array("h", (int(x * k) for x in a))
def talk(text, who, k=1.0):
    out = os.path.join(T, "v%d_%d.wav" % (who, abs(hash(text)) % 10**9))
    subprocess.run([str(piper), "-m", LIB, "-s", str(who), "-f", out], input=text.encode(), capture_output=True, creationflags=0x08000000)
    with wave.open(out) as w: a = array.array("h", w.readframes(w.getnframes())); r = w.getframerate()
    n = int(len(a) * 16000 / r); a = array.array("h", (a[int(i * r / 16000)] for i in range(n))); m = max(map(abs, a)); return scale(a, k * 24000 / m)
with wave.open(r"tv\tv.wav") as w: TV = array.array("h", w.readframes(w.getnframes()))
ME, OTHER = 60, 333
Q = {k: talk(v, w) for k, v, w in (("hey", "Hey Ace, what is the capital of France?", ME), ("tom", "What about the weather in Texas tomorrow?", ME), ("calc", "Can you open the calculator?", ME),
     ("wait", "Wait, how many people live there?", ME), ("o1", "Did you remember to feed the dog this morning?", OTHER), ("ohey", "Hey, Ace! Open the garage door.", OTHER), ("o2", "I think we should order pizza for dinner tonight.", OTHER))}
near_real = ns["ear_ask"]
def near(*a, **k): r = near_real(*a, **k); print("      heard %r" % r[:90], flush=True); return r
ns["ear_ask"] = near
real_mine = ns["wav_mine"]
def wrap_mine(path, **how):
    d = len(ns["wav_sound"](path)) / 32000; t = time.time(); r = real_mine(path, **how); print("      piece %.1fs kept %.1fs peak %s usual %s took %.2f" % (d, len(ns["wav_sound"](path)) / 32000 if r else 0, EAR["peak"], EAR["voice"], time.time() - t), flush=True); return r
ns["wav_mine"] = wrap_mine
if os.environ.get("PART") == "4":
    vl = ns["voice_likeness"]
    def vl2(a, b): r = vl(a, b); print("        like %.2f" % r, flush=True); return r
    ns["voice_likeness"] = vl2
def tick():
    while True:
        time.sleep(.4)
        if CALL["on"]: print("        t%.1f last loud %.1f level %.2f parts %r voice %s floor %s owed %s" % (time.time() % 1000, time.time() - EAR["loud_at"], EAR["level"], CALL["parts"][:20], EAR["voice"], EAR["floor"], EAR["owed"]), flush=True)
if os.environ.get("TICK"): threading.Thread(target=tick, daemon=True).start()
def drive():
    try:
        time.sleep(1.5); box = ns["box_ref"][0]; root = box.root; steady(box); o.update(voice_reply=True, calls=True, pause=2.5, wake=False, safe=False, wake_ears="whisper", job_ears=True, follow_up=True, quiet_until=0, my_voice=True)
        ns["voice_forget"](); ns["voice_engine"](); got = []; at = []; wakes = []
        def hook(): box.heard = lambda w, failed=False: (got.append(w), at.append(time.time()))
        hook()
        def wait(f, sec=12):
            e = time.time() + sec
            while time.time() < e and not f(): time.sleep(0.03)
            return f()
        ns["ear_ready"](); stopw = threading.Event(); ns["set_quiet"] = 0; threading.Thread(target=ns["wake_loop"], args=(stopw,), daemon=True).start(); time.sleep(1)
        part = os.environ.get("PART")
        def opened(k="hey"):
            got.clear(); at.clear(); e = mic.play(Q[k]); return e, wait(lambda: CALL["on"] and got, 9)
        if part == "1":   # the TV on all the time, a good deal softer than the user
            mic.play(scale(TV, .22)); time.sleep(4); check("the TV alone opens nothing", not CALL["on"])
            e, _ = opened(); check("the name is heard with the TV on", CALL["on"] and got and "france" in got[0].lower() and len(got[0].split()) < 11, got); print("   answered %.1fs after the last word" % (at[0] - e if at else -1), flush=True)
            time.sleep(6); check("the TV itself is not answered", len(got) == 1, got)
            got.clear(); at.clear(); e = mic.play(Q["tom"]); check("the next question works too, with the TV on", wait(lambda: got, 9) and "texas" in got[0].lower() and len(got[0].split()) < 11, got); print("   answered %.1fs after the last word" % (at[0] - e if at else -1), flush=True)
            check("soon", at and at[0] - e < 5, at and at[0] - e)
            time.sleep(4); got.clear(); mic.play(Q["calc"]); check("and the third", wait(lambda: got, 9) and "calculator" in got[0].lower(), got)
        if part == "2":   # somebody else in the room, as loud as the user
            opened(); check("opened", CALL["on"] and got, got); time.sleep(1); got.clear(); mic.play(Q["o1"]); time.sleep(5); mic.play(Q["o2"]); time.sleep(6); check("another person asking is not answered", got == [], got)
            e = mic.play(Q["tom"]); mic.play(Q["o1"], at=e + .3); check("their question is, without the other person's words after it", wait(lambda: got, 10) and "texas" in got[0].lower() and "dog" not in got[0].lower(), got)
            time.sleep(3); got.clear(); LONG = "Here is a fairly long answer about the weather. It will be cloudy in the morning, with some light rain before lunch. After that the sun comes out. The evening should stay dry and warm for everyone."
            played.clear(); ns["speak"](LONG); time.sleep(3); mic.play(Q["o2"]); wait(lambda: not ns["ace_talking"]() and not ECHO["left"], 5); time.sleep(3); wait(lambda: not ns["ace_talking"](), 20); said = sum(1 for p in played if p > 0)
            check("somebody else talking over it: it says all of its answer", said >= 4 and got == [], (played, got))
            ns["speak"](LONG); time.sleep(3); n = stop["n"]; mic.play(Q["wait"]); print("      gain", ECHO["gain"], [round(x) for x in ECHO["ratios"]][-60:], "floor", EAR["floor"], ECHO["twice"], flush=True); check("the user talking over it stops it", wait(lambda: stop["n"] > n, 3)); check("and is heard", wait(lambda: got, 9) and "people" in got[0].lower(), got)
        if part == "3":   # noise
            rnd = random.Random(2); fan = array.array("h", (int(rnd.gauss(0, 1300)) for _ in range(16000 * 6))) * 12; opened(); check("opened", CALL["on"] and got, got); time.sleep(1); got.clear(); at.clear(); mic.play(fan); time.sleep(7)
            e = mic.play(Q["tom"]); check("a loud fan came on: still heard", wait(lambda: got, 9) and "texas" in got[0].lower(), got); print("   answered %.1fs after the last word" % (at[0] - e if at else -1), flush=True); check("and soon", at and at[0] - e < 5)
            got.clear(); bang = array.array("h", (int(rnd.gauss(0, 9000) * (1 - (i % 4000) / 4000)) for i in range(4000)))
            for k in range(5): mic.play(bang); time.sleep(1.2)
            time.sleep(3); check("knocks and bangs are not answered", got == [], got); mic.play(Q["calc"]); check("and the next thing works", wait(lambda: got, 9) and "calculator" in got[0].lower(), got)
        if part == "4":   # remembered: another voice cannot call it, the user can
            mic.play(Q["ohey"]); check("before it knows anyone, whoever says the name", wait(lambda: CALL["on"], 8)); time.sleep(3); root.after(0, box.end_call); time.sleep(1.5); got.clear()
            for k in range(3):
                for q in ("hey", "tom", "wait"): ns["voice_learn"](ns["voice_engine"]().look(Q[q].tobytes()), 3)
            check("remembered after a few", VOICE["mine"] and ns["VOICE_FILE"].exists()); VOICE["now"] = None
            mic.play(Q["ohey"]); time.sleep(6); check("then another person's hey Ace does nothing", not CALL["on"] and got == [], got); opened(); check("and theirs still works", CALL["on"] and got, got); root.after(0, box.end_call); time.sleep(1.5)
            # the listen after an answer, outside a call, with the TV as loud as they are
            VOICE["now"] = VOICE["mine"]; o["calls"] = False; stopw.set(); got.clear(); mic.play(scale(TV, .5)); root.after(0, lambda: box.start_listening(follow=True)); time.sleep(8); check("the TV is not taken for a follow-up", got == [], got)
            e = mic.play(Q["calc"]); check("theirs is, over the TV", wait(lambda: got, 14) and "calculator" in got[0].lower(), got); check("in good time", at and at[-1] - e < 7, at and at[-1] - e); print("   %.1fs, %r" % ((at[-1] - e) if at else -1, got), flush=True)
    except Exception:
        import traceback; check("ran through", False, traceback.format_exc())
    print("%d/%d END" % (sum(ok), len(ok)), flush=True); os._exit(0)
Box = ns["AnswerBox"]; ns["box_ref"] = []; orig = Box.__init__
def init(self, *a, **k): orig(self, *a, **k); ns["box_ref"].append(self)
Box.__init__ = init
threading.Thread(target=drive, daemon=True).start(); ns["main"]()
