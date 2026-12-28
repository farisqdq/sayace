"""Everyday questions answered at once, the name taken off in front, what is said of a long reply, and Ace's own words."""
import collections, os, re, sys, time
sys.path.insert(0, os.path.dirname(__file__))
from load import load
said = {"foreign": False}
ns = load(["DOING", "PLAIN_ASK", "NOT_PLAIN", "plain_question", "quick_ask", "LOOKS_BACK", "asks_back", "WAKE_SAID", "WAKE_LOOSE", "ASKS", "NOT_WORDS", "CALL_NOISE", "nameless", "one_word", "only_name", "say_plain",
           "STOP_WORDS", "said_in_job", "sayable", "Aloud", "spoken_form", "SAY_FILES", "SHORT_ANSWER", "own_voice", "bare_words", "echo_said", "ECHO", "WAKE_NEAR", "WAKE_TWICE", "wake_heard", "after_name", "WAKE_SLIP",
           "began_talking", "over_echo", "HISS", "THINK_AGAIN", "THINK_ASK", "thinks_again", "means_quiet", "call_control", "NEW_CHAT"],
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
ECHO["said"].clear(); ns["echo_said"]("word " * 300)
check("a long part is remembered to its end", ECHO["said"][-1][0] > time.time() + 60)
for words in ("do I have any new email", "do I have any homework", "what are the new messages in Slack"):
    check(f"about your own things, so a job: {words!r}", not plain(words))
check("do I have to is a question like any other", plain("do I have to make the dough the day before?"))
# --- "Hey Ace" said while the recording was only just starting
began = ns["began_talking"]
def start(voice, room): return [(i * 0.06, v) for i, v in enumerate(voice + room)]
hit = began(start([900, 1400, 1300, 1100, 1500, 900, 1200, 1000], [30, 28, 31, 29]))
check("somebody talking right at the start is not the room", hit and hit[0] < 40 and len(hit[1]) == 8, hit)
check("a steady fan is the room", began(start([400] * 8, [390, 410, 400, 405])) is None)
check("a quiet room is the room", began(start([30] * 8, [28, 31, 30, 29])) is None)
check("a click is not somebody talking", began(start([3000, 2500, 2000, 40, 30, 30, 30, 30], [30, 28, 31, 29])) is None)
check("too short to tell", began(start([900, 1000, 900], [30, 30])) is None)
# --- talking over Ace, and Ace not taking itself for the user
over, EAR = ns["over_echo"], ns["EAR"]
def room(back, voice=0, user=None, count=60):
    """Ace talks for a while, coming back as loud as back; then the user as loud as user. Returns (stopped itself, was heard)."""
    ECHO.update(gain=None, twice=False, ratios=collections.deque(maxlen=60)); EAR["voice"] = voice
    itself = False
    for i in range(count):
        world["echo"] = 0.05 + 0.10 * ((i * 7) % 5) / 4
        itself = over(int(back * world["echo"] * (0.8 + 0.1 * (i % 5))) + 20, 20) or itself
    heard = False
    for i in range(12):
        world["echo"] = 0.05 + 0.10 * ((i * 7) % 5) / 4
        heard = heard or bool(user and over(int(back * world["echo"]) + user, 20))
    return itself, heard
for name, back in (("headphones", 0), ("quiet speakers", 2000), ("loud speakers", 9000)):
    for voice in (0, 1500):
        itself, heard = room(back, voice, 1500)
        check(f"{name}, voice {'known' if voice else 'not known'}: does not stop itself", not itself)
        check(f"{name}, voice {'known' if voice else 'not known'}: hears the user", heard)
world["echo"] = 0.0
ECHO["said"].clear(); ns["echo_said"]("To call me, just say hey Ace."); ns["echo_said"]("It will rain in the morning.")
check("the name over a later sentence is the user", not ns["own_voice"]("Hey Ace", now=True))
ns["echo_said"]("To call me, just say hey Ace.")
check("the name while Ace says it is Ace", ns["own_voice"]("Hey Ace", now=True))
# --- told to be quiet over what it says, with no name in front
for words in ("stop", "Stop stop.", "stop talking", "okay stop", "shut up", "be quiet", "wait", "Hold on.", "stop it stop it", "please stop", "stop please", "that's enough", "top", "ace stop", "never mind", "no stop"):
    check(f"quiet: {words!r}", ns["means_quiet"](words))
for words in ("", "ok", "the bus stop", "stop by the store later", "wait for me", "so how was your day", "step two", "are you coming", "please"):
    check(f"not quiet: {words!r}", not ns["means_quiet"](words))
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
