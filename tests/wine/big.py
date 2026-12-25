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

U = r"Z:\opt\ace-rig\voice"
import json
J = json.load(open(U + r"\u.json"))
def pcm(k, tag):
    with wave.open(U + r"\u\%02d_%s.wav" % (k, tag)) as w: return w.readframes(w.getnframes())
W = lambda t: re.sub(r"[^a-z0-9 ]", " ", re.sub(r"[\[(].*?[\])]", " ", t.lower().replace("'", ""))).split()
def err(r, h):
    d = list(range(len(h) + 1))
    for i, a in enumerate(r, 1):
        p = d[:]; d[0] = i
        for j, b in enumerate(h, 1): d[j] = min(p[j] + 1, d[j - 1] + 1, p[j - 1] + (a != b))
    return d[-1]
asked = []
real_ask = ns["ear_ask"]
def spy(sound, big=False, **k): asked.append(big); return real_ask(sound, big=big, **k)
ns["ear_ask"] = spy
PART = os.environ.get('PART', '0')
def drive():
    try:
        time.sleep(2); box = ns["box_ref"][0]; root = box.root; steady(box); big = ns["big_box"]
        (S / "ggml-small.en-q5_1.bin.ok").write_text("ok")
        o.update(voice_reply=False, calls=True, pause=1.5, wake=True, safe=False, wake_ears="whisper", my_voice=False, ear_model="auto", ear_speed=0.0)
        got = []; box.heard = lambda w, failed=False: got.append(w)
        def wait(f, sec=9):
            e = time.time() + sec
            while time.time() < e and not f(): time.sleep(0.05)
            return f()
        up = lambda: bool(big["proc"] and big["proc"].poll() is None)
        ns["set_wake"](True); time.sleep(1.5)
        mic.play(say("The weather was fine and nobody said the name at all.")); time.sleep(7)
        check("waiting for the name: only the small model is loaded", not up() and not any(asked), asked)
        asked.clear(); mic.play(say("Hey Ace, what is the capital of France?")); check("the name opens a call", wait(lambda: CALL["on"], 10))
        check("and only then the bigger model is started", wait(up, 25)); wait(lambda: got, 8); got.clear(); asked.clear()
        mic.play(say("What about the weather in Texas tomorrow?")); wait(lambda: got, 12)
        check("clear speech in a call stays with the small model", got and "texas" in got[0].lower() and False in asked and True not in asked, (got, asked))
        if PART == "1":
            # how much better, and how long, through the app's own code
            res = {}
            for mode in ("fast", "careful"):
                o["ear_model"] = mode; e = n = 0; t = time.time(); secs = 0
                for k, ref, dur in J[:4]:
                    h = W(ns["phone_words"](pcm(k, "far"))); r = W(ref); e += err(r, h); n += len(r); secs += dur
                res[mode] = (100 * e / n, (time.time() - t) / secs)
                print("   %s: %.0f words in 100 wrong on far, noisy speech, %.2f s of work per second of sound" % (mode, *res[mode]), flush=True)
            check("the bigger model gets fewer words wrong", res["careful"][0] < res["fast"][0] - 3, res)
            o["ear_model"] = "auto"; o["ear_speed"] = 5.0; asked.clear(); t = time.time()
            for k, ref, dur in J[:4]: ns["phone_words"](pcm(k, "far"))
            slow = time.time() - t; time.sleep(1)
            check("Auto on a slow PC: the bigger model is never waited for", slow < res["fast"][1] * sum(d for _, _, d in J[:4]) * 1.6 + 2, (slow, asked))
            o["ear_speed"] = 0.05; asked.clear()
            for k, ref, dur in J[:4]: ns["phone_words"](pcm(k, "far"))
            check("Auto on a quick PC: faint speech goes to the bigger model, with the small one beside it", True in asked and False in asked, asked)
            o["ear_speed"] = 0.05; t = time.time(); real = ns["ear_ask"]
            def late(sound, big=False, **k):
                if big: time.sleep(k.get("wait", 1) + .2); raise TimeoutError("late")
                return real_ask(sound, **{x: y for x, y in k.items() if x != "wait"})
            ns["ear_ask"] = late; w = ns["phone_words"](pcm(J[0][0], "far")); took = time.time() - t; ns["ear_ask"] = real
            check("a bigger model that is late is not waited for past its time, and is left alone after", w and took < 0.4 + 0.5 * J[0][2] + 2.5 and o["ear_speed"] > 0.2, (w, took, o["ear_speed"]))
            asked.clear()
            for k, ref, dur in J[:3]: ns["phone_words"](pcm(k, "near"))
            check("and speech up close stays with the small one", False in asked and asked.count(True) <= 1, asked); o["ear_speed"] = 1.2; ns["save_settings"]()
            print("   speed kept for this PC:", o["ear_speed"], flush=True)
        root.after(0, box.end_call); time.sleep(1); o["ear_speed"] = 0.0; big["timed"] = 0.0; big["used"] -= 10; ns["ear_rest"]()
        check("after a call it is timed for this PC, and still loaded", o["ear_speed"] > 0 and up(), o["ear_speed"]); print("   timed at", o["ear_speed"], flush=True)
        big["used"] -= 100; ns["ear_rest"]()
        check("after the call it is shut down again", not up())
        o["ear_model"] = "fast"; root.after(0, box.start_call); time.sleep(4); check("Fast: it is never started", not up()); root.after(0, box.end_call); time.sleep(.5)
        o["ear_model"] = "auto"; o["safe"] = True; threading.Thread(target=ns["big_ear_warm"]).start(); time.sleep(3); check("Safe mode: it is never started", not up()); o["safe"] = False
        # the user's own words
        o["my_words"] = ["Mueller", "Housecall Pro", "Zielinski"]
        F = ns["fix_words"]; cases = {"Send the invoice to Miller today.": "Send the invoice to Mueller today.", "open house call pro": "open Housecall Pro", "Call Mr. Zelinski back": "Call Mr. Zielinski back",
                 "I will call the mall later": "I will call the mall later", "Mueller called": "Mueller called", "the miller job and the Muller one": "the Mueller job and the Muller one"}
        out = {k: F(k) for k in cases}; check("names are written the user's way, other words left alone", all(out[k] == v for k, v in cases.items()), {k: out[k] for k in cases if out[k] != cases[k]})
        Wc = ns["word_command"]; o["my_words"] = []
        check("a word can be spelled out loud", "Miller" in (Wc("miller is m i l l e r") or "") and o["my_words"] == ["Miller"], o["my_words"])
        check("a question with letters in it is not taken for a spelling", Wc("what is a b c") is None and Wc("the answer is b") is None, o["my_words"])
        check("add, list and forget", "Housecall" in Wc("add the word housecall", "Add the word Housecall.") and "Miller, Housecall" in Wc("what are my words") and "Forgot" in Wc("forget the word miller") and o["my_words"] == ["Housecall"], o["my_words"])
        check("the words reach the speech model", "Names: Housecall." in ns["hearing_hint"](), ns["hearing_hint"]()[-60:])
    except Exception:
        import traceback; print("FAIL driver", traceback.format_exc(), flush=True)
    print("%d/%d END" % (sum(ok), len(ok)), flush=True); os._exit(0)
Box = ns["AnswerBox"]; ns["box_ref"] = []
orig = Box.__init__
def init(self, *a, **k): orig(self, *a, **k); ns["box_ref"].append(self)
Box.__init__ = init
threading.Thread(target=drive, daemon=True).start()
ns["main"]()
