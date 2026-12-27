# "Talk key: hold while talking" on the PC, under Wine: a made-up microphone and a made-up key, the real call and listening code.
import os, time, threading, json, wave
ns = {"__name__": "sa"}; exec(compile(open(os.environ["APP"], encoding="utf-8").read(), "screen_answer", "exec"), ns)
for n in ("extension_server", "launcher_watch", "door_watch", "wake_watch"): ns[n] = lambda *a, **k: None
ok = []
def check(name, good, extra=""): ok.append(bool(good)); print(("PASS " if good else "FAIL ") + name, "" if good else ascii(extra)[:400], flush=True)
class Talk:
    def ask(s, message, model, timeout, on=None): return {"result": "Fine."}
    def rest(s): pass
    def close(s): pass
ns["claude_talk"] = Talk(); ns["claude_warm_ok"] = lambda: True; ns["find_claude"] = lambda: "claude"; ns["claude_talk_ready"] = lambda *a: None; ns["chat_name"] = lambda *a: None
KEY = [False]; LOUD = [False]
ns["talk_key_down"] = lambda: KEY[0]
class Mic:
    def __init__(s): s.opened = s.start = time.time()
    def listen(s):
        now = time.time() - s.start
        return now, (8000 if LOUD[0] and int(now * 20) % 6 else 60)
    def stop(s): pass
    def close(s): pass
    def go_on(s, at): s.start = time.time()
    def since(s, at): return bytes(32000)
    def save(s, path):
        with wave.open(str(path), "wb") as w: w.setnchannels(1); w.setsampwidth(2); w.setframerate(16000); w.writeframes(b"\x00\x20\x00\xe0" * int(8000 * (time.time() - s.start + 1)))
    @property
    def fresh(s): return time.time()
ns["open_microphone"] = lambda name: Mic()
ns["ear_words"] = lambda *a, **k: "what is the weather like"
def drive():
    try:
        e = time.time() + 40
        while not ns["box_ref"] and time.time() < e: time.sleep(.2)
        time.sleep(2); box = ns["box_ref"][0]; root = box.root; o = ns["options"]; CALL = ns["CALL"]
        o.update(voice_reply=False, calls=True, wake=False, safe=False, follow_up=False, quiet_until=0, my_voice=False, local_model="", talk_key="hold")
        def wait(f, sec=12):
            e = time.time() + sec
            while time.time() < e and not f(): time.sleep(.01)
            return f()
        def press(): root.after(0, lambda: box.handle("talk", None))
        said = []; real = box.call_said
        box.call_said = lambda call, words: (said.append((time.time(), words)), real(call, words))
        KEY[0] = True; press(); check("pressing opens the call", wait(lambda: CALL["on"], 8))
        time.sleep(1.2); press()   # the key repeating while it is held
        LOUD[0] = True; time.sleep(.8); LOUD[0] = False; time.sleep(2.5)
        check("a long pause while held does not send it", not said, said)
        check("and the key repeating did not hang up", CALL["on"])
        LOUD[0] = True; time.sleep(.8); LOUD[0] = False; time.sleep(.2); t = time.time(); KEY[0] = False
        check("letting go sends what was said", wait(lambda: said, 8), said)
        if said: print("   let go to the words reaching the call: %.2fs" % (said[0][0] - t), flush=True)
        time.sleep(1.5); check("the call stays open for the answer", CALL["on"] and len(said) == 1, said)
        press(); check("a quick tap in a call still hangs up", wait(lambda: not CALL["on"], 4))
        time.sleep(1)
        KEY[0] = True; press(); wait(lambda: CALL["on"], 8); time.sleep(1.5); KEY[0] = False
        check("held and let go with nothing said: the call closes again", wait(lambda: not CALL["on"], 6))
        time.sleep(1)
        KEY[0] = True; press(); wait(lambda: CALL["on"], 8); time.sleep(.1); KEY[0] = False; time.sleep(2)
        check("a quick tap opens a call that stays open", CALL["on"])
        said.clear(); time.sleep(.5); LOUD[0] = True; time.sleep(.8); LOUD[0] = False
        check("and in it a pause ends the sentence as before", wait(lambda: said, 8), said)
        time.sleep(1.5); said.clear(); KEY[0] = True; press(); time.sleep(.8)
        check("held in an open call: it does not hang up", CALL["on"])
        LOUD[0] = True; time.sleep(.8); LOUD[0] = False; time.sleep(2); check("and waits while held", not said, said); KEY[0] = False
        check("then sends on letting go", wait(lambda: said, 8), said); check("call still open", CALL["on"])
        o["talk_key"] = "press"; time.sleep(1.5); press(); check("press once setting: a press hangs up as before", wait(lambda: not CALL["on"], 4))
    except Exception:
        import traceback; check("ran through", False, traceback.format_exc())
    print("%d/%d END" % (sum(ok), len(ok)), flush=True); os._exit(0)
Box = ns["AnswerBox"]; ns["box_ref"] = []; orig = Box.__init__
def init(self, *a, **k): orig(self, *a, **k); ns["box_ref"].append(self)
Box.__init__ = init
threading.Thread(target=drive, daemon=True).start(); ns["main"]()
