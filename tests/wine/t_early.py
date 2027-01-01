# A job acts while Claude is still writing: the real job loop and a real web page, with a stand-in for Claude that writes as fast as the real one.
import os, sys; os.environ.setdefault("H_DATA", r"Z:\tmp\h_ace_early"); sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from h_common import *
ns["task_move"] = REAL_MOVE; Real = ns["Browser"]; HOME = "http://127.0.0.1:8481/"
NAMES = ["First name", "Last name", "Street", "City", "Zip code", "Phone", "School", "Teacher", "Emergency contact", "Emergency phone", "Allergies", "Shirt size"]
WORDS = ["Sam", "Reed", "12 Oak Lane", "Dayton", "45402", "555-0100", "Lincoln High", "Ms. Park", "Jo Reed", "555-0101", "None", "M"]
REPLIES, LOOKS = [], []


class Writer:
    """Stands in for one Claude Code process: writes its reply a few letters at a time."""
    def __init__(s): s.dead = threading.Event(); s.asked = threading.Event(); s.stdin = s; s.stdout = s.lines()
    def write(s, text): s.question = json.loads(text)["message"]["content"][1]["text"]; LOOKS.append(s); s.asked.set()
    def close(s): pass
    def poll(s): return 0 if s.dead.is_set() else None
    def kill(s): s.dead.set(); s.asked.set()
    def lines(s):
        s.asked.wait()
        if s.dead.is_set(): return
        reply = REPLIES.pop(0) if REPLIES else M(note="All done."); pace, stop = 0.0095, None
        if isinstance(reply, tuple): reply, pace, stop = (reply + (None,))[:3]
        text = json.dumps(reply); s.began = time.time(); s.ended = None
        event = lambda **e: json.dumps({"type": "stream_event", "event": e}) + "\n"
        yield json.dumps({"type": "system", "subtype": "init"}) + "\n"; time.sleep(.3); yield event(type="message_start")
        for at in range(0, len(text), 4):
            if s.dead.is_set() or stop and text.find(stop) >= 0 and at >= text.find(stop): return
            yield event(type="content_block_delta", delta={"type": "text_delta", "text": text[at:at + 4]}); time.sleep(pace)
        s.ended = time.time(); yield event(type="message_stop")
ns["claude_step"].spawn = lambda model: Writer()
for warm in ("claude_warm", "claude_small"): ns[warm].spawn = lambda model: (_ for _ in ()).throw(OSError("not in this test"))


def act(action, n, text="", note="", risky=False, **more): return {**M(action, note or f"I'm filling in box {n}.", text, risky, point=(0, 0)), "point": None, "target": n, **more}
def extra(action, n, text="", note=""): return {"action": action, "text": text, "target": n, "point": None, "note": note or f"I'm filling in box {n}."}


def body(t):
    o = t.o; o.update(ask=True, countdown=0, reach="folder", pace="fast"); ns["GEMINI_OUT"] = ns.get("GEMINI_OUT"); ns["provider"] = "claude"; page = Real()
    js = lambda what: page.call("Runtime.evaluate", expression=what, returnByValue=True).get("result", {}).get("value")
    def fresh(where="index.html"):
        t.wait(t.idle, 20); page.call("Page.navigate", url=HOME + where + "?" + str(time.time())); t.wait(lambda: js("!!window.log && document.readyState == 'complete'"), 10); time.sleep(.2); t.clear(); del LOOKS[:], REPLIES[:]; ns["connect_browser"] = Real
    def log(): return json.loads(js("JSON.stringify(window.log)") or "[]")
    def value(n): return js(f"(document.querySelector('[name=f{n}]') || {{}}).value")
    def go(task="Fill in the form"): at = time.time(); t.ui(lambda: t.box.start_task(task)); return at
    def last(): return next((i for i in reversed(t.box.chat_log) if i.get("kind") == "run"), {})
    number = lambda text: next(i for i, e in enumerate(ITEMS, 1) if text in e["text"])
    fresh(); ITEMS = page.elements(); box = [number(n) for n in NAMES]; veggie, submit, pay, delete, next_, swap = (number(x) for x in ("Veggie", "Submit", "Pay now", "Delete", "Next page", "Other form"))
    whole = act("type", box[0], "Sam", plan=["Fill it in", "Check it", "Say so"], plan_done=1, remember="The trip costs 12 dollars.", more=[extra("type", n, w) for n, w in zip(box[1:], WORDS[1:])] + [extra("click", veggie, note="I'm picking Veggie.")])

    def form():
        fresh(); REPLIES.append(json.loads(json.dumps(whole))); at = go(); t.done(30); done = log(); right = [value(i) for i in range(12)] == WORDS and js("document.querySelector('[name=lunch]:checked').value") == "Veggie"
        one = LOOKS[0]; return right, done, one, (done[-1][1] / 1000 - one.began if done else 0), len(LOOKS)
    start = ns["StepFlow"].start; ns["StepFlow"].start = lambda s, may: start(s, lambda first: False); right, done, one, before, looks = form(); ns["StepFlow"].start = start
    check("the way it was: the form is filled in after all is written", right and done[0][1] / 1000 > one.ended - .05 and looks == 2, (right, looks, done[:1], one.ended))
    right, done, one, after, looks = form()
    check("the first box is filled in long before Claude has finished writing", right and done[0][1] / 1000 < one.ended - 1.5 and looks == 2, (right, looks, done[:2], one.ended))
    check("every box once, in order", [d[0].split("=")[0] for d in done] == NAMES + ["Lunch"], done)
    check(f"and the form is done sooner ({before:.1f} s, now {after:.1f} s after the question)", after < before - 1.5, (before, after))
    check("what came with it is there on the next look", "The trip costs 12 dollars." in LOOKS[1].question and "1. Fill it in; 2. Check it; 3. Say so (1 finished)" in LOOKS[1].question, LOOKS[1].question[-900:])
    check("and so are the steps", all(f"type {w} (" in LOOKS[1].question for w in WORDS), LOOKS[1].question[-900:])
    check("the chat shows the plan and ends well", last().get("plan") and last()["plan"][0] == "Fill it in" and t.said("All done."), (last(), t.replies()))

    # what is never started early, and is asked about as ever
    for what, step in (("Submit", act("click", submit, note="I'm clicking Submit.")), ("Pay now", act("click", pay, note="I'm clicking the button.")), ("Delete my account", act("click", delete, note="I'm clicking the button.")),
                       ("risky, by the model's word", act("click", next_, note="I'm going on.", risky=True))):
        o["review"] = True; fresh(); step["more"] = [extra("type", box[0], "x" * 60)]; REPLIES.append(step); go("Do the thing"); asked = t.wait(lambda: t.box.chat_waiting == "confirm", 12); now = time.time(); time.sleep(.3)
        check(f"{what}: asked first, when all of it had been written, and nothing was done", asked and LOOKS[0].ended and LOOKS[0].ended <= now and log() == [], (asked, log(), last()))
        t.ui(lambda: t.box.answer_task(False)); t.done(10); check("   no means no", log() == [], log())
    o["review"] = False  # handing in without asking, as it comes: then it is not asked about, but it still waits for the whole reply
    for what, step in (("Submit", act("click", submit, note="I'm clicking Submit.")), ("a note about sending", act("click", next_, note="I'm sending it to Jo."))):
        fresh(); step["remember"] = "w" * 200; REPLIES.append(step); go("Do the thing"); t.done(20); done = log()
        check(f"{what}, when that is not asked about: only once all of it had been written", len(done) == 1 and done[0][1] / 1000 >= LOOKS[0].ended, (done, LOOKS[0].ended))
    fresh(); step = act("click", next_, note="I'm going to the next page.", remember="w" * 200); REPLIES.append(step); go("Look around"); t.done(20); done = log()
    check("with that setting a Next button waits too", len(done) == 1 and done[0][1] / 1000 >= LOOKS[0].ended, done)
    for what, more in (("Submit", extra("click", submit, note="I'm clicking Submit.")), ("Pay now", extra("click", pay, note="I'm going on.")), ("Delete", extra("click", delete, note="I'm going on."))):
        fresh(); REPLIES.append(act("type", box[0], "Sam", more=[extra("type", box[1], "Reed"), more, extra("type", box[2], "12 Oak Lane")])); go(); t.done(20)
        check(f"{what} among the further actions: left for its own look", [d[0] for d in log()] == ["First name=Sam", "Last name=Reed"] and len(LOOKS) == 2, log())

    # the page is another one by the time the rest has been written
    link = number("The second form"); fresh(); REPLIES.append((act("click", link, note="I'm opening the second form.", remember="w" * 400, more=[extra("type", box[1], "Reed"), extra("type", box[2], "12 Oak Lane")]), .006)); go(); t.done(25)
    check("a new page: nothing meant for the old one is typed into it", "two.html" in js("location.href") and log() == [] and "the screen changed before the other actions could be done" in LOOKS[1].question, (js("location.href"), log(), LOOKS[1].question[-400:]))
    fresh(); REPLIES.append((act("click", swap, note="I'm opening the other form.", remember="w" * 300, more=[extra("type", box[3], "Dayton"), extra("type", box[4], "45402")]), .006)); go(); t.done(25)
    check("the same page with other boxes: a box that is gone is not typed into", [d[0] for d in log()] == ["clicked Other form"] and "is no longer on the screen" in LOOKS[1].question, (log(), LOOKS[1].question[-400:]))

    # stopped, told something, broken off
    fresh(); slow = json.loads(json.dumps(whole)); REPLIES.append((slow, .03)); go(); t.wait(lambda: len(log()) >= 2, 15); esc(); at = time.time(); ended = t.wait(t.idle, 5); took = time.time() - at; count = len(log()); time.sleep(1)
    check("Stop while it writes: nothing more is done", ended and took < 2.5 and len(log()) == count < 7 and LOOKS[0].dead.is_set() and t.said("Stopped"), (ended, took, count, len(log()), t.replies()))
    fresh(); REPLIES.append((slow, .03)); go(); t.wait(lambda: len(log()) >= 2, 15); t.typed("use the name Alex"); t.wait(lambda: len(LOOKS) > 1, 10); count = len(log())
    check("something said meanwhile: the rest is left, and the next look knows it", count < 7 and len(LOOKS) > 1 and "use the name Alex" in LOOKS[1].question and "type Sam (" in LOOKS[1].question, (count, len(LOOKS)))
    t.done(20)
    fresh(); REPLIES.append((json.loads(json.dumps(whole)), .0095, WORDS[5])); go(); t.done(25)
    check("Claude breaks off half way: what was written is done once, and the next look goes on from there", [d[0].split("=")[1] for d in log()] == WORDS[:5] and len(LOOKS) == 2 and t.said("All done."), (log(), len(LOOKS), t.replies()))
    check("   with what came with it", "The trip costs 12 dollars." in LOOKS[1].question, LOOKS[1].question[-400:])

    # the real screen: the same, as long as it is the same window and the user's hands are off the PC
    front = {"now": 111, "touch": 5, "title": "Form - Notepad"}; did = []; ns["front_window"] = lambda: front["now"]; ns["last_input"] = lambda: front["touch"]
    class Screen:
        real = True; home = window = 111; guest = None; at = (0, 0); after = {}
        def rect(s): return (0, 0, 1000, 700)
        def elements(s): return [{"kind": "edit", "text": n, "x": 50, "y": 20 * i} for i, n in enumerate(NAMES, 1)]
        def where(s): return front["title"]
        def again(s, e): return e["x"], e["y"]
        def click(s, x, y): pass
        def type(s, text, **k): did.append((text, time.time())); front["touch"] += 1; Screen.after.pop(text, lambda: None)()
        def follow(s): return False
        def settle_in(s): pass
        def shared(s): return False
        def leave(s): pass
        def close(s): pass
    steps = act("type", 1, "Sam", more=[extra("type", n, w) for n, w in zip(range(2, 13), WORDS[1:])])
    def screen(shared, pace=.0095, **after):
        t.wait(t.idle, 20); t.clear(); del LOOKS[:], REPLIES[:], did[:]; o["yield"] = shared; front.update(now=111, title="Form - Google Chrome"); Screen.after = after; ns["connect_browser"] = Screen; REPLIES.append((json.loads(json.dumps(steps)), pace)); go(); t.done(30); return [d[0] for d in did]
    got = screen(True); check("on the real screen: started early, all done, one look", got == WORDS and did[0][1] < LOOKS[0].ended - 1.5 and len(LOOKS) == 2, (got, len(LOOKS)))
    got = screen(False, .03, Reed=lambda: threading.Timer(.15, front.update, [{"now": 222}]).start()); check("another window comes up meanwhile: the rest is left", got == WORDS[:2] and "the screen changed" in LOOKS[1].question, (got, len(LOOKS)))
    got = screen(True, .03, Reed=lambda: threading.Timer(.15, front.update, [{"touch": 90}]).start()); check("the user takes the mouse meanwhile: the rest is left", got == WORDS[:2], got)
    got = screen(False, .03, Reed=lambda: threading.Timer(.15, front.update, [{"touch": 90}]).start()); check("unless the user chose not to be waited for", got == WORDS, got)
    got = screen(False, .0095, Dayton=lambda: front.update(now=222)); check("the same when the actions come quickly one after the other", got == WORDS[:4] and "the screen changed" in LOOKS[1].question, got)
    got = screen(False, .03, Reed=lambda: threading.Timer(.15, front.update, [{"title": "Thank you - Google Chrome"}]).start()); check("another page in the same browser window: the rest is left", got == WORDS[:2] and "the screen changed" in LOOKS[1].question, got)
    got = screen(False, .03, Reed=lambda: threading.Timer(.15, front.update, [{"title": "(2) Form - Google Chrome"}]).start()); check("a count in its title is no other page", got == WORDS, got)
    shell, ns["is_shell"] = ns["is_shell"], lambda window, text="": True; t.wait(t.idle, 20); t.clear(); del LOOKS[:], REPLIES[:], did[:]; REPLIES.append(json.loads(json.dumps(steps))); go(); asked = t.wait(lambda: t.box.chat_waiting == "confirm", 12)
    check("typing into a command window is asked about, once all of it is written, and nothing was typed", asked and LOOKS[0].ended and not did, (asked, did)); t.ui(lambda: t.box.answer_task(False)); t.done(10); ns["is_shell"] = shell; check("   no means no", not did, did)
    steps["remember"] = "The key is under the mat."
    def broke(): raise OSError("the window is gone")
    got = screen(False, .0095, Reed=broke); kept = ns["job_load"]() or {}; check("a job that breaks in the middle of a step keeps what it had noted", got == WORDS[:2] and "under the mat" in json.dumps(kept), (got, kept))
    o["yield"] = False; log_ = ns["DATA_DIR"] / "error.log"; text = log_.read_text(encoding="utf-8", errors="replace") if log_.exists() else ""
    check("nothing in the error log about a step", not [x for x in text.splitlines() if "the rest of a step" in x or "a step, the quick way" in x or "where the job is" in x or x.rstrip().endswith("  task")][1:], text[-1500:])  # (one job was broken on purpose)
    print(f"   filled in after {before:.1f} s before, {after:.1f} s now")


run(body)
