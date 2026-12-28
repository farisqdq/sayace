# "Help me plan my essay" and "test my microphone" in the real app: typed, in a call and from the phone. The outline is a real Word file.
import os, sys; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import zipfile, random
from j_lib import *

SAID, MODEL = [], {"say": ""}
class Fake(ns["Spoken"]):
    def __init__(s, text): super().__init__(); s.end = time.time() + .4; s.left = []
    def poll(s): return 0 if s.stopped or time.time() >= s.end else None
    def kill(s): s.stopped = True
    def add(s, text): SAID.append(text); return True
def speak_here(text, more=False): SAID.append(text); return Fake(text)
class Mic:
    """A microphone: silent, then Ace's own voice at `mine`, then the user at `yours`."""
    room, mine, yours, opened, closed = 60, 500, 9000, 0, 0
    def __init__(s, name): Mic.opened += 1; s.t0 = time.time()
    def listen(s):
        level = Mic.mine if ns["ace_talking"]() else Mic.yours if any("Now you" in x for x in SAID) or not ns["options"]["voice_reply"] else Mic.room
        return time.time() - s.t0, int(level * random.uniform(.8, 1)) if level else 0
    def since(s, at): return b"\x01\x02" * 16000
    def close(s): Mic.closed += 1
ns.update(speech_ready=lambda: True, speak_here=speak_here, big_ear_warm=lambda: None, voice_for=lambda *a: "x", open_microphone=Mic, microphone_name=lambda: "Desk Mic", microphones=lambda: ["Desk Mic", "Headset"],
          hear=lambda path: "the quick brown fox jumped over the lazy dog", short_text=lambda ask, small=True: MODEL["say"], look_text=lambda ask, png: "NONE", front_page_words=lambda: None, mic_open=lambda *a, **k: None)
os.environ["USERPROFILE"] = str(ns["DATA_DIR"] / "home"); MADE = ns["DATA_DIR"] / "made"; MADE.mkdir(parents=True, exist_ok=True); ns["made_folder"] = lambda: MADE; OPENED = []; ns["os"].startfile = lambda path: OPENED.append(str(path))

ns["wake_loop"] = lambda running, call=False: running.wait()  # (there is no microphone here, and a call without one ends by itself)

def drive(box):
    o = ns["options"]; o.update(provider="claude", wake=False, calls=True, voice_reply=True, reminders=[], suggest=False, quiet_until=0); ns["provider"] = "claude"; ESSAY, QUIZ, CALL = ns["ESSAY"], ns["QUIZ"], ns["CALL"]
    for p in MADE.glob("*"): p.unlink()
    ns["ESSAY_FILE"].unlink(missing_ok=True)
    def ui(f):
        out, done = [], threading.Event(); box.root.after(0, lambda: (out.append(f()), done.set())); done.wait(15); return out[0] if out else None
    def wait(f, sec=8):
        end = time.time() + sec
        while time.time() < end and not f(): time.sleep(.03)
        return f()
    def typed(t): ui(lambda: (box.open_chat(), box.chat_entry.delete(0, "end"), box.chat_entry.insert(0, t), box.chat_send()))
    def replies(): return [i.get("text", "") for i in box.chat_log if i["kind"] == "reply"]
    def answers(t, part, how=typed): n = len(replies()); how(t); return wait(lambda: any(part in r for r in replies()[n:]), 8)
    ui(lambda: box.chat_log.clear())
    check("typed: it asks what it is about", answers("help me plan my essay", "What's the essay about?"), replies()[-2:])
    check("the topic, then the first question", answers("Why school should start later", "main point"), replies()[-2:]); check("and typed, nothing is read out", not any("main point" in x for x in SAID) or not o["voice_reply"], SAID)
    check("an answer brings the next", answers("Open the doors at nine, because nobody can sleep before eleven.", "first reason"), replies()[-2:])
    check("one that sounds like a job is still an answer", answers("Search any classroom and half of them are asleep in there.", "What backs that up?"), replies()[-2:]); check("no job was started", not ns["auto_running"] and not asked_ai, asked_ai[:1])
    # on in a call
    ui(lambda: box.start_call() if not CALL["on"] else None); wait(lambda: CALL["on"], 5); CALL["voice"] = True; time.sleep(1); SAID.clear()
    say = lambda t: ui(lambda: box.heard(t))
    spoken = lambda t, part: (SAID.clear(), say(t), wait(lambda: any(part in x for x in SAID), 8))[2]; ended, real_end = [], box.end_call; box.end_call = lambda *a, **k: ended.append(a) or real_end(*a, **k)
    check("spoken in a call: the next question is said", spoken("My chemistry class has a test at eight every week.", "another reason"), SAID)
    check("no, and yes, are answers too", answers("No.", "Give", say) or len(ESSAY["log"]) >= 4 or wait(lambda: len(ESSAY["log"]) >= 4, 3), (ESSAY["log"], replies()[-2:]))
    check("a long wait does not end the call", ns["essay_mine"]()); CALL["active"] = time.time() - 50; time.sleep(1.5); check("   (50 seconds of thinking)", CALL["on"], ended); CALL["active"] = time.time()
    check("stop ends the questions", spoken("stop", "carry on with my essay") and not QUIZ["on"], SAID); check("the answers are kept, and not in plain text", ns["ESSAY_FILE"].exists() and b"chemistry" not in ns["ESSAY_FILE"].read_bytes())
    ui(lambda: box.end_call() if CALL["on"] else None); ESSAY.update(log=[], prompt="", asked=""); time.sleep(.5)
    # from the phone, after a restart
    ns["PORTAL"].update(inside=True); check("carried on from the phone", answers("carry on with my essay", "answers so far", lambda t: ui(lambda: box.phone_said(t, False))), replies()[-2:])
    MODEL["say"] = '{"parts": [{"kind": "point", "lines": [1]}, {"kind": "reason", "lines": [2, 3]}]}'
    check("done, from the phone", answers("I'm done", "Your outline is done", lambda t: ui(lambda: box.phone_said(t, False))), replies()[-2:]); ns["PORTAL"].update(inside=False)
    files = list(MADE.glob("*.docx")); check("one Word file, named after the topic, not opened on the PC", len(files) == 1 and files[0].stem == "Outline - Why school should start later" and not OPENED, (files, OPENED))
    with zipfile.ZipFile(files[0]) as pack: words = pack.read("word/document.xml").decode()
    check("with what was said in it", "Search any classroom and half of them are asleep in there." in words and "My chemistry class has a test at eight" in words, words[:300]); check("and nothing is kept after that", not ns["ESSAY_FILE"].exists() and not ESSAY["log"])
    # the microphone
    SAID.clear(); check("the microphone test, typed", answers("test my microphone", "Microphone: Desk Mic") or wait(lambda: any("Microphone: Desk Mic" in r for r in replies()), 25), replies()[-1:])
    last = replies()[-1]; check("what it found", "loud and clear" in last and "well below yours" in last and "the quick brown fox" in last and "It all looks good" in last, last); check("only the advice is said, not the list", not any("Desk Mic" in x for x in SAID), SAID[-2:])
    check("the microphone is let go", Mic.opened == Mic.closed and not ns["mic_busy"].is_set(), (Mic.opened, Mic.closed)); check("the recording is gone", not (ns["DATA_DIR"] / "sa_test.wav").exists())
    ns["problem_report"](); report = max(MADE.glob("Ace problem report*"), key=lambda p: p.stat().st_mtime).read_text(encoding="utf-8"); check("a report has the numbers and not the words", "last microphone test: 0 minutes ago" in report and "quick brown fox" not in report.split("last microphone test")[1][:400], report[report.find("echo gain"):][:300])
    Mic.mine = 8500; SAID.clear(); n = len(replies()); typed("can you test my mic"); time.sleep(2); check("turned down speakers are the advice when Ace is as loud as the user", wait(lambda: any("Turn your speakers down" in r for r in replies()[n:]), 25), replies()[-1:])
    SAID.clear(); n = len(replies()); typed("test my mic"); wait(lambda: any("Now you" in x for x in SAID), 15); time.sleep(.5); ns["voice_cancel"].set(); check("Esc ends it", wait(lambda: any("I stopped the test" in r for r in replies()[n:]), 5), replies()[-1:])
    Mic.mine = 500; time.sleep(1); ui(lambda: box.start_call() if not CALL["on"] else None); wait(lambda: CALL["on"], 5); CALL["voice"] = True; time.sleep(1); SAID.clear(); ui(lambda: box.heard("Test my microphone."))
    check("in a call too, said aloud, and the call goes on", wait(lambda: any("It all looks good" in x for x in SAID), 25) and CALL["on"], (SAID, CALL["on"], ended)); time.sleep(1); ui(lambda: box.end_call() if CALL["on"] else None); time.sleep(1)
    ns["PORTAL"].update(inside=True); check("from the phone it says to ask at the PC", answers("test my microphone", "ask me there", lambda t: ui(lambda: box.phone_said(t, False))), replies()[-1:]); ns["PORTAL"].update(inside=False)
    finish()
start(drive)
