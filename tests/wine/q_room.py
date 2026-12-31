# In a call: what is said to somebody else in the room is left alone. The real app, with a stand-in for Claude that says SKIP to the sentences in OTHER.
import os, sys; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from j_lib import *

SAID, JOBS, ASKS, WAIT = [], [], [], {"s": 0.0}
OTHER = {"open the door for me", "what do you want for dinner", "take the trash out", "did you feed the dog", "bring me my jacket", "take your plate to the kitchen", "move over a bit", "turn around so i can see", "open the window over there and turn around so i can see", "open the window over there", "find my homework file and take the trash out", "turn off the lights when you leave"}
class Talk:
    ready = [1]
    def ask(s, message, model, timeout, on=None, **k):
        text = json.loads(message)["message"]["content"][0]["text"]; words = text.rsplit("The user says: ", 1)[-1]; room = ns["ROOM_NOTE"] in text
        ASKS.append((words, room)); time.sleep(WAIT["s"]); plain = ns["say_plain"](words)
        answer = "SKIP" if room and plain in OTHER else "JOB" if re.match("open|write|find|take|bring|turn|move", plain) else "Paris it is." if "france" in plain else "Sure thing."
        for at in range(0, len(answer), 2): on and on(answer[at:at + 2])
        return {"result": answer}
    def rest(s): pass
ns["claude_talk"] = ns["claude_think"] = ns["claude_once"] = Talk()
class Fake(ns["Spoken"]):
    def __init__(s, text): super().__init__(); s.end = time.time() + .3; s.left = []
    def poll(s): return 0 if s.stopped or time.time() >= s.end else None
    def kill(s): s.stopped = True
    def add(s, text): SAID.append(text); return True
def speak_here(text, more=False): SAID.append(text); return Fake(text)
ns.update(speech_ready=lambda: True, speak_here=speak_here, big_ear_warm=lambda: None, voice_for=lambda *a: "x", tv_hush=lambda on: None)
ns["speak"] = lambda text, *a, **k: SAID.append(text)
ns["wake_loop"] = lambda running, call=False: running.wait()
real_quick = ns["quick_command"]; ns["quick_command"] = lambda said, *a, **k: None if re.match("(open|turn|move) ", said, re.I) else real_quick(said, *a, **k)  # (no app of that name is looked for here)

LOG = ns["DATA_DIR"] / "error.log"; OLD = LOG.stat().st_size if LOG.exists() else 0

def drive(box):
    o, CALL, ROOM = ns["options"], ns["CALL"], ns["ROOM"]
    o.update(provider="claude", wake=False, calls=True, voice_reply=True, suggest=False, quiet_until=0, room=True, guest=False, local_model="", talk_model="haiku", talk_language="en", read_back=False); ns["provider"] = "claude"
    box.start_task = lambda words, *a, **k: JOBS.append(words)
    def ui(f):
        out, done = [], threading.Event(); box.root.after(0, lambda: (out.append(f()), done.set())); done.wait(15); return out[0] if out else None
    def wait(f, sec=6):
        end = time.time() + sec
        while time.time() < end and not f(): time.sleep(.03)
        return f()
    def say(text, named=False, pause=True):
        """What ear_mind does: a look at the pause, then the whole of it."""
        if named: CALL["named"] = CALL["turns"] + 1
        if pause: ns["events"].put(("call_ahead", (CALL["id"], text))); time.sleep(.35)
        CALL["turns"] += 1; CALL["active"] = time.time(); ns["events"].put(("call_said", (CALL["id"], text)))
    def settled(): return wait(lambda: not box.call_thinking and not ns["busy"].is_set(), 6)
    def log(): return [i.get("text", "") for i in box.chat_log if i["kind"] in ("you", "reply")]
    def call():
        if CALL["on"]: ui(box.end_call)
        CALL["id"] += 1; ui(box.start_call); time.sleep(.3)
    def note(): return box.call_note
    ui(box.new_chat); call()

    say("Open the door for me."); check("the first thing said in a call is for Ace", wait(lambda: JOBS), JOBS); check("  and nobody was asked about it", not any(room for _w, room in ASKS), ASKS)
    JOBS.clear(); ASKS.clear(); SAID.clear(); had = log()
    say("Take the trash out."); check("said to somebody else: the window says so", wait(lambda: "Not for me, skipping" in note()), note()); time.sleep(.5)
    check("no job, no words, nothing in the chat", not JOBS and not SAID and log() == had, (JOBS, SAID, log()[-2:])); check("asked once, at the pause", len(ASKS) == 1 and ASKS[0][1], ASKS)
    check("the words are on show", "Take the trash out" in box.call_text.cget("text"), box.call_text.cget("text"))
    say("What do you want for dinner?"); check("a question to somebody else", wait(lambda: "skipping: What do you" in note()), note()); time.sleep(.4); check("  is not answered", not SAID and log() == had, SAID)
    say("What is the capital of France?"); check("then one for Ace is answered", wait(lambda: any("Paris" in s for s in SAID)) and any("Paris" in t for t in log()), SAID); check("  and the count starts again", settled() and ROOM["row"] == 0, ROOM)
    ASKS.clear(); JOBS.clear(); say("Write a poem about frogs."); check("something to do goes on as a job", wait(lambda: JOBS), JOBS); check("  asked once", len(ASKS) == 1, ASKS); settled()

    JOBS.clear(); say("Bring me my jacket."); wait(lambda: "skipping" in note()); say("Bring me my jacket."); check("said twice: done after all", wait(lambda: JOBS), (JOBS, note()))
    JOBS.clear(); say("Did you feed the dog?"); wait(lambda: "skipping" in note()); say("I was talking to you."); check("I was talking to you: that is answered", wait(lambda: any("feed the dog" in t for t in log())), log()[-3:])
    settled(); JOBS.clear(); ASKS.clear(); say("Open the door for me.", named=True); check("with the name it is always done", wait(lambda: JOBS) and not any(r for _w, r in ASKS), (JOBS, ASKS))
    JOBS.clear(); say("Take the trash out."); check("  and the one after it is asked about", wait(lambda: "skipping" in note()) and not JOBS, note())
    ui(lambda: box.chat_say("Which one do you want?")); ASKS.clear(); say("Open the door for me."); check("an answer to Ace's question is for Ace", wait(lambda: JOBS), (JOBS, note())); ui(lambda: box.chat_say("Okay."))

    # going on after a pause, while it is still thinking who that was for
    JOBS.clear(); settled(); time.sleep(.4); WAIT["s"] = .9; say("Open the window over there", pause=False); time.sleep(.4); say("and turn around so I can see.", pause=False); check("two halves are one sentence", wait(lambda: "turn around" in note() and "skipping" in note(), 8), (note(), ASKS[-2:]))
    time.sleep(1); check("  and nothing was started", not JOBS, JOBS); WAIT["s"] = 0.0
    # what was for Ace is never lost to what is said after it
    settled(); time.sleep(.4); JOBS.clear(); ROOM["row"] = 0; ROOM["skipped"].clear(); WAIT["s"] = .8; say("Find my homework file.", pause=False); time.sleep(.3); say("and take the trash out", pause=False); check("one for Ace, then one for somebody else: the first is done", wait(lambda: JOBS, 8) and JOBS == ["Find my homework file."], (JOBS, note(), ASKS[-2:]))
    settled(); time.sleep(.4); JOBS.clear(); say("Find my homework file.", pause=False); time.sleep(.3); say("That's all.", pause=False); check("that's all right after it does not lose it", wait(lambda: JOBS, 5) and CALL["on"], (JOBS, note()))
    settled(); time.sleep(.4); JOBS.clear(); say("Find my homework file.", pause=False); time.sleep(.3); say("Never mind.", pause=False); time.sleep(2); check("never mind right after it calls it off", not JOBS and "left it" in note(), (JOBS, note())); check("  and it is not waiting any more", not box.call_thinking)
    JOBS.clear(); say("Find my homework file.", pause=False); time.sleep(.3); ui(lambda: box.call_press("hang up")); check("hang up right after it: still done", wait(lambda: JOBS, 5) and not CALL["on"], JOBS); JOBS.clear(); call(); ROOM["first"] = False
    WAIT["s"] = 0.0; ns["EAR"]["loud_at"] = time.time() + 30; began = time.time(); say("Find my homework file.", pause=False); check("a noisy room does not hold it up", wait(lambda: JOBS, 6) and time.time() - began < 2.6, (JOBS, time.time() - began)); ns["EAR"]["loud_at"] = 0.0
    JOBS.clear(); settled(); ROOM["sure"].append(("take the trash out", time.time() - 300)); box.call_queue.append("take the trash out"); check("said with the name and kept waiting for minutes: still done", wait(lambda: JOBS), (JOBS, note())); JOBS.clear(); ROOM["sure"].clear()
    ns["claude_talk"].ready = [1]; WAIT["s"] = 4.0; ROOM["skipped"].clear(); began = time.time(); say("Turn off the lights when you leave.", pause=False); check("no answer in time: it is done", wait(lambda: JOBS, 6) and time.time() - began < 3.6, (JOBS, time.time() - began)); WAIT["s"] = 0.0; time.sleep(2)

    # three in a row
    settled(); ROOM["skipped"].clear(); ROOM["row"] = 0
    for text in ("Take your plate to the kitchen.", "Move over a bit."): say(text); wait(lambda: text[:12] in note() and "skipping" in note()); time.sleep(.2)
    check("two in a row: still on", CALL["on"]); say("Turn around so I can see."); check("the third hangs up", wait(lambda: not CALL["on"] and box.call_panel is None), note())
    call(); check("a new call starts clean", ROOM["row"] == 0 and not ROOM["skipped"] and ROOM["first"])

    # goodbyes
    say("What is the capital of France?"); wait(lambda: "Paris" in note()); settled(); say("That's all."); check("that's all hangs up", wait(lambda: not CALL["on"]))
    call(); ui(lambda: box.chat_say("Want me to look it up?")); ns["ECHO"]["asked"] = False; had = len(ASKS); say("No thanks."); time.sleep(1); check("no thanks to a question is an answer", CALL["on"] and len(ASKS) > had, ASKS[had:])
    settled(); ui(lambda: box.chat_say("Okay.")); ui(lambda: box.spoken_request("", reply="For Budget: rent, 500. Add this row?")); time.sleep(.3); ns["ECHO"]["asked"] = False; say("No thanks."); time.sleep(.8); check("no thanks to a question that was only said", CALL["on"])
    settled(); ui(lambda: box.chat_say("Done. Anything else?")); say("No thanks."); check("no thanks to anything else hangs up", wait(lambda: not CALL["on"]))

    # during a job: the job is told that it may not be for it
    call(); ROOM["first"] = False; ns["auto_running"] = True; box.job_over = lambda: False; ns["auto_stop"].clear(); ns["task_notes"].clear(); ui(lambda: box.call_said(CALL["id"], "Take the trash out.")); check("a job is told that it may be for somebody else", ns["task_notes"] and "without your name" in ns["task_notes"][-1], ns["task_notes"])
    CALL["named"] = CALL["turns"]; ui(lambda: box.call_said(CALL["id"], "Use the blue one.")); check("  and with the name as said to it", ns["task_notes"][-1] == "Use the blue one.", ns["task_notes"]); ns["auto_running"] = False; ns["task_notes"].clear(); CALL["named"] = 0

    # off, and the row in Settings
    o["room"] = False; call(); ROOM["first"] = False; ASKS.clear(); JOBS.clear(); say("Open the door for me."); check("switched off: it does everything", wait(lambda: JOBS) and not any(r for _w, r in ASKS), (JOBS, ASKS)); say("That's all."); time.sleep(.8); check("  and that's all does not hang up", CALL["on"]); o["room"] = True; ui(box.end_call)
    rows = []
    def walk(w):
        for c in w.winfo_children():
            if c.winfo_class() == "Label": rows.append(str(c.cget("text")))
            walk(c)
    ui(box.open_settings); ui(lambda: box.find_var.set("skips")); time.sleep(1); ui(lambda: walk(box.root)); check("the row is in Settings", "Skips what isn't for it" in rows, len(rows))
    errors = LOG.read_bytes()[OLD:].decode("utf-8", "replace") if LOG.exists() else ""
    check("nothing in the error log", "Traceback" not in errors, errors[-1500:])
start(drive)
