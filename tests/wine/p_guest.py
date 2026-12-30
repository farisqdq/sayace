# Guest mode in the real app. PART=0: turned on, every way to the owner's things tried, ended with the PIN, and left on. PART=1: Ace started again after that.
# PART=2 (on its own): said aloud, wrong PINs, from the phone, and a forgotten PIN.
import os, sys; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from j_lib import *

PART, SAID, ANSWER, PHONE = os.environ.get("PART", "0"), [], {"text": "an AI answer"}, []
class Talk:
    def ask(s, message, model, timeout, on=None, **k): asked_ai.append(message); return {"result": ANSWER["text"]}
    def rest(s): pass
    ready = []
ns["claude_talk"] = Talk()
class Fake(ns["Spoken"]):
    def __init__(s, text): super().__init__(); s.end = time.time() + .3; s.left = []
    def poll(s): return 0 if s.stopped or time.time() >= s.end else None
    def kill(s): s.stopped = True
    def add(s, text): SAID.append(text); return True
def speak_here(text, more=False): SAID.append(text); return Fake(text)
ns.update(speech_ready=lambda: True, speak_here=speak_here, big_ear_warm=lambda: None, voice_for=lambda *a: "x", phone_speak=lambda t, *a: PHONE.append(t))
ns["wake_loop"] = lambda running, call=False: running.wait()
JOBS = []
ns["auto_worker"] = ns["task_worker"] = lambda *a, **k: JOBS.append(a)

def drive(box):
    o, G, CALL = ns["options"], ns["GUEST"], ns["CALL"]
    o.update(provider="claude", wake=False, calls=True, voice_reply=True, suggest=False, quiet_until=0); ns["provider"] = "claude"
    def ui(f):
        out, done = [], threading.Event(); box.root.after(0, lambda: (out.append(f()), done.set())); done.wait(15); return out[0] if out else None
    def wait(f, sec=8):
        end = time.time() + sec
        while time.time() < end and not f(): time.sleep(.03)
        return f()
    def typed(t): ui(lambda: (box.open_chat(), box.chat_entry.delete(0, "end"), box.chat_entry.insert(0, t), box.chat_send()))
    def spoken(t): ui(lambda: box.heard(t))
    def phone(t): ui(lambda: box.phone_said(t, False))
    def replies(): return [i.get("text", "") for i in box.chat_log if i["kind"] == "reply"]
    def answers(t, part, how=typed, sec=8): n = len(replies()); how(t); return wait(lambda: any(part in r for r in replies()[n:]), sec)
    def shown(): return ui(lambda: box.chat_text.get("1.0", "end"))
    def files(): return {p.name for p in ns["CHATS_DIR"].glob("*.json")}
    def on_disk(word): return any(word in p.read_text(encoding="utf-8") for p in ns["CHATS_DIR"].glob("*.json"))
    def fields():
        found = []
        def walk(w):
            for c in w.winfo_children():
                if c.winfo_class() == "Entry": found.append(c)
                walk(c)
        walk(G["window"]) if G["window"] else None
        return found
    def pin(*typed_in): ui(lambda: [(f.delete(0, "end"), f.insert(0, t)) for f, t in zip(fields(), typed_in)] and button("Set it" if len(fields()) == 2 else "End guest mode").event_generate("<Button-1>")); time.sleep(.5)
    def button(text):
        found = []
        def walk(w):
            for c in w.winfo_children():
                if c.winfo_class() == "Label" and c.cget("text") == text and str(c.cget("cursor")) == "hand2": found.append(c)
                walk(c)
        walk(G["window"]); return found[-1]
    def talks(): return [str(m) for m in asked_ai if "The user says:" in str(m)] or [""]  # (not the titles and summaries)
    def words():
        found = []
        def walk(w):
            for c in w.winfo_children():
                if c.winfo_class() == "Label": found.append(c.cget("text"))
                walk(c)
        ui(lambda: walk(G["window"]) if G["window"] else None); return " | ".join(found)
    def chips(): return ui(lambda: [n for n, c in box.chat_chips.items() if c.winfo_manager()])
    def with_pin(): ns["kept_save"](ns["GUEST_FILE"], [{"salt": "ab" * 16, "pin": ns["pin_hash"]("2468", "ab" * 16), "wrong": 0}])
    if PART == "2":
        for p in list(ns["CHATS_DIR"].glob("*.json")): p.unlink()
        o.update(guest=False, reminders=[]); ns["save_facts"](["My dog is called Quillon"]); with_pin(); ui(lambda: (box.new_chat(), box.chat_log.append({"kind": "you", "text": "plan my zebrafish essay"}), box.chat_say("Here is your zebrafish plan.")))
        ui(lambda: ns["guest_panel"](box, new=True)); time.sleep(.5)
        spoken("Hey Ace, guess mode please"); check("on, said aloud and misheard", wait(lambda: o["guest"]) and wait(lambda: any("Guest mode is on" in x for x in SAID)), SAID); time.sleep(2)
        check("a box for a new PIN that was left open is gone", not G["window"])
        # said aloud: outside a call, and in one
        SAID.clear(); spoken("Why is the grass green?"); check("said outside a call", wait(lambda: "an AI answer" in SAID), SAID); time.sleep(1.6)
        ui(lambda: box.start_call() if not CALL["on"] else None); wait(lambda: CALL["on"], 5); CALL["voice"] = True; time.sleep(1); SAID.clear()
        spoken("Who was Marie Curie?"); check("said in a call", wait(lambda: "an AI answer" in SAID) and "Quillon" not in talks()[-1], SAID)
        SAID.clear(); ANSWER["text"] = "JOB"; spoken("Open the bank for me."); check("refused aloud in a call", wait(lambda: any("only answer questions" in x for x in SAID)), SAID); ANSWER["text"] = "an AI answer"
        spoken("turn off guest mode"); check("by voice the PIN is typed", wait(lambda: len(ui(fields)) == 1) and o["guest"], SAID[-1:])
        ui(lambda: box.end_call() if CALL["on"] else None); time.sleep(.5)
        pin("1111"); check("a wrong PIN", "That's not it" in words() and o["guest"], words())
        for _ in range(4): pin("1111")
        check("five wrong ones make it wait", "Too many wrong tries" in words(), words())
        pin("2468"); check("even the right one waits then", o["guest"] and "Wait" in words(), words())
        rec = ns["kept_load"](ns["GUEST_FILE"], "x"); rec[0]["until"] = 0; ns["kept_save"](ns["GUEST_FILE"], rec)
        pin("2468"); check("then the right one ends it", wait(lambda: not o["guest"]) and "zebrafish plan" in shown())
        # the phone
        ns["PORTAL"].update(inside=True); told = []; real_tell = ns["portal_tell"]; ns["portal_tell"] = lambda **w: told.append(w)
        phone("guest mode"); check("from the phone: on", wait(lambda: o["guest"]))
        phone("Why is the sea salty?"); check("a question from the phone", wait(lambda: any(t.get("text") == "an AI answer" for t in told)), told[-2:])
        ns["box_say"]("Your zebrafish file is done."); check("what is the owner's waits", wait(lambda: ns["GUEST_WAITS"].exists(), 4) and "zebrafish" not in shown() and b"zebrafish" not in ns["GUEST_WAITS"].read_bytes())
        phone("turn off guest mode"); check("and off, with no PIN", wait(lambda: not o["guest"]) and not G["window"])
        ns["portal_tell"] = real_tell; ns["PORTAL"].update(inside=False); time.sleep(.5)
        # the PIN was forgotten
        typed("guest mode"); wait(lambda: o["guest"]); ui(lambda: ns["guest_panel"](box)); time.sleep(.6); locked = {"on": False}; ns["pc_locked"] = lambda: locked["on"]
        locked["on"] = True; time.sleep(1.5); locked["on"] = False; time.sleep(1.5); check("a lock alone does not end it", o["guest"])
        G["forgot"] = time.time(); locked["on"] = True; time.sleep(1.8); check("nor does the lock screen", o["guest"]); locked["on"] = False
        check("signing back in after Forgot it does", wait(lambda: not o["guest"], 4) and not ns["GUEST_FILE"].exists())
        ns["save_facts"]([]); return
    if PART == "1":
        check("started again: guest mode is still on", o["guest"] and ns["guest_on"]())
        check("and the owner's chat is not there", not box.chat_log and not on_disk("sqxguest") and "zebrafish" not in shown(), box.chat_log)
        check("the window says so", ui(lambda: box.side_title.cget("text")) == "Guest mode")
        check("a question is still told nothing of the owner's", answers("Why is the sky blue?", "an AI answer") and "Quillon" not in talks()[-1] and "zebrafish" not in talks()[-1], talks()[-1:])
        ui(lambda: ns["guest_panel"](box)); time.sleep(.6); pin("2468")
        check("the PIN ends it", not o["guest"])
        check("and the owner's last chat is back", wait(lambda: "zebrafish" in str(box.chat_log)), box.chat_log)
        check("with what was said before the restart", wait(lambda: "Your zebrafish list is ready." in str(box.chat_log)), box.chat_log[-2:])
        ns["GUEST_FILE"].unlink(missing_ok=True); ns["save_facts"]([]); return
    for p in list(ns["CHATS_DIR"].glob("*.json")): p.unlink()
    ns["GUEST_FILE"].unlink(missing_ok=True); o.update(guest=False, reminders=[], schedules=[], notes=[])
    ns["save_facts"](["My dog is called Quillon"]); ns["CLIPS"][:] = ["the copied zebrafish line"]; note = ns["quick_command"]("note that the zebrafish tank leaks")
    ui(lambda: (box.new_chat(), box.chat_log.append({"kind": "you", "text": "plan my zebrafish essay"}), box.chat_say("Here is your zebrafish plan."), box.open_chat()))
    check("before: a question is told the owner's facts", answers("Why is the sky blue?", "an AI answer") and "Quillon" in talks()[-1], talks()[-1:])
    check("ending it when it isn't on", answers("turn off guest mode", "isn't on"))
    check("a question about guest mode is a question", answers("what is guest mode?", "an AI answer") and not o["guest"])
    typed("Hey Ace, guest mode"); check("the first time it asks for a PIN", wait(lambda: len(ui(fields)) == 2) and not o["guest"], replies()[-1:])
    pin("12", "12"); check("too short is refused", "4 to 8 digits" in words() and not ns["GUEST_FILE"].exists(), words())
    pin("2468", "2469"); check("two that differ are refused", "not the same" in words() and not ns["GUEST_FILE"].exists(), words())
    ui(lambda: (box.chat_entry.delete(0, "end"), box.chat_entry.insert(0, "my zebrafish draft"))); ns["LESSON_OFFER"].update(site="x", lesson="zebrafish", at=time.time())
    pin("2468", "2468"); check("then it is on", wait(lambda: o["guest"]) and not G["window"])
    check("the PIN is kept locked", b"2468" not in ns["GUEST_FILE"].read_bytes() and b"salt" not in ns["GUEST_FILE"].read_bytes())
    check("the owner's chat is off the screen, and saved", "zebrafish" not in shown() and on_disk("zebrafish plan"), shown())
    check("the window says guest mode", ui(lambda: box.side_title.cget("text")) == "Guest mode" and "guest" in chips() and not {"chats", "plans", "back"} & set(chips()), chips())
    check("setting: kept for a restart", json.loads(ns["SETTINGS_FILE"].read_text()).get("guest") is True)
    check("what the owner had half typed is gone", "zebrafish" not in ui(lambda: box.chat_entry.get()), ui(lambda: box.chat_entry.get()))
    check("an open question about a lesson is gone", not ns["LESSON_OFFER"])
    before = files(); asked_ai.clear()
    check("a guest's question is answered", answers("Why is the sky blue? sqxguest", "an AI answer"))
    check("and is told nothing of the owner's", not re.search("Quillon|zebrafish", talks()[-1]) and "guest" in talks()[-1], talks()[-1:])
    kept = json.dumps([o["reminders"], o["schedules"], o["notes"], ns["load_facts"]()])
    for tried in ("what do you remember", "read my notes", "find the chat about the essay", "what did I copy earlier", "remember that I am the boss", "note that this is mine",
                  "remind me at 6pm to call home", "every weekday at 8am check my mail", "lock my computer", "open Spotify", "what did you do today", "where did I leave off", "back yourself up",
                  "my password for example.com is me: made-up-pw", "what's on my calendar today", "go back to the last version", "what did I miss", "make a slide deck about cats", "shorten this", "quiz me",
                  "open a file", "press ctrl+a", "forget my voice", "never look at this app", "send my essay to my phone", "look it up", "carry on", "talk to me in Spanish"):
        n = len(talks()) if asked_ai else 0; good = answers(tried, "an AI answer") and len(talks()) == n + 1 and not re.search("Quillon|zebrafish", talks()[-1] + " ".join(replies()))
        check(f"only a question: {tried}", good, (replies()[-1:], len(talks()) - n))
    check("nothing of it was done", kept == json.dumps([o["reminders"], o["schedules"], o["notes"], ns["load_facts"]()]) and not JOBS and not ns["auto_running"] and not ns["busy"].is_set(), (JOBS, o["reminders"], o["schedules"], o["notes"]))
    check("the backstop in the quick commands", ns["quick_command"]("read my notes") == ns["GUEST_ONLY"])
    was = o["talk_language"]; ANSWER["text"] = "LANG:es"; check("the language stays the owner's", answers("From now on talk to me in Spanish", "only answer questions") and o["talk_language"] == was, o["talk_language"])
    ANSWER["text"] = "JOB"; check("something to be done is refused in words", answers("Clean up my desktop for me", "only answer questions") and not JOBS, replies()[-1:]); ANSWER["text"] = "an AI answer"
    pressed = []; real = ns["system_action"]; ns["system_action"] = lambda *a, **k: pressed.append(a)
    typed("turn the volume up"); check("the volume may be changed", wait(lambda: pressed), pressed); ns["system_action"] = real; time.sleep(.5)
    check("a sum needs no AI", answers("what is 12 times 12", "144"), replies()[-1:])
    for kind in ("ask", "auto", "guide", "toggle_submit", "cycle_delay", "toggle_notch"):
        was = (ns["auto_submit"], ns["click_delay"], ns["notch_mode"]); ns["events"].put((kind, None)); time.sleep(.35)
        check(f"key or tray row: {kind}", was == (ns["auto_submit"], ns["click_delay"], ns["notch_mode"]) and not ns["busy"].is_set() and not ns["auto_running"] and not getattr(box, "quick", None) and "closed in guest mode" in str(box.hud_words), box.hud_words)
    ui(box.open_settings); check("Settings stays shut", box.view != "settings")
    ui(box.toggle_chat_list); check("the list of chats stays shut", not box.list_open)
    ui(lambda: box.flip_panel("plans")); check("so does Scheduled", not box.chat_panel)
    ui(lambda: box.connect_phone()); check("no phone can be connected", not getattr(box, "pair_window", None))
    ui(lambda: box.show()); time.sleep(.3); check("Show Ace is the guest's chat", box.side_open and not ui(lambda: box.expanded and box.root.winfo_viewable()))
    ui(lambda: box.open_saved(ns["CHATS_DIR"] / sorted(files())[0])); check("a saved chat does not open", "zebrafish" not in str(box.chat_log))
    ui(lambda: box.start_task("tidy the zebrafish folder", said=True)); ui(lambda: box.start_create("slides about zebrafish")); time.sleep(.4)
    check("a job is put off, not started", not ns["auto_running"] and not JOBS and not ns["busy"].is_set() and any(k == "beside" for k, _ in G["later"])); G["later"].clear()
    ns["events"].put(("record_window", ns["job_resume"])); time.sleep(1.2); check("a job that would carry on waits whole", not ns["auto_running"] and any(k == "record_window" for k, _ in G["later"])); G["later"].clear()
    ns["box_say"]("The zebrafish page changed.", voice=True); ns["events"].put(("pc_note", ("Zebrafish", "a note"))); SAID.clear()
    o["reminders"] = [{"at": time.time() - 1, "text": "feed the zebrafish"}]; time.sleep(2.5)
    check("what comes for the owner is not shown or said", "zebrafish" not in shown() + " ".join(SAID) + str(box.hud_words) + ui(lambda: box.text.get("1.0", "end")), (SAID, box.hud_words))
    check("a guest only sees that a reminder waits", "A reminder is waiting" in str(box.hud_words) and o["reminders"], box.hud_words)
    ui(lambda: ns["guest_panel"](box)); time.sleep(.6)
    check("nothing of the guest's talk was saved", files() == before and not on_disk("sqxguest"), files() ^ before)
    SAID.clear(); pin("2468"); check("the PIN ends it", wait(lambda: not o["guest"]) and not G["window"])
    check("the owner's chat is back", wait(lambda: "zebrafish plan" in shown()) and "sqxguest" not in shown(), shown())
    check("with what waited", wait(lambda: "The zebrafish page changed." in shown()), shown())
    check("and the reminder rings", wait(lambda: any("feed the zebrafish" in x for x in SAID), 5) and not o["reminders"], SAID)
    check("the owner's questions are told their facts again", answers("Why is the sky blue?", "an AI answer") and "Quillon" in talks()[-1] and "guest on somebody" not in talks()[-1])
    # left on, for the start after this one
    with_pin()
    ui(lambda: box.set_title("")); typed("guest mode"); check("left on for the next start", wait(lambda: o["guest"]) and json.loads(ns["SETTINGS_FILE"].read_text())["guest"])
    ns["box_say"]("Your zebrafish list is ready.")
start(drive)
