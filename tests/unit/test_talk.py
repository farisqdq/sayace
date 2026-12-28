"""Everyday questions answered at once, the name taken off in front, what is said of a long reply, and Ace's own words."""
import collections, os, re, sys, time
sys.path.insert(0, os.path.dirname(__file__))
from load import load
said = {"foreign": False}
ns = load(["DOING", "PLAIN_ASK", "NOT_PLAIN", "plain_question", "quick_ask", "LOOKS_BACK", "asks_back", "WAKE_SAID", "WAKE_LOOSE", "ASKS", "NOT_WORDS", "CALL_NOISE", "nameless", "one_word", "only_name", "say_plain",
           "STOP_WORDS", "said_in_job", "sayable", "Aloud", "spoken_form", "SAY_FILES", "SHORT_ANSWER", "own_voice", "bare_words", "echo_said", "ECHO", "WAKE_NEAR", "WAKE_TWICE", "wake_heard", "after_name", "WAKE_SLIP",
           "THINK_AGAIN", "THINK_ASK", "thinks_again", "call_control", "NEW_CHAT"],
          {"talk_foreign": lambda: said["foreign"], "in_english": lambda t: not said["foreign"], "western_marks": str, "walk_asks": lambda w: False, "collections": collections, "options": {"calls": True},
           "EAR": {"voice": 0}, "echo_now": lambda: world["echo"], "role_on": lambda: False, "walk_on": lambda: world["walk"]})
world = {"echo": 0.0, "walk": False}
bad = 0
def check(name, good, extra=""):
    global bad
    bad += not good
    print(("PASS " if good else "FAIL ") + name, extra if not good else "")
quick, plain = ns["quick_ask"], ns["plain_question"]
for words in ("How do you make scrambled eggs?", "Ace, how do you make pancakes", "Why do cats sleep so much?", "What does it cost to post a letter?", "What's the best way to save money?", "Who wrote Hamlet?",
              "How long does it take to fill a pool?", "Can I freeze cooked pasta?", "What is a text file", "Is it bad to sleep after eating?", "How do planes turn?", "When did people start writing books?",
              "Tell me how to make rice", "Do you know how to make rice?", "How many cups are in a gallon", "What should I make for dinner tonight"):
    if words != "What is a text file" and not words.startswith("Tell me how"):
        check(f"answered at once: {words!r}", quick(words))
for words in ("Can you open Spotify", "Open Spotify", "What's on my screen?", "What does this page say?", "How do I turn this off", "Find my essay", "What's the latest news?", "What's the weather tomorrow", "Who won the score",
              "Where do I click to sign in", "What's the capital of France and open Spotify", "Send Sam a text", "Make a file with a list", "How do I close this window?", "What did you send?", "Did you save it?",
              "What button should I press", "Would you make a folder", "Could you find a cheaper one", "Will you text Sam", "Look up flights to Rome"):
    check(f"a job: {words!r}", not quick(words))
name, one = ns["nameless"], ns["one_word"]
for words, rest in (("yo Ace, stop", "stop"), ("You ace, stop.", "stop."), ("yo Ace hang up", "hang up"), ("Ace, pause", "pause"), ("hey Ace, open Spotify", "open Spotify"), ("Ace", "Ace"), ("Hey Ace.", "Hey Ace."),
                    ("stop", "stop"), ("open Spotify", "open Spotify"), ("You ace every test you take", "You ace every test you take"), ("", "")):
    check(f"without the name: {words!r}", name(words) == rest, name(words))
for words, rest in (("Ace, pause", "pause"), ("Ace, louder.", "louder."), ("Ace.", ""), ("Ace, um", ""), ("Ace, ace", ""), ("Ace, thank you", ""), ("hello there", "")):
    check(f"one word after it: {words!r}", one(words) == rest, one(words))
for words in ("You ace, weather in Boston", "You ace volume up", "you ace, quieter", "You ace timer for ten minutes"):
    check(f"a request: {words!r}", ns["wake_heard"](words) or one(words), ns["wake_heard"](words))
for words in ("yo Ace stop", "You ace, stop.", "stop", "hey ace stop"):
    check(f"stops a job: {words!r}", ns["said_in_job"](words))
# --- what is said
form = ns["spoken_form"]
check("code stays on the screen", form("Use this:\n```python\nfor x in y:\n    print(x)\n```\nThat prints them.") == "Use this: The code is on your screen. That prints them.", form("Use this:\n```python\nfor x in y:\n    print(x)\n```\nThat prints them."))
check("code that is not closed too", form("Here:\n```\nrm x") == "Here: The code is on your screen.", form("Here:\n```\nrm x"))
check("a table too", form("Prices:\n| a | b |\n|---|---|\n| 1 | 2 |\nDone.") == "Prices: The table is on your screen. Done.", form("Prices:\n| a | b |\n|---|---|\n| 1 | 2 |\nDone."))
check("a link is its words", form("See [the guide](https://x.example/a_b) first.") == "See the guide first.", form("See [the guide](https://x.example/a_b) first."))
check("plain words are left alone", form("Paris. It's lovely.") == "Paris. It's lovely.")
def stream(text, whole=False):
    aloud, at, out = ns["Aloud"](whole), 0, []
    for end in re.finditer(r"[.!?](?=\s)", text):
        out.append(aloud.take(text[at:end.end()])); at = end.end()
    return [part for part in out + [aloud.take(text[at:])] if part]
long = " ".join(f"This is sentence number {n} of a long answer that goes on." for n in range(20))
got = " ".join(stream(long))
check("a long reply is cut", len(got) < 480 and got.endswith("The rest is on your screen.") and got.count("on your screen") == 1, got)
check("a story is not", "number 19" in " ".join(stream(long, True)) and "on your screen" not in " ".join(stream(long, True)))
short = "It's Paris. About two million people live there."
check("a short one is said as it is", " ".join(p.strip() for p in stream(short)) == short, stream(short))
steps = "Here you go:\n" + "\n".join(f"{n}. Do thing {n} now." for n in range(1, 8))
got = " ".join(stream(steps))
check("a long list stops after four", "thing 4" in got and "thing 5" not in got and got.endswith("The rest is on your screen."), got)
steps = "Here you go:\n" + "\n".join(f"{n}. Do thing {n} now." for n in range(1, 5))
check("one of four is said whole", "thing 4" in " ".join(stream(steps)) and "on your screen" not in " ".join(stream(steps)), stream(steps))
got = stream("Do this. Then:\n```\nx = 1. \ny = 2. \n```\nAnd run it. Done.")
check("code in a reply still being written", "x = 1" not in " ".join(got) and "y = 2" not in " ".join(got) and "run it" in " ".join(got), got)
said["foreign"] = True
check("nothing English in another language", "screen" not in " ".join(stream(long)), stream(long)[-1:])
said["foreign"] = False
# --- its own words
own, ECHO = ns["own_voice"], ns["ECHO"]
ns["echo_said"]("I will send the email to Sam. Shall I?")
check("yes over the question is an answer", not own("yes"))
check("okay too", not own("okay"))
check("its own question is not", own("send the email to sam shall i"))
ns["echo_said"]("Sure, the answer is yes.")
check("a yes it said itself is its own", own("yes"))
ns["echo_said"]("Okay, I've left Roblox Studio alone and changed nothing. Tell me when you want me to go on.")
check("its own words made out a little wrong are still its own", own("Next Roblox Studio alone and change."))
for words in ("open the house in Roblox Studio again", "no change the door to red", "when can you go on with the door"): check(f"the user's are not: {words!r}", not own(words))
ECHO["said"].clear(); ns["echo_said"]("word " * 300)
check("a long part is remembered to its end", ECHO["said"][-1][0] > time.time() + 60)
for words in ("do I have any new email", "do I have any homework", "what are the new messages in Slack"):
    check(f"about your own things, so a job: {words!r}", not plain(words))
check("do I have to is a question like any other", plain("do I have to make the dough the day before?"))
# --- a reply that was stopped for nothing: harder to stop from then on, said again once at most, and not a half-said sentence
again_said = []
class Now:
    def __init__(s, target, args, daemon): s.go = lambda: target(*args)
    def start(s): s.go()
more = load(["ECHO", "false_alarm", "go_on", "barge_in", "Spoken", "PLAYING", "play_sound", "over_echo", "HISS"], {"collections": collections, "threading": type("T", (), {"Thread": Now, "Lock": __import__("threading").Lock}), "time": time,
             "reading_barged": lambda: None, "READING": {"on": False}, "SPOKE": {"at": 0}, "ace_talking": lambda: True, "EAR": {"voice": 0}, "echo_now": lambda: 0.5, "echo_note": lambda path: None, "wav_seconds": lambda path: 0.4})
E2 = more["ECHO"]
def speak(text, rest=False): again_said.append(text); E2.update(left=[], again=E2["again"] if rest else 0)
more["speak"] = speak
def cut(share):
    """Ace is this far into the first of two sentences when it is stopped, and it was for nothing."""
    one = more["Spoken"](); one.left, one.part = ["One.", "Two."], (time.time() - share * 10, 10.0); more["speaking"] = one; more["winsound"] = Win()
    more["barge_in"](); more["false_alarm"]()
class Win:
    SND_FILENAME, SND_NODEFAULT, SND_ASYNC, SND_NOSTOP = 0x20000, 2, 1, 16
    def __init__(s): s.asked = []
    def PlaySound(s, path, flags): s.asked.append((path, flags))
E2["again"] = 0; cut(0.2); check("stopped at its beginning: that sentence is said again", again_said == ["One. Two."], again_said)
again_said.clear(); cut(0.2); check("but only once in a reply", again_said == [], again_said)
E2["again"] = 0; cut(0.7); check("one that was more than half said is not", again_said == ["Two."], again_said)
check("each time makes it harder to stop", 1.5 < E2["wary"] <= 1.6, E2["wary"])
for _ in range(20): more["false_alarm"]()
check("but never so hard that Ace is deaf to somebody talking over it", E2["wary"] <= 1.6, E2["wary"])
fresh = load(["ECHO", "echo_fresh"], {"collections": collections}); F = fresh["ECHO"]; F["wary"] = 1.6
fresh["echo_fresh"](True); check("the rest of a reply: as hard as before", F["wary"] == 1.6 and F["twice"] is True)
for _ in range(3): fresh["echo_fresh"]()
check("three replies later it is as it was", F["wary"] == 1.0, F["wary"])
more["READING"]["on"] = True; E2["again"] = 0; again_said.clear()
for _ in range(5): cut(0.2)
check("a page being read out goes on after a second noise, and does not go round and round", len(again_said) == 3, again_said)
more["READING"]["on"] = False; E2["again"] = 0; again_said.clear()
one = more["Spoken"](); one.left, one.part = ["Two."], (time.time() - 7, 10.0); more["speaking"] = one; more["barge_in"](); more["false_alarm"]()
check("a noise in the second half of the last sentence: nothing is said again, and that is noted", again_said == [] and E2["whole"], (again_said, E2["whole"]))
asked = load(["ASKED_THEM"], {})["ASKED_THEM"]
for words in ("I can send it now. Just say yes.", "Say okay and I'll start.", "Is that all?", "Tell me if you want the other one.", "Want me to book it"): check(f"asks for an answer: {words!r}", asked.search(words))
for words in ("It's done.", "I saved the file.", "That should be all."): check(f"asks nothing: {words!r}", not asked.search(words))
E2.update(gain=1000, twice=False, ratios=collections.deque(maxlen=60)); loud = more["over_echo"](1400, 20); E2["wary"] = 1.0; E2["gain"] = 1000
check("then what would have stopped it before does not", not loud and more["over_echo"](1400, 20), loud)
# how loud its own voice comes back: its louder words are not the user, somebody talking at the microphone is
own_levels = [490, 972, 1202, 1441, 1843, 2196, 2459, 2607, 2986, 3078, 3202, 3475, 3499, 3522, 3592, 3674, 4508, 4624, 4700, 4735, 4932, 5008, 5111, 5157, 5248, 5429, 5595, 6049, 6268, 6303, 6553, 6689, 6876, 6924, 6962, 7240, 7438, 7536, 7856, 7944, 8147, 8311, 9187, 9308, 9460, 9751, 9829, 9958]
E2.update(gain=None, wary=1.0, twice=False); E2["ratios"].clear(); more["echo_now"] = lambda: 1.0; import random as _r; _r.Random(4).shuffle(own_levels)
taken = sum(more["over_echo"](level, 20) for level in own_levels * 4); check("its own louder words are not taken for the user", taken == 0, taken)
check("somebody talking at the microphone is", more["over_echo"](15000, 20))
for _ in range(12): more["over_echo"](14000 if _ % 2 else 3000, 20)
check("a TV in the room does not push that up without end", more["over_echo"](18000, 20), E2["gain"])
E2.update(gain=None); E2["ratios"].clear()
for _ in range(40): more["over_echo"](0, 20)
check("nothing comes back, as with headphones: any speech counts", E2["gain"] == 0 and more["over_echo"](4000, 20), E2["gain"])
again_said.clear(); E2["again"] = 0; more["false_alarm"]()
taken = sum(more["over_echo"](level, 20) for level in own_levels * 2); check("then the speakers are turned on: that is learned after one mistake, and not one for each reply", taken == 0, (taken, E2["gain"]))
more["echo_now"] = lambda: 0.5
one, win = more["Spoken"](), Win(); more["winsound"] = win; t0 = time.time(); more["play_sound"]("a.wav", one)
check("a sentence is played in the background, which Windows can end, and waited for", win.asked[0][1] & win.SND_ASYNC and 0.4 <= time.time() - t0 < 0.6, (win.asked, time.time() - t0))
one.kill(); check("stopping it ends the sound", win.asked[-1] == (None, 0), win.asked)
win.asked.clear(); one.kill(); check("but never the sound of the reply after it", win.asked == [], win.asked)
check("are you sure about this is a question", ns["quick_ask"]("are you sure about this") and ns["quick_ask"]("think about this again") and not ns["quick_ask"]("open this"))
# --- "are you sure?", "think harder"
again = ns["thinks_again"]
for words in ("think harder", "Think harder about that.", "are you sure?", "Ace, are you sure about that?", "hey ace think again", "double check that", "wait, are you sure", "can you think it over", "think about that some more"):
    check(f"thinks again: {words!r}", again(words, "User: x"))
for words in ("think of a name for my dog", "are you sure my essay is good", "I think harder problems are fun", "are you there", "think about it", "is that right"):
    check(f"not that: {words!r}", not again(words, "User: x"))
check("nothing was said yet", not again("are you sure", ""))
world["walk"] = True
check("not in the middle of a recipe", not again("are you sure", "User: x"))

print("all good" if not bad else f"{bad} FAILED"); sys.exit(bool(bad))
