import os, time, threading, wave, array, subprocess, ctypes as real_ctypes, re
src = open(r"Z:\home\user\sayace\screen_answer.pyw", encoding="utf-8").read()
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
def drive():
    try:
        lines = {k: say(k) for k in ("Hey Ace, can you tell me", "what the capital of France is?", "Mute.", "Open the calculator for me please.", "Unmute.", "Hang up.", "Hey Ace.", "What is seven times eight?")}
        time.sleep(2); box = ns["box_ref"][0]; root = box.root; steady(box); o["voice_reply"] = False; o["calls"] = True; o["pause"] = 2.5; o["wake"] = True; o["safe"] = False; o["wake_ears"] = "whisper"; o["job_ears"] = True
        got = []; heard_at = []; box.heard = lambda w, failed=False: (got.append(w), heard_at.append(time.time()))
        ns["set_wake"](True); time.sleep(1.5)
        def wait(f, sec=12):
            e = time.time() + sec
            while time.time() < e and not f(): time.sleep(0.05)
            return f()
        t = time.time(); end = mic.play(lines["Hey Ace, can you tell me"]); 
        end2 = mic.play(lines["what the capital of France is?"], end + 1.7)
        opened = wait(lambda: CALL["on"], 10); print("   call opened %.1fs after the name was said" % (time.time() - t - 0.8), flush=True)
        check("saying the name opens the call by itself", opened)
        wait(lambda: got, 14); text = got[0] if got else ""; print("   heard:", repr(text), " answered %.1fs after the last word" % ((heard_at[0] if got else 0) - end2), flush=True)
        check("a 1.7 s thinking pause does not cut the question", len(got) == 1 and "tell me" in text.lower() and "france" in text.lower(), got)
        check("it answers soon after the last word", got and 0.9 < heard_at[0] - end2 < 3.6, heard_at and heard_at[0] - end2)
        check("the window is up with its dots and buttons", box.call_panel and len(box.call_marks) == 3 and [b.cget("text") for b in box.call_row.winfo_children()] == ["Mute", "Voice off", "New chat", "Hang up"])
        ys = set(); time.sleep(.8)
        for _ in range(12): ys.add(round(box.call_dots.coords(box.call_marks[0])[1])); time.sleep(0.06)
        check("dots are still when nobody talks", len(ys) == 1, ys); ys = set(); mic.play(say("Never mind.")); time.sleep(.35)
        for _ in range(10): ys.add(round(box.call_dots.coords(box.call_marks[0])[1])); time.sleep(0.06)
        time.sleep(4); check("dots bounce while it hears you", len(ys) >= 3, ys)
        got.clear(); mic.play(lines["What is seven times eight?"]); wait(lambda: got, 12)
        check("no name needed for the next thing", got and "seven" in got[0].lower() or (got and "7" in got[0]), got)
        got.clear(); mic.play(lines["Mute."]); check("mute by voice", wait(lambda: CALL["muted"], 8))
        time.sleep(0.8); mic.play(lines["Open the calculator for me please."]); time.sleep(6.5); check("muted: what is said is not acted on or shown", got == [] and box.call_text.cget("text") in ("", "Say unmute, or press it."), (got, box.call_text.cget("text")))
        mic.play(lines["Unmute."]); check("unmute by voice", wait(lambda: not CALL["muted"], 8))
        time.sleep(0.8); mic.play(lines["Hang up."]); check("hang up by voice", wait(lambda: not CALL["on"], 8) and wait(lambda: box.call_panel is None, 2))
        got.clear(); time.sleep(0.8); mic.play(lines["Open the calculator for me please."]); time.sleep(6.5); check("after hanging up nothing is acted on", got == [] and not CALL["on"], got)
        mic.play(lines["Hey Ace."]); check("the name alone calls again", wait(lambda: CALL["on"] and box.call_panel, 8))
        # half a sentence spoken, then hung up: dropped
        mic.play(lines["Open the calculator for me please."]); time.sleep(3.2); root.after(0, box.end_call); time.sleep(4); check("words said just before hanging up are dropped", got == [], got)
        # quiet time-out
        ns["CALL_IDLE"] = 3.0; root.after(0, box.start_call); time.sleep(6.5); check("a quiet call ends by itself", not CALL["on"]); ns["CALL_IDLE"] = 30.0
        # the chat side, with the real small model
        del box.heard; o["quiet_until"] = 0; box.chat_log[:] = []
        root.after(0, box.start_call); time.sleep(1.0); t = time.time(); root.after(0, lambda: box.call_said(CALL["id"], "what is the capital of France"))
        wait(lambda: box.chat_log and box.chat_log[-1]["kind"] == "reply", 20); print("   quick answer in %.1fs: %r" % (time.time() - t, box.chat_log[-1].get("text")), flush=True)
        check("a plain question is answered without starting a job", "Paris" in box.chat_log[-1].get("text", "") and not ns["auto_running"])
        jobs = []; box.start_task = lambda *a, **k: jobs.append(a[0])
        root.after(0, lambda: box.call_said(CALL["id"], "click the blue button on the left")); time.sleep(1.5); check("something to do becomes a job", jobs == ["click the blue button on the left"], jobs)
        n = len(box.chat_log); root.after(0, lambda: box.call_said(CALL["id"], "start a new chat")); time.sleep(1.0); check("new chat by voice", box.chat_log == [] and CALL["on"], (n, len(box.chat_log)))
        ns["busy"].set(); root.after(0, lambda: box.call_said(CALL["id"], "click the red one")); time.sleep(0.6); held = list(jobs); ns["busy"].clear(); time.sleep(1.0)
        check("said while busy: kept, then answered", len(held) == 1 and len(jobs) == 2, (held, jobs))
        box.voice_hud(); r = ns["CALL_WINDOW"]; root.after(0, box.end_call); time.sleep(0.5)
        check("window state cleaned up", r["open"] is False and box.call_panel is None)
    except Exception:
        import traceback; print("FAIL driver", traceback.format_exc(), flush=True)
    print("%d/%d" % (sum(ok), len(ok)), flush=True); os._exit(0)
Box = ns["AnswerBox"]; ns["box_ref"] = []
orig = Box.__init__
def init(self, *a, **k): orig(self, *a, **k); ns["box_ref"].append(self)
Box.__init__ = init
threading.Thread(target=drive, daemon=True).start()
ns["main"]()
