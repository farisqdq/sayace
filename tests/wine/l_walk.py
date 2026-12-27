# "Walk me through this" and "find the lease with the pet rule" in the real app: the chat, the voice, the microphone that stays
# open for "next" with no name in front, the word on the pill, the phone, and a question in between.
import os, sys; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import struct, wave, zipfile
from pathlib import Path
from j_lib import *

SAID, HEAR, WORDS = [], [], {}
class Fake(ns["Spoken"]):
    def __init__(s, text): super().__init__(); s.end = time.time() + .4; s.left = [text]
    def poll(s): return 0 if s.stopped or time.time() >= s.end else None
    def kill(s): s.stopped = True
    def add(s, text): SAID.append(text); return True
def speak_here(text, more=False): SAID.append(text); return Fake(text)
def record(limit=60, patience=7, need_speech=False, name="sa", stopped=None, pause=None, ear=None, look=None, **k):
    while not stopped():
        if HEAR:
            words, secs = HEAR.pop(0); path = ns["DATA_DIR"] / f"{name}{len(WORDS)}.wav"; WORDS[path.name] = words
            with wave.open(str(path), "wb") as f: f.setnchannels(1); f.setsampwidth(2); f.setframerate(16000); f.writeframes(struct.pack("<h", 900) * int(16000 * secs))
            ear.update(loud_at=time.time() - .6, barge=False, peak=900); return path
        time.sleep(.05)
    return None
ns.update(speech_ready=lambda: True, speak_here=speak_here, big_ear_warm=lambda: None, record_voice=record, quick_words=lambda path, hint="": WORDS.get(Path(path).name, ""), wav_mine=lambda *a, **k: True,
          name_near=lambda path, retry=False: "", strong_part=lambda data: (0, len(data)), voice_for=lambda *a: "x")
RECIPE = "Pancakes. You need 2 eggs and 300 ml milk. Mix them. Bake at 180 degrees for 20 minutes. Let it cool."
STEPS = ["Mix 2 eggs with 300 ml milk.", "Bake at 180 degrees for 20 minutes.", "Let it cool."]
ns["short_text"] = lambda p, small=True: json.dumps({"name": "pancakes", "steps": STEPS}) if "walked through" in p else ""
ns["look_text"] = lambda p, png: json.dumps({"name": "lamp", "steps": ["Screw in A.", "Attach B."]})
ns["front_page_words"] = lambda: ("Pancakes", RECIPE)

def drive(box):
    o = ns["options"]; o.update(provider="claude", wake=False, calls=True, voice_reply=False, reminders=[], suggest=False); EAR, WALK = ns["EAR"], ns["WALK"]
    def ui(f):
        out, done = [], threading.Event(); box.root.after(0, lambda: (out.append(f()), done.set())); done.wait(15); return out[0] if out else None
    def wait(f, sec=8):
        end = time.time() + sec
        while time.time() < end and not f(): time.sleep(.03)
        return f()
    def typed(t): ui(lambda: (box.open_chat(), box.chat_entry.delete(0, "end"), box.chat_entry.insert(0, t), box.chat_send()))
    def replies(): return [i.get("text", "") for i in box.chat_log if i["kind"] == "reply"]
    pill = lambda: ui(lambda: ns["pill_words"](box, box.title_base))
    ns["SPEECH_FILES"] = None; ns["provider"] = "claude"
    ui(lambda: box.chat_log.clear())  # (what an earlier run on this PC left)
    # typed, with no microphone wanted
    typed("walk me through this"); first = "Pancakes, 3 steps. Step 1 of 3. Mix 2 eggs with 300 ml milk. Say next when you're ready."
    check("typed: the first step", wait(lambda: first in replies()), replies()); check("and it is read aloud", wait(lambda: any("Step 1 of 3" in s for s in SAID), 4), SAID)
    check("all the steps are in the chat, after it", wait(lambda: replies()[-1:] == ["Pancakes:\n1. Mix 2 eggs with 300 ml milk.\n2. Bake at 180 degrees for 20 minutes.\n3. Let it cool."], 4), replies()[-2:])
    check("typed: the microphone is not opened for it", not EAR["running"]); typed("next"); check("next, typed", wait(lambda: any(r.startswith("Step 2 of 3. Bake at 180") for r in replies()), 5), replies()[-2:])
    n = len(asked_ai); typed("how hot was the oven?"); check("a question in between is about the steps", wait(lambda: len(asked_ai) > n, 6) and "Bake at 180 degrees" in str(asked_ai[-1]) and "step 2" in str(asked_ai[-1]), str(asked_ai[-1:])[:300])
    typed("stop"); check("stop", wait(lambda: any("stopped at step 2 of 3" in r for r in replies()), 5) and not WALK["on"], replies()[-2:])
    # asked for aloud: the microphone stays open for the few words
    typed("carry on with the steps"); wait(lambda: WALK["on"], 5); WALK["aloud"] = True
    check("aloud: the microphone is opened, with no wake word on", wait(lambda: EAR["running"], 5)); check("the pill says where it is and what to say", wait(lambda: "Step 2 of 3" in pill()[0] and "Say next" in pill()[0], 5), pill())
    n = len(SAID); HEAR.append(("next", 2.2)); check("next, said in the room with no name", wait(lambda: any("Step 3 of 3, the last one" in s for s in SAID[n:]), 6), SAID[n:]); check("it is in the chat too", wait(lambda: "Step 3 of 3, the last one. Let it cool." in replies(), 3), replies()[-2:])
    n = len(SAID); HEAR.append(("are you coming to dinner", 2.6)); HEAR.append(("next to the fridge is a bag", 3.0)); HEAR.append(("again and again and again it goes on", 7.0)); time.sleep(1.5); check("other talk in the room is left alone", len(SAID) == n and not ns["CALL"]["on"], SAID[n:])
    HEAR.append(("go back", 2.4)); check("go back", wait(lambda: any(s.startswith("Step 2 of 3") for s in SAID[n:]), 6), SAID[n:])
    HEAR.append(("stop", 2.0)); check("stop, said", wait(lambda: not WALK["on"], 6)); check("the microphone is closed after it", wait(lambda: not EAR["running"], 5)); check("the pill is quiet again", wait(lambda: "Step" not in pill()[0], 5), pill())
    # from a photo on the phone
    notes = []
    class Link:
        open = True; closed = False
        def note(s, **w): notes.append(w)
    P = ns["PORTAL"]; photo = ns["DATA_DIR"] / "photo.jpg"; photo.write_bytes(ns["blank_png"]()); P.update(link=Link(), inside=True, aloud=True, photo=photo, photo_at=time.time(), photo_used=False); spoke = []; ns["phone_speak"] = lambda t, *a: spoke.append(t)
    ui(lambda: box.phone_said("walk me through this", True)); check("a photo from the phone: its steps", wait(lambda: any(n.get("t") == "say" and "Lamp, 2 steps. Step 1 of 2. Screw in A." in n["text"] for n in notes), 8), notes)
    wait(lambda: any("1. Screw in A." in n.get("text", "") for n in notes), 4); check("the phone shows all the steps and says only the first", any("1. Screw in A." in n.get("text", "") for n in notes) and not any("2. Attach B." in s for s in spoke) and any("Screw in A" in s for s in spoke), (notes, spoke))
    ui(lambda: box.phone_said("next", True)); check("next, from the phone", wait(lambda: any("Step 2 of 2, the last one. Attach B." in n.get("text", "") for n in notes), 6), notes[-3:]); P.update(link=None, inside=False, aloud=False)
    # a file by what it says
    docs = Path(os.environ["USERPROFILE"]) / "Documents"; docs.mkdir(exist_ok=True); lease = docs / "Apartment 2025.docx"
    with zipfile.ZipFile(lease, "w") as pack: pack.writestr("word/document.xml", "<w:p><w:t>LEASE</w:t></w:p><w:p><w:t>Pets: one cat is allowed under this rule.</w:t></w:p>")
    opened = []; os.startfile = lambda p, *a: opened.append(Path(p).name)
    began = time.time(); typed("find the lease with the pet rule"); check("a file by what it says", wait(lambda: any(r.startswith("Found it: Apartment 2025.docx, in Documents.") and "one cat is allowed" in r for r in replies()), 12), replies()[-2:]); print("   took %.1f s" % (time.time() - began))
    typed("open it"); check("open it", wait(lambda: opened == ["Apartment 2025.docx"], 5), (opened, replies()[-1:])); typed("what does my lease say about pets?"); check("what it says", wait(lambda: len([r for r in replies() if "one cat is allowed" in r]) > 1, 10), replies()[-2:]); lease.unlink()
    typed("how do you make scrambled eggs?"); n = len(asked_ai); check("an everyday question starts no job", wait(lambda: "scrambled" in str(asked_ai[-1:]), 5) and not ns["auto_running"] and not ns["busy"].is_set(), str(asked_ai[-1:])[-200:])
    p = ns["ERROR_LOG"]; text = p.read_text() if p.exists() else ""; check("nothing went wrong on the way", "NameError" not in text and "TypeError" not in text and "AttributeError" not in text, text[-900:])
ns["ERROR_LOG"].unlink(missing_ok=True)
start(drive)
