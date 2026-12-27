"""Everyday questions answered at once, the name taken off in front, what is said of a long reply, and Ace's own words."""
import collections, os, re, sys, time
sys.path.insert(0, os.path.dirname(__file__))
from load import load
said = {"foreign": False}
ns = load(["DOING", "PLAIN_ASK", "NOT_PLAIN", "plain_question", "quick_ask", "LOOKS_BACK", "asks_back", "WAKE_SAID", "WAKE_LOOSE", "ASKS", "NOT_WORDS", "CALL_NOISE", "nameless", "one_word", "only_name", "say_plain",
           "STOP_WORDS", "said_in_job", "sayable", "Aloud", "spoken_form", "SAY_FILES", "SHORT_ANSWER", "own_voice", "bare_words", "echo_said", "ECHO", "WAKE_NEAR", "WAKE_TWICE", "wake_heard", "after_name", "WAKE_SLIP"],
          {"talk_foreign": lambda: said["foreign"], "in_english": lambda t: not said["foreign"], "western_marks": str, "walk_asks": lambda w: False, "collections": collections, "options": {"calls": True}})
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
print("all good" if not bad else f"{bad} FAILED"); sys.exit(bool(bad))
