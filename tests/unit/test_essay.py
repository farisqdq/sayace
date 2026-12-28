"""Help me plan my essay": the words that start it, the questions, and an outline that holds only what the student said."""
import os, re, sys, tempfile, types, zipfile
from pathlib import Path
sys.path.insert(0, os.path.dirname(__file__))
from load import load
bad = 0
def check(name, good, extra=""):
    global bad
    bad += not good; print(("PASS " if good else "FAIL ") + name, extra if not good else "")
HOME = Path(tempfile.mkdtemp()); MODEL = {"say": lambda prompt, small=True: ""}; ASKED = []; PAGE = {"now": None}; KEPT = {}
def short(prompt, small=True): ASKED.append((prompt, small)); return MODEL["say"](prompt, small)
ns = load(["ESSAY", "ESSAY_FILE", "ESSAY_KIND", "ESSAY_START", "ESSAY_MORE", "ESSAY_ASKS", "ESSAY_MOST", "ESSAY_WAIT", "ESSAY_LEADS", "essay_mine", "essay_ask", "essay_say", "essay_keep", "essay_begin", "essay_next",
           "essay_answer", "essay_lines", "essay_sort", "essay_parts", "essay_finish", "essay_command", "QUIZ", "quiz_answer", "STOP_WORDS", "say_plain", "doc_file", "free_name", "_XML", "_REL", "_xml_text"],
          {"DATA_DIR": HOME, "READ_OUT": {"text": ""}, "PHONE_ASIDE": "\x00", "private_here": lambda: "", "front_page_words": lambda: PAGE["now"], "ATTACHED": {"name": "", "text": ""}, "limited": lambda: False,
           "gemini_spare": lambda: False, "short_text": short, "look_text": lambda ask, png: "NONE", "capture_png": lambda where: (b"", 0), "monitor_under_mouse": lambda: 0, "study_mine": lambda: False, "options": {"voice_reply": True},
           "CALL": {"on": True}, "PORTAL": {"inside": True}, "made_folder": lambda: HOME, "log_error": lambda what: print("ERROR", what), "kept_save": lambda path, items: KEPT.update(now=items), "kept_load": lambda path, what: KEPT.get("now", [])})
ESSAY, QUIZ, start = ns["ESSAY"], ns["QUIZ"], ns["ESSAY_START"]
for words, topic in (("help me plan my essay", None), ("plan my essay with me", None), ("talk my essay out with me", None), ("help me start my history essay", None), ("lets plan my paper about the water cycle", "the water cycle"),
                     ("help me outline my essay on macbeth", "macbeth"), ("interview me about my essay", None), ("talk through my speech", None), ("help me plan an essay about why school should start later", "why school should start later")):
    found = start.fullmatch(words); check(f"starts it: {words!r}", found and found["topic"] == topic, found and found["topic"])
for words in ("write my essay", "write an essay about dogs", "plan my trip", "check my essay against the rubric", "outline this page", "find my essay about history", "help me plan a party", "make a report on sales", "open my essay",
              "plan my day", "turn in my essay", "read my essay"):
    check(f"does not: {words!r}", not start.fullmatch(words))
say = ns["quiz_answer"]
first = ns["essay_command"]("help me plan my essay about why school should start later", "Help me plan my essay about why School should start later.")
check("the topic in their own words", ESSAY["prompt"] == "why School should start later", ESSAY["prompt"])
check("the first question is asked, and all of it is said", first.endswith("tell a friend.") and "main point" in first and ns["READ_OUT"]["text"] == first and ns["essay_mine"](), first)
MODEL["say"] = lambda p, small=True: "What makes the first class so hard for you?"
two = say("Um, so school should start at nine because teenagers can't sleep early.")
check("the model's question, after their words", two == "What makes the first class so hard for you?" and ESSAY["area"] == "reason", (two, ESSAY["area"]))
check("it is told never to suggest anything", "Never suggest an answer" in ASKED[-1][0] and "teenagers can't sleep early" in ASKED[-1][0])
MODEL["say"] = lambda p, small=True: "Could it be that grades go up, for example?"
three = say("Nobody is awake in first period. Half the class has their head down.")
check("a question that gives an answer away is not used", three == "What backs that up? Something from the text, a fact, or something that happened.", three)
MODEL["say"] = lambda p, small=True: "What happened in that class?" if "was short" in p else ""
four = say("My chemistry class."); check("a short answer: asked for more, once", four == "What happened in that class?" and ESSAY["area"] == "proof", four)
five = say("Test."); check("and then on to the next", five == "What's another reason?", five)
check("say that again", say("say that again") == five); check("so far", "Nobody is awake" in say("what do i have so far"))
six = say("scratch that"); check("scratch that: the last one is asked again", six.endswith("What happened in that class?") and len(ESSAY["log"]) == 3, (six, ESSAY["log"]))
say("Three people failed the test we had at eight."); seven = say("I don't know")
check("no second reason: what backs it up is not asked for", seven.startswith("That's fine. What would somebody say who disagrees"), seven)
eight = say("They'd say practice ends too late then. But practice could be before school."); check("then the ending", eight == "Why does it matter? What should the reader be left with?", eight)
check("kept as it goes", len(KEPT["now"][0]["log"]) == 5)
stopped = say("stop"); check("stop: kept, and how to go on", "carry on with my essay" in stopped and not QUIZ["on"], stopped)
log = list(ESSAY["log"]); ESSAY.update(log=[], prompt="", asked="")
back = ns["essay_command"]("carry on with my essay"); check("carry on, after a restart too", back == "You have 5 answers so far. Why does it matter? What should the reader be left with?" and ns["essay_mine"]() and ESSAY["log"] == log, back)
sorted_by = '{"parts": [{"kind": "point", "lines": [1]}, {"kind": "reason", "lines": [2, 3, 4, 5, 2, 99]}, {"kind": "made up", "lines": [6]}, {"kind": "other", "lines": [6]}]}'
MODEL["say"] = lambda p, small=True: sorted_by
done = say("It matters because sleep is health."); path = next(HOME.glob("Outline*.docx"))
check("after the last question the outline is made", done.startswith("Your outline is done, with 1 reason, all in your own words.") and not QUIZ["on"], done)
with zipfile.ZipFile(path) as pack: text = re.sub(r"<[^>]+>", "|", pack.read("word/document.xml").decode()); text = re.sub(r"\|+", "|", text).replace("&#8226;", "*")
check("the file is named after the topic", path.stem == "Outline - why School should start later", path.stem)
check("their sentences, less the um", "|School should start at nine because teenagers can't sleep early.|" in text.replace("&#x27;", "'").replace("&apos;", "'"), text)
check("each once", text.count("Half the class has their head down.") == 1, text)
check("what was not placed is not lost", "|Also said|" in text and "But practice could be before school." in text and "It matters because sleep is health." in text, text)
check("what is still missing is said", "There's no ending yet." in done and "|Still to do|" in text, (done, text))
known = {"Essay outline", "why School should start later", "My main point", "Reason 1", "What somebody might say against it", "Also said", "Still to do", "There's no ending yet.", "*", ""}
theirs = {re.sub(r"\s+", " ", t) for _a, t in ns["essay_lines"](log + [["end", "", "It matters because sleep is health."]])}
extra = [bit for bit in text.replace("&#x27;", "'").replace("&apos;", "'").split("|") if bit.strip() and bit not in known and bit not in theirs and "xml" not in bit]
check("nothing in it that the student did not say", not extra, extra)
MODEL["say"] = lambda p, small=True: ""; ns["essay_command"]("plan my essay about dogs", "plan my essay about dogs")
for words in ("Dogs are better than cats.", "They listen to you.", "My dog comes when I call.", "They keep you fit.", "I walk three miles a day with mine.", "Cats are less work. But work is the point."): last = say(words)
done = say("okay I'm done"); path = HOME / "Outline - dogs.docx"
with zipfile.ZipFile(path) as pack: text = re.sub(r"\|+", "|", re.sub(r"<[^>]+>", "|", pack.read("word/document.xml").decode()))
check("without any AI: sorted by what was asked", text.index("Reason 1") < text.index("My dog comes") < text.index("Reason 2") < text.index("three miles") < text.index("against it") < text.index("Cats are less work") and "2 reasons" in done, (done, text))
PAGE["now"] = ("English 10", "Assignment. Explain how Jonas changes in The Giver. Due Friday."); MODEL["say"] = lambda p, small=True: "Explain how Jonas changes in The Giver."
seen = ns["essay_command"]("help me plan my essay"); check("the question on the page is found and read back", "I see it: Explain how Jonas changes in The Giver. I'll ask" in seen, seen)
PAGE["now"] = None; seen = ns["essay_command"]("help me plan my essay"); check("nothing on the screen: it asks", seen.startswith("What's the essay about?"), seen)
seen = say("How Jonas changes in The Giver"); check("and takes the answer as the question", ESSAY["prompt"] == "How Jonas changes in The Giver" and "main point" in seen, seen)
check("done with nothing said", say("done").startswith("There's nothing to write down yet"))
check("other words are left alone", ns["essay_command"]("open spotify") is None and ns["essay_command"]("carry on") is None)
ns["CALL"]["on"] = False; ns["READ_OUT"]["text"] = "x"; ns["essay_command"]("plan my essay about cats", "plan my essay about cats"); check("typed: nothing is read out", ns["READ_OUT"]["text"] == "x")
print("all good" if not bad else f"{bad} BAD"); sys.exit(bool(bad))
