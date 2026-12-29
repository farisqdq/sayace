# "Take notes on this video" in the real app, with a real Chromium on the co-work browser's port (video.sh starts it): typed, in a call, from the phone.
import os, sys; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import zipfile
from j_lib import *

SAID, PROMPTS, TITLE = [], [], {"now": "(2) Cell transport - Biology class - Google Chrome"}
class Fake(ns["Spoken"]):
    def __init__(s, text): super().__init__(); s.end = time.time() + .3; s.left = []
    def poll(s): return 0 if s.stopped or time.time() >= s.end else None
    def kill(s): s.stopped = True
    def add(s, text): SAID.append(text); return True
def speak_here(text, more=False): SAID.append(text); return Fake(text)
ANSWER = json.dumps({"about": "How water moves through cells.", "parts": [{"heading": "Osmosis", "points": [{"t": "0:30", "text": "Water moves toward the salty side."}, {"t": "1:00", "text": "A potato in salt water goes soft."}]}],
                     "words": [{"t": "3:00", "word": "Diffusion", "means": "particles spreading out"}]})
def run_claude(prompt, folder, extra, timeout, form="text"): PROMPTS.append((prompt, extra)); time.sleep(.3); return 0, ANSWER, ""
MADE = ns["DATA_DIR"] / "made"; MADE.mkdir(parents=True, exist_ok=True); OPENED = []; real_start = os.startfile; os.startfile = lambda path, *a: OPENED.append(str(path))
ns.update(speech_ready=lambda: True, speak_here=speak_here, big_ear_warm=lambda: None, voice_for=lambda *a: "x", run_claude=run_claude, front_title=lambda: TITLE["now"], made_folder=lambda: MADE,
          short_text=lambda ask, small=True: "0:35" if "osmosis" in ask.split("\n")[0].lower() else "NONE")
ns["wake_loop"] = lambda running, call=False: running.wait()
PORT = ns["Browser"].PORT

def drive(box):
    o = ns["options"]; o.update(provider="claude", wake=False, calls=True, voice_reply=True, reminders=[], suggest=False, quiet_until=0); ns["provider"] = "claude"; CALL = ns["CALL"]
    for p in MADE.glob("*"): p.unlink()
    ns["VIDEO_FILE"].unlink(missing_ok=True)
    def ui(f):
        out, done = [], threading.Event(); box.root.after(0, lambda: (out.append(f()), done.set())); done.wait(15); return out[0] if out else None
    def wait(f, sec=10):
        end = time.time() + sec
        while time.time() < end and not f(): time.sleep(.03)
        return f()
    def typed(t): ui(lambda: (box.open_chat(), box.chat_entry.delete(0, "end"), box.chat_entry.insert(0, t), box.chat_send()))
    def replies(): return [i.get("text", "") for i in box.chat_log if i["kind"] == "reply"]
    def answers(t, part, how=typed, sec=14): n = len(replies()); how(t); return wait(lambda: any(part in r for r in replies()[n:]), sec)
    def page(expression):
        device = ns["browser_tab"](ns["Browser"].tabs()[0])
        try: return device.call("Runtime.evaluate", expression=expression, returnByValue=True, awaitPromise=True)["result"].get("value")
        finally: device.close()
    ui(lambda: box.chat_log.clear())
    check("the browser is there", wait(lambda: ns["port_open"](PORT), 5) and "Cell transport" in str(page("document.title")), "")
    check("typed: it says that it reads the captions", answers("take notes on this video", "Reading the captions."), replies()[-2:])
    check("and the notes are done", wait(lambda: any("Your notes are done: 2 points" in r for r in replies()), 14), replies()[-2:])
    check("the captions of the page went to the careful model, with no tools", PROMPTS and "[0:30] Osmosis is the movement of water" in PROMPTS[-1][0] and "--tools" in PROMPTS[-1][1] and "hola" not in PROMPTS[-1][0], PROMPTS[-1:])
    files = list(MADE.glob("*.docx")); check("one Word file, opened", len(files) == 1 and files[0].stem == "Notes - Cell transport" and OPENED == [str(files[0])], (files, OPENED))
    with zipfile.ZipFile(files[0]) as pack: words = pack.read("word/document.xml").decode()
    check("each point with its minute", "1:00 A potato in salt water goes soft." in words and "5:00 long" in words, words[-1500:])
    check("the captions are kept, and not in plain text", ns["VIDEO_FILE"].exists() and b"Osmosis" not in ns["VIDEO_FILE"].read_bytes())
    ui(lambda: box.start_call() if not CALL["on"] else None); wait(lambda: CALL["on"], 5); CALL["voice"] = True; time.sleep(1); SAID.clear()
    def spoken(t, part): SAID.clear(); ui(lambda: box.heard(t)); return wait(lambda: any(part in x for x in SAID), 10)
    check("asked in a call: the minute is said", spoken("Where did they explain osmosis?", "At 0:30"), SAID)
    check("take me there: the real video moves", spoken("Take me there.", "Playing from 0:30") and wait(lambda: 29 <= (page("document.querySelector('video').currentTime") or 0) <= 45, 5), page("document.querySelector('video').currentTime"))
    check("something that is not in it", spoken("Where did they talk about taxes?", "I can't find that in Cell transport"), SAID)
    ui(lambda: box.end_call() if CALL["on"] else None); time.sleep(.5)
    # from the phone: nothing opens on the PC
    ns["PORTAL"].update(inside=True); OPENED.clear(); check("from the phone", answers("take notes on this video", "Your notes are done", lambda t: ui(lambda: box.phone_said(t, False))), replies()[-2:])
    check("nothing opens on the PC", not OPENED, OPENED); ns["PORTAL"].update(inside=False)
    # stopped half way
    n = len(replies()); typed("take notes on this video"); wait(lambda: len(replies()) > n); ns["BACK"]["cancel"] = time.time() + .01; time.sleep(3); check("stopped: no notes come", not any("notes are done" in r for r in replies()[n:]), replies()[n:])
    # a page without a video, a browser it can't read, a page on the never look list
    page("location.href = '/novideo.html'"); time.sleep(1); TITLE["now"] = "Syllabus - Google Chrome"; check("no video on the page", answers("take notes on this video", "I don't see a video"), replies()[-2:])
    TITLE["now"] = "Something else - Google Chrome"; check("a browser it can't read: says which it can", answers("take notes on this video", "browser I work in"), replies()[-2:])
    page("location.href = '/track.html'"); time.sleep(1); TITLE["now"] = "(2) Cell transport - Biology class - Google Chrome"; o["never_look"] = ["127.0.0.1"]; n = len(PROMPTS)
    ns["private_page"] = lambda device: "127.0.0.1"; check("on the never look list: not read", answers("take notes on this video", "never look list") and len(PROMPTS) == n, replies()[-2:]); o["never_look"] = []
    for p in MADE.glob("*"): p.unlink()
    finish()
start(drive)
