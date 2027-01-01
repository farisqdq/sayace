# A name of the user's own for Ace, in the whole app: typed, said, dictated, from the phone and in Settings. The microphone is stood in for. (5.74)
import os, sys; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from j_lib import *
from pathlib import Path
SAID, TYPED, PHONE, WAKES, LOOKS = [], [], [], [], {"quick": [], "all": []}
ns["speak"] = lambda text, *a, **k: SAID.append(text); ns["dictate_out"] = lambda words, window=None: TYPED.append(words); ns["buzz"] = lambda *a, **k: None
tell = ns["portal_tell"]; ns["portal_tell"] = lambda **k: PHONE.append(k); ns["speech_ready"] = lambda: True; ns["set_wake"] = lambda on: WAKES.append((on, ns["own_name"]()))
TAPES = []
def record(**how):
    if not TAPES: time.sleep(.2); return None
    return TAPES.pop(0)
class Piece:
    def __init__(s, looks): s.looks = list(looks)
    def read_bytes(s): return s
ns["record_voice"] = record; ns["own_pieces"] = lambda path: [Piece(one) for one in path]; ns["ear_ask"] = lambda piece, **how: piece.looks.pop(0); ns["ace_talking"] = lambda: bool(SAID) and not SAID[-1].startswith("-") and SAID.append("-") is None
def drive(box):
    o = ns["options"]; o.update(wake=True, voice_reply=False, suggest=False, quiet_until=0, guest=False, local_model="", talk_model="haiku", talk_language="en", room=True, calls=True, never_look=[], safe=False, own_name="", own_spelled=[], own_also=True)
    def ui(f):
        out, done = [], threading.Event(); box.root.after(0, lambda: (out.append(f()), done.set())); done.wait(15); return out[0] if out else None
    def wait(f, sec=8):
        end = time.time() + sec
        while time.time() < end and not f(): time.sleep(.03)
        return f()
    def typed(line): box.chat_entry.delete(0, "end"); box.chat_entry.insert(0, line); box.chat_send()
    def words(): return " ".join(i.get("text", "") for i in box.chat_log[-3:])
    Q = ns["quick_command"]
    ui(box.new_chat); ui(lambda: box.open_chat(wanted=True))

    TAPES[:] = [[("Jarvis.", "Jarvis."), ("Charvis.", "Jarvis."), ("Jarvis.", "Jar bus.")]]
    ui(lambda: typed("call yourself Jarvis")); wait(lambda: o["own_name"] and "Got it" in words(), 15)
    check("typed: call yourself Jarvis", o["own_name"] == "Jarvis" and "Got it" in words(), words()); check("  it asks for it three times", any("say Jarvis three times" in s for s in SAID), SAID)
    check("  the listener starts over with it", WAKES and WAKES[-1] == (True, "Jarvis"), WAKES); check("  the microphone is free again", not ns["mic_busy"].is_set() and not ns["MIC_TEST"]["on"])
    check("  asks no AI", not [a for a in asked_ai if "title" not in str(a)], asked_ai)
    TAPES[:] = []; t = time.time(); told = Q("Learn how I say your name"); check("nothing said: it ends by itself", "didn't hear you" in (told or "") and time.time() - t < 20, told)
    TAPES[:] = [[("Elephant.", "Elephant."), ("Yes.", "Yes."), ("What is it?", "What is it?")]]; told = Q("learn your name"); check("something else each time: it says so", "something else each time" in (told or ""), told)
    check("  and none of that is taken for the name", not {"elephant", "yes", "what is it"} & set(o["own_spelled"]), o["own_spelled"])
    ns["auto_running"] = True; told = Q("learn how I say your name"); ns["auto_running"] = False; check("not in the middle of a job", "When you have a moment" in (told or ""), told)
    check("what's your name", Q("What's your name?") == "Jarvis. Ace works too.")
    check("the models are told", ns["facts_text"]().startswith("The user calls you Jarvis")); check("the speech model is told", ns["hearing_hint"]().startswith("Jarvis is"))

    SENT = []; real = box.chat_say
    ns["quick_command"] = lambda said, *a, **k: SENT.append(said) or "ok."
    ui(lambda: typed("Jarvis, what time is it")); wait(lambda: SENT); check("typed with the name in front", SENT and SENT[-1] == "what time is it", SENT)
    SENT.clear(); ui(lambda: typed("Jarvis is a nice name")); wait(lambda: SENT); check("  talk about the name stays whole", SENT and SENT[-1] == "Jarvis is a nice name", SENT)
    SENT.clear(); o["talk"] = True; ui(lambda: box.heard("Hey Jarvis, what time is it")); wait(lambda: SENT); check("said with the name in front", SENT and "jarvis" not in SENT[-1].lower() and "what time is it" in SENT[-1].lower(), SENT)
    ns["quick_command"] = Q
    for name, line in (("Max", "Max, bring the form please"), ("", "Ace Hardware opens at nine"), ("Jarvis", "the plan is fine")):
        o["own_name"] = name; TYPED.clear(); box.dictating = True; ui(lambda: box.heard(line)); wait(lambda: TYPED, 3); print("      dictated", repr(line), TYPED, flush=True)
        check(f"dictated with {name or 'no name'}", TYPED == [line], TYPED)
    C = ns["CALL"]; C["id"] += 1; C["on"] = True; box.call_panel, box.call_queue, box.call_thinking, box.voice_job = True, [], False, False; o["own_name"] = "Max"; TYPED.clear(); C["muted"] = False
    ui(lambda: (setattr(box, "dictating", True), box.call_said(C["id"], "Max, bring the form please"))); wait(lambda: TYPED, 3); check("dictated whole in a call", TYPED == ["Max, bring the form please"], (TYPED, box.call_note, box.dictating, ns["busy"].is_set(), box.chat_waiting)); C["on"] = False; box.call_panel = None
    box.dictating = False; o["own_name"] = "Jarvis"; ns["auto_stop"].set(); TAPES[:] = [[("Jarvis.", "Jarvis.")] * 3]
    told = Q("learn your name"); check("a stop from before doesn't end the learning", "Got it" in (told or ""), told)

    def rows(): return ui(lambda: [w.cget("text") for w in every(box.settings) if w.winfo_class() == "Label"]) or []
    def every(w): return [w] + [one for child in w.winfo_children() for one in every(child)]
    box.settings_page = next(p for p in box.SETTINGS_PAGES if "voice" in p.lower()); ui(box.build_settings)
    page = " | ".join(rows()); check("Settings shows the name", "Its name" in page and "Jarvis" in page and "Answers to Ace too" in page, page[:900]); check("  and the wake word's line says it", "hey Jarvis" in page, page[:500])
    if os.environ.get("SHOT"): ui(lambda: box.open_settings()); time.sleep(1); __import__("PIL.ImageGrab").ImageGrab.grab().save(os.environ["SHOT"])
    told = Q("only listen to Jarvis"); check("only listen to Jarvis", "only listen to Jarvis" in told and not o["own_also"], told); check("  the listener is told", len(WAKES) > 1)
    told = Q("go back to Ace"); check("go back to Ace", "I'm Ace again" in told and o["own_name"] == "" and o["own_also"], told); ui(box.build_settings); page = " | ".join(rows()); check("  one row less in Settings", "Answers to Ace too" not in page and "Its name" in page)
    check("nobody is told of another name", "The user calls you" not in ns["facts_text"]())
    o.update(own_name="", own_spelled=[], own_also=True); ns["save_settings"]()
start(drive)
