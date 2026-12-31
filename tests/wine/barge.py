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
    try:
        lines = {k: say(k) for k in ("Wait, what about tomorrow?", "Stop.", "Can you open the calculator?", "What is the biggest city", "in the state of Texas?", "What is seven times eight?")}
        time.sleep(2); box = ns["box_ref"][0]; root = box.root; steady(box); o.update(voice_reply=True, calls=True, pause=2.5, wake=False, safe=False, wake_ears="whisper", job_ears=True, follow_up=True, quiet_until=0)
        got = []; at = []; real_heard = box.heard; box.heard = lambda w, failed=False: (got.append(w), at.append(time.time()))
        def wait(f, sec=12):
            e = time.time() + sec
            while time.time() < e and not f(): time.sleep(0.03)
            return f()
        quiet = lambda: wait(lambda: not ns["ace_talking"](), 25)
        ns["hear_here"]; threading.Thread(target=ns["ear_ready"], daemon=True).start(); root.after(0, box.start_call); time.sleep(2.5)
        if os.environ.get("PART") != "2":
            # 1. its own voice alone never stops it
            ns["speak"](LONG); time.sleep(1); wait(lambda: played, 10); n = stop["n"]; quiet(); time.sleep(2.5)
            check("its own voice from the speakers does not stop it or get answered", stop["n"] == n and got == [], (stop["n"] - n, got, ECHO["gain"]))
            # 2. talked over
            ns["speak"](LONG); time.sleep(2.5); wait(lambda: ns["echo_now"]() > .02, 5); time.sleep(.6); t = time.time(); n = stop["n"]; end = mic.play(lines["Wait, what about tomorrow?"]); wait(lambda: stop["n"] > n, 4); print("   stopped after %.2fs" % (time.time() - t), flush=True)
            check("it stops when talked over", stop["n"] > n and time.time() - t < .8); wait(lambda: got, 9); check("and hears what was said, whole", len(got) == 1 and "tomorrow" in got[0].lower() and "about" in got[0].lower(), got); check("answered soon", at and at[0] - end < 3.5, at and at[0] - end)
            # 3. "stop" said over it
            got.clear(); time.sleep(.5); ns["speak"](LONG); time.sleep(3); n = stop["n"]; mic.play(lines["Stop."]); check("one word is enough", wait(lambda: stop["n"] > n, 3)); time.sleep(3); wait(lambda: not hearing["now"] and time.time() - hearing["last"] > 1.5, 12)  # (the word itself is dealt with first)
            # 4. headphones: no echo at all
            got.clear(); ROOM["echo"] = 0.0; ns["speak"](LONG); time.sleep(2.5); n = stop["n"]; mic.play(lines["Can you open the calculator?"]); check("with headphones too", wait(lambda: stop["n"] > n, 2) and wait(lambda: got, 9) and "calculator" in got[0].lower(), got); ROOM["echo"] = 0.3
        if os.environ.get("PART") == "1": [print("%d/%d END" % (sum(ok), len(ok)), flush=True), os._exit(0)]
        # 5. goes on after a pause, while the first half is being answered: put together
        del box.heard; asked = []
        def slow(words, context, call, room=False): asked.append(words); time.sleep(4 if len(asked) == 1 else .3); ns["events"].put(("call_answer", (call, words, "Houston." if len(asked) > 1 else "New York.")))
        ns["call_answer"] = slow; box.chat_log = []; ns["ECHO"]["said"].clear(); time.sleep(1); e1 = mic.play(lines["What is the biggest city"]); wait(lambda: asked, 9); mic.play(lines["in the state of Texas?"])
        wait(lambda: len(box.chat_log) >= 2, 14); time.sleep(4); replies = [i.get("text") for i in box.chat_log]; check("going on after a long pause: answered once, as one question", len(asked) == 2 and "city" in asked[1] and "Texas" in asked[1] and replies[-1] == "Houston." and "New York." not in replies, (asked, replies))
        # 6. thirty seconds of quiet and still there; words after it are heard
        quiet(); got.clear(); box.heard = lambda w, failed=False: got.append(w); t0 = time.time(); time.sleep(26); mic.play(lines["What is seven times eight?"]); check("still listening after 26 quiet seconds", CALL["on"] and wait(lambda: got, 9) and re.search("seven|7", got[0].lower()), got)
        root.after(0, box.end_call); time.sleep(1.5)
        # 7. tap the Talk key and speak at once
        got.clear(); root.after(0, box.start_listening); t = time.time(); time.sleep(.12); mic.play(lines["What is seven times eight?"]); check("a tap on Talk opens a call", wait(lambda: CALL["on"] and box.call_panel, 3)); print("   open after %.2fs" % (time.time() - t), flush=True)
        check("and nothing said straight away is lost", wait(lambda: got, 9) and re.search(r"what.*(seven|7)", got[0].lower()), got); got.clear(); mic.play(lines["Can you open the calculator?"]); check("it goes on listening", wait(lambda: got, 9), got)
        root.after(0, box.end_call); time.sleep(1.5)
        # 8. outside a call: talked over while it says an answer
        box.voice_job = False; o["calls"] = False; ns["speak"](LONG); time.sleep(.8); root.after(0, box.listen_after); time.sleep(3); got.clear(); n = stop["n"]; mic.play(lines["Wait, what about tomorrow?"]); check("outside a call it can be talked over too", wait(lambda: stop["n"] > n, 2) and wait(lambda: got, 12) and "tomorrow" in str(got[0]).lower(), got)
    except Exception:
        import traceback; check("ran through", False, traceback.format_exc())
    print("%d/%d END" % (sum(ok), len(ok)), flush=True); os._exit(0)
Box = ns["AnswerBox"]; ns["box_ref"] = []; orig = Box.__init__
def init(self, *a, **k): orig(self, *a, **k); ns["box_ref"].append(self)
Box.__init__ = init
threading.Thread(target=drive, daemon=True).start(); ns["main"]()
