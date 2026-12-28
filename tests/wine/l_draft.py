# "Check my essay against the rubric" and "think harder" in the real app: typed, in a call and from the phone, with a real .docx.
import os, sys; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import zipfile
from pathlib import Path
from j_lib import *

SAID, PROMPTS, TITLES, PLACE = [], [], [], ns["DATA_DIR"] / "draft"
class Fake(ns["Spoken"]):
    def __init__(s, text): super().__init__(); s.end = time.time() + .3; s.left = []
    def poll(s): return 0 if s.stopped or time.time() >= s.end else None
    def kill(s): s.stopped = True
    def add(s, text): SAID.append(text); return True
def speak_here(text, more=False): SAID.append(text); return Fake(text)
ESSAY = "Jonas sees red in an apple (Lowry 24). Nobody else can see it, and he starts to wonder what is kept from him. " * 6
RULES = "Assignment: your essay must be at least 500 words. Use MLA format. Rubric: thesis 20 points, evidence 40 points. Due date: Friday."
ANSWER = json.dumps({"checks": [{"rule": "At least 500 words", "met": "no", "what": "It is far too short.", "where": ""}, {"rule": "MLA format", "met": "partly", "what": "The heading is missing.", "where": "Jonas sees red in an apple"}]})
def run_claude(prompt, folder, extra, timeout, form="text"): PROMPTS.append((prompt, extra)); time.sleep(.2); return 0, ANSWER, ""
real_titles = ns["window_titles"]
page = {"now": None}
ns.update(speech_ready=lambda: True, speak_here=speak_here, big_ear_warm=lambda: None, voice_for=lambda *a: "x", run_claude=run_claude, find_claude=lambda: "claude", window_titles=lambda: list(TITLES) + real_titles(),
          front_browser=lambda: (object(), "own") if page["now"] else None, draft_page=lambda device: page["now"], let_go=lambda device: None, look_text=lambda ask, png: "NONE")
os.environ["USERPROFILE"] = str(ns["DATA_DIR"] / "home"); PLACE = ns["DATA_DIR"] / "home" / "Documents"; ns["hunt_may_read"] = lambda path: True

def drive(box):
    o = ns["options"]; o.update(provider="claude", wake=False, calls=True, voice_reply=True, reminders=[], suggest=False); DRAFT = ns["DRAFT"]; ns["provider"] = "claude"
    def ui(f):
        out, done = [], threading.Event(); box.root.after(0, lambda: (out.append(f()), done.set())); done.wait(15); return out[0] if out else None
    def wait(f, sec=8):
        end = time.time() + sec
        while time.time() < end and not f(): time.sleep(.03)
        return f()
    def typed(t): ui(lambda: (box.open_chat(), box.chat_entry.delete(0, "end"), box.chat_entry.insert(0, t), box.chat_send()))
    def replies(): return [i.get("text", "") for i in box.chat_log if i["kind"] == "reply"]
    ui(lambda: box.chat_log.clear()); PLACE.mkdir(parents=True, exist_ok=True)
    with zipfile.ZipFile(PLACE / "Giver essay.docx", "w") as pack: pack.writestr("word/document.xml", f'<w:document xmlns:w="x"><w:body><w:p><w:r><w:t>{ESSAY}</w:t></w:r></w:p></w:body></w:document>')
    TITLES.append("Giver essay.docx - Word")
    ns["capture_png"], shot = (lambda *a, **k: (b"", 0)), ns["capture_png"]
    typed("check my essay against the rubric"); check("it reads the document that is open, and asks for the rubric", wait(lambda: any("I have your draft, Giver essay.docx" in r for r in replies())), replies())
    page["now"] = ("English 10 Unit 3", RULES, False)
    typed("check it again"); check("then it starts, with both named", wait(lambda: any("checking Giver essay.docx against English 10 Unit 3" in r for r in replies())), replies()[-2:])
    check("the list comes in the chat", wait(lambda: any("1. At least 500 words (missing)" in r and 'Look at "Jonas sees red in an apple"' in r for r in replies())), replies()[-1:])
    check("the short of it", wait(lambda: any("The biggest: It is far too short." in s for s in SAID), 4) or not o["voice_reply"], SAID)
    check("the careful model, with no tools", PROMPTS and "--tools" in PROMPTS[-1][1] and o["claude_model"] in PROMPTS[-1][1] and ESSAY[:60] in PROMPTS[-1][0], PROMPTS[-1:])
    # from the phone, with a photo of the paper just sent: "it" is not a question about the photo
    PORTAL = ns["PORTAL"]; (PLACE / "p.jpg").write_bytes(b"x"); DRAFT.update(rules=None); page["now"] = None; PORTAL.update(inside=True, photo=str(PLACE / "p.jpg"), photo_at=time.time(), photo_used=False); ns["look_text"] = lambda ask, png: "Write one page about a book you liked and say why."
    n = len(PROMPTS); ui(lambda: box.phone_said("check it again", False)); check("from the phone, with a photo of the paper", wait(lambda: len(PROMPTS) > n, 6) and "Write one page about a book" in PROMPTS[-1][0], replies()[-2:]); time.sleep(.5); PORTAL.update(inside=False, photo="", photo_at=0.0)
    n = len(PROMPTS); typed("check it again"); check("again, after working on it", wait(lambda: len(PROMPTS) > n), replies()[-1:]); time.sleep(1)
    # a window that is on the never look list
    n = len(PROMPTS); hidden = ns["private_here"]; ns["private_here"] = lambda: "bank"; typed("check my essay against the rubric"); time.sleep(1.2); check("a private window: nothing is read", len(PROMPTS) == n, replies()[-1:]); ns["private_here"] = hidden
    # "are you sure", in a call and in the chat
    asked = []
    ns["talk_model"] = lambda model, ask, piece=None: asked.append((model, ask)) or time.sleep(.3) or {"result": "No, it was 18."}
    typed("how many books fell"); wait(lambda: asked, 6); time.sleep(1)
    typed("are you sure"); check("are you sure: the best model is asked", wait(lambda: len(asked) > 1, 6) and asked[-1][0] == "opus" and "think harder" in asked[-1][1], asked[-1:])
    check("and its answer is in the chat", wait(lambda: "No, it was 18." in replies()[-1:], 4), replies()[-1:])
    ns["mic_open"] = lambda *a, **k: None; ui(lambda: box.start_call() if not ns["CALL"]["on"] else None); wait(lambda: ns["CALL"]["on"], 5); ns["CALL"]["voice"] = True; time.sleep(1); n = len(asked); SAID.clear()
    ui(lambda: box.spoken_request("are you sure")); check("in a call: it says that it is thinking, then the answer", wait(lambda: len(asked) > n and any("Let me think that through" in x for x in SAID) and any("No, it was 18" in x for x in SAID), 8), (SAID, asked[n:][:1]))
    ui(lambda: box.end_call() if ns["CALL"]["on"] else None)
    for p in PLACE.glob("*"): p.unlink()
    finish()
start(drive)
