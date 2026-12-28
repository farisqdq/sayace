"""A reply in a call at the PC is said while it is still being written, once, and stops when it is spoken over."""
import os, sys, time, threading, wave
APP = os.environ.get("APP") or os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(sys.argv[0])))), "screen_answer.pyw")
ns = {"__name__": "sa"}
exec(compile(open(APP, encoding="utf-8").read(), "screen_answer", "exec"), ns)
ok, played, start = [], [], [0.0]
def check(name, good, extra=""): ok.append(bool(good)); print(("PASS " if good else "FAIL ") + name, extra if not good else "", flush=True)
o, CALL, ECHO = ns["options"], ns["CALL"], ns["ECHO"]
class Sound:  # plays in real time, and can be cut off
    SND_FILENAME = SND_NODEFAULT = SND_PURGE = 1; SND_ASYNC, SND_NOSTOP = 2, 0
    cut = threading.Event()
    def PlaySound(s, path, how):
        if path is None: s.cut.set(); return
        with wave.open(path) as w: sec = w.getnframes() / w.getframerate()
        s.cut.clear(); played.append((round(time.time() - start[0], 2), round(sec, 2))); how & 2 or s.cut.wait(sec)  # (played in the background it returns at once)
ns["winsound"] = Sound()
o.update(voice_reply=True, quiet_until=0, local_model=""); ns["claude_warm_ok"] = lambda: True; ns["short_text"] = lambda p, *a, **k: "Short."; ns["provider"] = "claude"
events = []; real_put = ns["events"].put; ns["events"].put = lambda e, *a: events.append((round(time.time() - start[0], 2), e))
def ask(pieces, gap=.35, before=None):
    played.clear(); events.clear(); ECHO["said"].clear(); CALL.update(on=True, muted=False, voice=True, id=CALL["id"] + 1, parts=""); start[0] = time.time()
    def talk(message, model, wait, piece):
        for p in pieces: time.sleep(gap); piece(p)
        return {"result": "".join(pieces)}
    ns["claude_talk"].ask = talk
    if before: threading.Thread(target=before, daemon=True).start()
    ns["call_answer"]("how are you", "", CALL["id"])
    done = time.time() - start[0]; end = time.time() + 20
    while ns["ace_talking"]() and time.time() < end: time.sleep(.02)
    return done, [e for _, e in events if e[0] == "call_answer"]
said = lambda: " ".join(w for _, w in ECHO["said"])
try:
    ns["voice_ready"](); ns["speak_here"]("Okay.").thread.join(); time.sleep(1.1)
    done, got = ask(["Mount Kilimanjaro is the tallest one, ", "and most people ", "take six or seven days. ", "Going slower ", "makes it easier on your lungs."])
    check("it starts talking before the answer is written", played and played[0][0] < done - .5, (played, done)); print("      first words %.2f s, all written %.2f s, pieces %s" % (played[0][0], done, played), flush=True)
    check("all of it is said, once", said().count("kilimanjaro") == 1 and said().count("seven days") == 1 and said().count("lungs") == 1, said())
    check("the chat gets the whole answer, and it is not read out again", len(got) == 1 and got[0][1][2].startswith("Mount") and got[0][1][2].endswith("lungs.") and isinstance(got[0][1][2], ns["Unsaid"]), got)
    done, got = ask(["JO", "B"]); check("a job is not said aloud", not played and got[0][1][2] == "", (played, got))
    done, got = ask(["Yes."]); check("one short word: left to the usual way", not played and got[0][1][2] == "Yes." and not isinstance(got[0][1][2], ns["Unsaid"]), (played, got))
    def over(): time.sleep(1.6); ns["barge_in"]()
    done, got = ask(["Here is the first sentence of it, which is long. ", "Then the second one comes along. ", "And then a third one. ", "Finally the last."], gap=.5, before=over)
    n = len(played); time.sleep(1.5); check("spoken over: it stops, and what comes after is not said", n == 1 and len(played) == 1, played)
    left = " ".join(ECHO["left"]); check("but it is kept, in case it was only a noise", "first sentence" in left and "third" in left and "last" in left, ECHO["left"])
    def hang(): time.sleep(.9); CALL["on"] = False
    done, got = ask(["This is a sentence to begin with. ", "This one comes after they hung up. ", "And this."], gap=.6, before=hang); check("hung up: nothing more is said", "hung up" not in said(), said()); CALL["on"] = True
    o["voice_reply"] = False; done, got = ask(["This is a sentence to begin with. ", "And this."]); check("voice off: nothing is said", not played and str(got[0][1][2]).endswith("this."), (played, got)); o["voice_reply"] = True
    done, got = ask(["Two sentences come here together. Both are said. "], gap=.3); check("the voice still works after all that", said().count("both") == 1 and len(played) == 2, (said(), played))
    long = "This is one plain sentence about nothing much at all. " * 12; f = ns["spoken_form"](long); check("a long answer is cut short aloud", len(f) < 470 and f.endswith("The rest is on your screen."), len(f))
except Exception:
    import traceback; print("FAIL driver", traceback.format_exc(), flush=True); ok.append(False)
print("%d/%d END" % (sum(ok), len(ok)), flush=True); os._exit(0)
