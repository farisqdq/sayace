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

CALL, EAR, ECHO = ns["CALL"], ns["EAR"], ns["ECHO"]; o = ns["options"]; stop = {"n": 0}; ROOM = {"echo": 0.3}; played = []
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
oldn = ns["over_echo"]
def eo(level, floor):
    r = oldn(level, floor); x = ns["echo_now"]()
    if r and x: print("      over: level %s expected %.2f ratio %.0f gain %s sorted %s" % (level, x, level / x, ECHO["gain"], [round(q) for q in sorted(ECHO["ratios"])]), flush=True)
    return r
ns["over_echo"] = eo
real_mine = ns["wav_mine"]; real_near = ns["ear_ask"]
def wrap_mine(path, **how): d = len(ns["wav_sound"](path)) / 32000; r = real_mine(path, **how); print("      piece %.1fs mine %s usual %s" % (d, r, EAR["voice"]), flush=True); return r
hearing = {"now": 0, "last": 0.0}
def near(*a, **k):
    hearing["now"] += 1
    try: r = real_near(*a, **k)
    finally: hearing["now"] -= 1; hearing["last"] = time.time()
    print("      heard %r" % r[:90], flush=True); return r
ns["wav_mine"] = wrap_mine; ns["ear_ask"] = near
def drive():
    """What the owner filmed: in a call, Ace's own voice comes back loud and late, and does not sound like the user."""
    try:
        e = time.time() + 40
        while not ns["box_ref"] and time.time() < e: time.sleep(.2)
        time.sleep(3); box = ns["box_ref"][0]; root = box.root; steady(box); o.update(voice_reply=True, calls=True, pause=2.5, wake=False, safe=False, wake_ears="whisper", job_ears=True, follow_up=True, quiet_until=0)
        got, jobs = [], []; box.heard = lambda w, failed=False: got.append(w)
        def wait(f, sec=12):
            e = time.time() + sec
            while time.time() < e and not f(): time.sleep(0.03)
            return f()
        SAY = "Okay, I've left Roblox Studio alone and changed nothing. Tell me when you want me to go on."
        threading.Thread(target=ns["ear_ready"], daemon=True).start(); root.after(0, box.start_call); time.sleep(3)
        for name, late, echo, mine in (("late and loud speakers, a voice that is not the user's", .6, 1.0, False), ("very late ones (a TV)", .9, 1.0, False), ("late ones, voice not known yet", .6, 1.0, True), ("quiet and quick ones", .12, .3, False)):
            ROOM.update(late=late, echo=echo); ns["wav_mine"] = lambda path, m=mine, **how: m
            ECHO.update(gain=None, twice=False); ECHO["ratios"].clear(); EAR["voice"] = None if mine else 6000; ns["VOICE"]["now"] = None
            if "wary" in ECHO: ECHO["wary"] = 1.0
            got.clear(); played.clear(); real = threading.Thread(target=ns["speak"], args=(SAY,), daemon=True); real.start(); wait(lambda: played, 10); time.sleep(22)
            n = sum(p > 0 for p in played); check(name + ": each sentence is said once, or one of them twice", n <= 3, n); check("   and nothing of it is taken for the user", got == [], got); print("      played %d sentences, stopped %d times" % (n, sum(p < 0 for p in played)), flush=True)
            ns["speaking"] and ns["speaking"].kill(); time.sleep(1.5)
        if "BARE_WORDS" in ns:
            root.after(0, box.end_call); time.sleep(1); box.chat_send = lambda *a: jobs.append(box.chat_entry.get()); ns["call_answer"] = lambda *a: jobs.append(a[0]); ECHO["asked"] = False
            box.chat_log = [{"kind": "reply", "text": "Stopped: your key has no budget left.", "who": None, "bad": True}]; root.after(0, box.spoken_request, "No."); time.sleep(1); check("a bare No to nothing starts no job", jobs == [], jobs)
            box.chat_log = [{"kind": "reply", "text": "Do you want me to go on?", "who": None, "bad": False}]; root.after(0, box.spoken_request, "Yes."); check("a yes to a question still counts", wait(lambda: jobs, 4), jobs)
    except Exception:
        import traceback; check("ran through", False, traceback.format_exc())
    print("%d/%d END" % (sum(ok), len(ok)), flush=True); os._exit(0)
Box = ns["AnswerBox"]; ns["box_ref"] = []; orig = Box.__init__
def init(self, *a, **k): orig(self, *a, **k); ns["box_ref"].append(self)
Box.__init__ = init
threading.Thread(target=drive, daemon=True).start(); ns["main"]()
