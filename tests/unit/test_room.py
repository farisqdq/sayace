"""Who a sentence in a call was meant for: goodbyes, "I was talking to you", saying it twice, and what the quick model's first letters do."""
import collections, queue, re, sys, threading, time, types
sys.path.insert(0, __file__.rsplit("/", 1)[0] if "/" in __file__ else ".")
from load import load

ok = []
def check(name, good, extra=""): ok.append(bool(good)); print(("PASS " if good else "FAIL ") + name, extra if not good else "")

clock = {"t": 1_000_000.0}
events, said = queue.Queue(), {"make": None}
ns = load(["SKIPPED", "ROOM", "ROOM_NOTE", "MEANT_YOU", "GOODBYE", "GOOD_THANKS", "own_name", "to_ace", "goodbye", "said_twice", "room_sure", "room_doubt", "room_check", "say_plain", "ASKED_THEM", "THINK_AGAIN",
           "wake_heard", "WAKE_SAID", "WAKE_LOOSE", "WAKE_SLIP", "ASKS"],
          {"collections": collections, "queue": queue, "threading": threading, "events": events, "options": {"room": True, "local_model": ""}, "log_error": lambda *a: said.update(error=a), "auto_running": False,
           "busy": types.SimpleNamespace(is_set=lambda: False), "QUIZ": {"on": False}, "READING": {"on": False}, "BOARD": {"win": None}, "READBACK": {"words": ""}, "ECHO": {"asked": False}, "provider": "claude",
           "CALL": {"on": True, "turns": 3, "named": 0}, "role_on": lambda: False, "walk_on": lambda: False, "guest_on": lambda: False, "claude_warm_ok": lambda: True,
           "talk_question": lambda words, context, spoken=True, room=False: ("haiku", (room, words)), "talk_ask": lambda model, ask, piece: said["make"](piece)})
ns["time"] = types.SimpleNamespace(time=lambda: clock["t"])
box = types.SimpleNamespace(chat_waiting=False, call_queue=[], chat_log=[])
def reply(text, ago=5): ns["ROOM"].update(last=text, said_at=clock["t"] - ago)
bye = lambda text: ns["goodbye"](box, text)

reply("Paris.")
for text in ("That's all.", "that is all, thanks", "Okay, that's everything.", "No, that's all for now.", "That'll be all.", "Thanks, that's all I need.", "Nothing else.", "Okay we're done.", "I'm done for today", "That's it for now.",
             "No thanks.", "No thank you.", "I'm good.", "No, I'm good, thanks.", "I'm all set."):
    check("goodbye: " + text, bye(text))
for text in ("That's all I know about frogs, what else is there?", "Is that all?", "That's it!", "That's all wrong.", "I'm good at math", "Thanks.", "Thank you.", "Are we done?", "I'm done with number three, what's next?", "No.", "No, thanks to him we lost.",
             "Tell him that's all", "What's that all about?", "I'm good with that, open it"):
    check("no goodbye: " + text, not bye(text))
reply("Want me to look it up?"); check("no thanks to a question is the answer to it", not bye("No thanks.") and not bye("I'm good.")); check("that's all ends it even then", bye("That's all."))
reply("Done. Anything else?"); check("anything else? no thanks", bye("No thanks.") and bye("No, I'm good."))
reply("Want me to look it up?", ago=300); check("a question from long ago is over", bye("No thanks."))
ns["ECHO"]["asked"] = True; check("a question of its own that was only said aloud", not bye("No thanks.")); ns["ECHO"]["asked"] = False
for name, on, off in (("QUIZ", {"on": True}, {"on": False}), ("READING", {"on": True}, {"on": False}), ("BOARD", {"win": 1}, {"win": None}), ("READBACK", {"words": "x"}, {"words": ""}), ("options", {"room": False}, {"room": True})):
    ns[name].update(on); check("not while something is going on: " + name, not bye("That's all.")); ns[name].update(off)
box.chat_waiting = "confirm"; check("not while it waits for a yes", not bye("That's all.")); box.chat_waiting = False

for text in ("I was talking to you", "No, I was talking to you.", "Yes you", "That was for you, bro", "I meant you", "bro I'm talking to you"):
    check("meant you: " + text, ns["MEANT_YOU"].fullmatch(ns["say_plain"](text)))
for text in ("I was talking to you about school", "Was that for you?", "Who are you talking to?", "you", "that was for my mom"):
    check("not that: " + text, not ns["MEANT_YOU"].fullmatch(ns["say_plain"](text)))

for text in ("Ace, open the door", "Hey Ace, what time is it?", "Open the calculator, Ace.", "Ace."): check("has the name: " + text, ns["to_ace"](text))
for text in ("Open the door for me", "Put it in that place", "I ran a race", "He needs some space."): check("has no name: " + text, not ns["to_ace"](text))

ROOM = ns["ROOM"]; reply("Paris."); doubt = lambda text, early=False: ns["room_doubt"](box, text, early)
check("a plain sentence may be for anybody", doubt("open the door for me") and doubt("open the door for me", True))
ROOM["skipped"].append(("Open the door for me, please.", clock["t"] - 10)); check("said twice: it was for Ace", not doubt("open the door for me please") and not doubt("I said open the door for me please"))
ROOM["skipped"].append(("I'm coming down now open the calculator", clock["t"] - 10)); check("said again without what came before it", not doubt("open the calculator")); ROOM["skipped"].pop()
check("something else said after it is not", doubt("what do you want for dinner")); clock["t"] += 80; check("and a minute later it is asked about again", doubt("open the door for me please")); ROOM["skipped"].clear()
ROOM["sure"].append(("move the box", clock["t"])); check("known to be for Ace", not doubt("move the box")); clock["t"] += 70; reply("Paris."); check("for a minute", doubt("move the box")); ROOM["sure"].clear()
ROOM["first"] = True; check("the first thing in a call is for Ace", not doubt("move the box", True)); ROOM["first"] = False
ns["CALL"]["named"] = 4; check("the name in this turn, looked at early", not doubt("move the box", True)); ns["CALL"]["named"] = 3; check("the name in the turn before is not this one's", doubt("move the box", True))
reply("Which one do you want?"); check("an answer to its question is for Ace", not doubt("the big one")); reply("Which one do you want?", ago=100); check("not an old question's", doubt("the big one")); reply("Paris.")
check("are you sure is for Ace", not doubt("are you sure?"))
for name, value in (("guest_on", lambda: True), ("role_on", lambda: True), ("walk_on", lambda: True), ("provider", "gemini"), ("auto_running", True), ("claude_warm_ok", lambda: False)):
    was, ns[name] = ns[name], value; check("never asked about: " + name, not doubt("move the box")); ns[name] = was
ns["options"]["room"] = False; check("never when it is off", not doubt("move the box")); ns["options"]["room"] = True

def tried(make, limit=4):
    said["make"] = make; began = time.monotonic(); ns["room_check"]("open the door", "", 7); kind, (call, words, answer) = events.get(timeout=limit); return answer, time.monotonic() - began
def bits(*texts, wait=0.0):
    def make(piece):
        for text in texts: piece(text); time.sleep(wait)
        return {"result": "".join(texts)}
    return make
skip = ns["SKIPPED"]
check("SKIP", tried(bits("SKIP"))[0] == skip); check("SKIP in bits", tried(bits("S", "K", "IP"))[0] == skip); check("quotes around it", tried(bits('"SKIP"'))[0] == skip)
check("JOB", tried(bits("JOB"))[0] == ""); check("a sentence that begins like it", tried(bits("S", "ure, opening it."))[0] == ""); check("Skipping is no SKIP", tried(bits("Skipping it."))[0] == "")
answer, took = tried(bits("J", "O", "B", wait=.6)); check("the first letter is enough", answer == "" and took < .4, took)
check("only the report, no bits", tried(lambda piece: {"result": "SKIP"})[0] == skip); check("an error means it was for Ace", tried(lambda piece: {"is_error": True, "result": "SKIP"})[0] == "")
check("nothing came", tried(lambda piece: {})[0] == ""); check("it broke", tried(lambda piece: 1 / 0)[0] == "" and "error" in said)
answer, took = tried(lambda piece: time.sleep(3.2) or piece("SKIP") or {}); check("too slow means it was for Ace", answer == "" and 2.3 < took < 2.9, took)
time.sleep(1); check("and it is told only once", events.empty())
# the answer to a question, said sentence by sentence as it is written: SKIP is never said
src = open(__import__("load").APP, encoding="utf-8").read(); body = src[src.index("def call_answer_now("):]; body = body[:body.index("\n\n\n")]
held = re.search(r'if call == "chat" or re\.match\(r"([^\n]+?)", said\["text"\]\)', body).group(1)
for text in ("S", "SK", "SKI", "SKIP", "SKIP.", '"SKIP', "J", "JOB", ""): check(f"held back while it can still be SKIP or JOB: {text!r}", re.match(held, text))
for text in ("So", "Sk", "Sure thing.", "SKIPPING it", "SKYPE is an app", "Paris"): check(f"said at once: {text!r}", not re.match(held, text))
after = re.search(r'if room and re\.match\(r"([^"]+)", answer\)', body).group(1)
check("SKIP is taken as SKIP only as a word", re.match(after, "SKIP") and re.match(after, " SKIP.") and not re.match(after, "SKIPPER is a brand") and not re.match(after, "Skip the first page."))
# are they still talking? A recording ends 0.7 seconds after the last sound, and its words come later still
ear = {"loud_at": 0.0, "ended": 0.0, "owed": False}; call = {"on": True, "muted": False, "parts": ""}
talk = load(["user_talking"], {"EAR": ear, "CALL": call}); talk["time"] = ns["time"]; now = clock["t"]
def at(loud, ended, **more): ear.update(loud_at=now - loud, ended=now - ended, owed=False); ear.update(more); return talk["user_talking"]()
check("talking just now", at(.2, 3)); check("0.65 to 1 s after they went on: its recording has not ended yet", at(.65, 3) and at(.8, 3) and at(1.0, 3)); check("it has ended and is being made out", at(1.0, .2, owed=True))
check("it has ended and was nothing", not at(1.0, .2)); check("a knock does not hold it up for long", not at(1.7, 9)); check("their question is over: the answer does not wait", not at(.9, .1))
call["on"] = False; check("not outside a call", not at(.2, 3)); call["on"] = True
print(f"{sum(ok)}/{len(ok)}")
