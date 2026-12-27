""""Walk me through this": the words for it, the steps read from an answer, and moving between them."""
import json, os, re, sys, threading, time
sys.path.insert(0, os.path.dirname(__file__))
from load import load
timers, looked = [], []
ns = load(["WALK", "WALK_FOR", "WALK_THING", "WALK_START", "WALK_NEXT", "WALK_AGAIN", "WALK_BACK", "WALK_STOP", "WALK_EAR", "WALK_DONE", "WALK_ASK", "WALK_NUMBERS", "walk_read", "walk_odd", "walk_get", "walk_on", "walk_open",
           "walk_line", "walk_words", "walk_asks", "walk_say", "walk_time", "walk_stop", "walk_reply", "walk_command", "say_plain", "READ_OUT"],
          {"reminder_command": lambda t: timers.append(t) or "Timer set.", "front_page_words": lambda: ("Pancakes", "2 eggs, 300 ml milk. Mix. Bake for 20 minutes at 180 degrees."), "ATTACHED": {"name": "", "text": ""},
           "short_text": lambda p, small=True: looked.append(small) or world["answers"].pop(0), "walk_begin": lambda photo=None, talked=False: world.update(talked=talked) or "BEGIN", "capture_png": lambda rect: (b"png", None), "monitor_under_mouse": lambda: None,
           "look_text": lambda p, png: world.get("seen", ""), "background_busy": lambda: world.get("busy", False), "background_stop": lambda: world.update(busy=False), "STOP_WORDS": __import__("re").compile("stop|cancel(?: that)?")})
world = {"answers": []}
bad = 0
def check(name, good, extra=""):
    global bad
    bad += not good
    print(("PASS " if good else "FAIL ") + name, extra if not good else "")
plain = ns["say_plain"]
for words in ("Walk me through this", "walk me through this recipe", "talk me through it step by step", "guide me through the instructions", "read this to me one step at a time", "read the recipe step by step", "one step at a time", "give me the steps one at a time"):
    check(f"starts it: {words!r}", ns["WALK_START"].fullmatch(plain(words)), plain(words))
for words in ("walk me through my essay outline ideas", "take me through the tunnel", "read this", "walk the dog", "next", "tell me about this", "how do i walk through this level"):
    check(f"does not: {words!r}", not ns["WALK_START"].fullmatch(plain(words)))
for words in ("Next.", "okay next", "next step", "go on", "again", "repeat that", "go back", "stop", "never mind", "say that again", "what's next?", "continue"):
    check(f"heard with no name: {words!r}", ns["WALK_EAR"].fullmatch(plain(words)), plain(words))
for words in ("okay", "yes", "got it", "what's next week looking like", "stop hitting your brother", "come back here", "done", "the next one is mine", "I'll go back later"):
    check(f"left alone with no name: {words!r}", not ns["WALK_EAR"].fullmatch(plain(words)))
read = ns["walk_read"]
check("a list of steps", read('Sure: {"name": "pancakes", "steps": ["1. Mix.", "Step 2: Bake.", "", 3]}') == ("pancakes", ["Mix.", "Bake."]), read('{"name": "pancakes", "steps": ["1. Mix.", "Step 2: Bake.", "", 3]}'))
check("nothing in it", read('{"name": "", "steps": []}') is None and read("no idea") is None and read("{broken") is None and read("[1]") is None)
odd = ns["walk_odd"]
check("a number that is not there is found", odd(["Bake 20 minutes at 180.", "Bake 25 minutes."], "Bake for 20 minutes at 180 degrees") == [1])
check("a written-out one is there", odd(["Add 2 eggs.", "Add 1,000 g."], "two eggs and 1000 g") == [], odd(["Add 2 eggs.", "Add 1,000 g."], "two eggs and 1000 g"))
good, wrong = json.dumps({"name": "pancakes", "steps": ["Mix 2 eggs.", "Bake 20 minutes."]}), json.dumps({"name": "pancakes", "steps": ["Mix 2 eggs.", "Bake 45 minutes."]})
world["answers"] = [good]; got = ns["walk_get"]()
check("the quick model is enough when its numbers are right", got == ("pancakes", ["Mix 2 eggs.", "Bake 20 minutes."]) and looked == [True], (got, looked))
del looked[:]; world["answers"] = [wrong, good]; got = ns["walk_get"]()
check("a wrong number: the bigger one is asked", got[1][1] == "Bake 20 minutes." and looked == [True, False], (got, looked))
world["answers"] = [wrong, wrong]; got = ns["walk_get"]()
check("still wrong: it says so", got[1][1] == "Bake 45 minutes. Check that number on the page.", got)
world["answers"] = ["", ""]; check("no steps", ns["walk_get"]() is None)
W, reply = ns["WALK"], lambda words: ns["walk_reply"](plain(words))
check("nothing going on: next is not taken", reply("next") is None and reply("stop") is None)
W.update(on=True, steps=["Mix 2 eggs.", "Bake for 20 minutes.", "Cool it."], at=0, name="pancakes", touched=time.time(), aloud=True)
check("next", reply("next") == "Step 2 of 3. Bake for 20 minutes.", reply("again"))
check("again", reply("say that again") == "Step 2 of 3. Bake for 20 minutes.")
check("a timer for it", reply("set a timer for that") == "Timer set." and timers == ["set a timer for 20 minutes"], timers)
check("done moves on, when the name was said", reply("done") == "Step 3 of 3, the last one. Cool it.", reply("again"))
check("back", reply("go back") == "Step 2 of 3. Bake for 20 minutes.")
check("jump", reply("go to step one") == "Step 1 of 3. Mix 2 eggs." and reply("step 9") == "There are only 3 steps. You're at step 1.")
check("where am i", reply("how many are left") == "Step 1 of 3. 2 more after this one.", reply("how many are left"))
for words in ("How hot was the oven?", "how much milk", "is it 20 minutes", "wait, what did you say"):
    check(f"about it: {words!r}", ns["walk_asks"](words))
for words in ("What's on my screen", "what's the weather", "open Spotify", "play some music"):
    check(f"not about it: {words!r}", not ns["walk_asks"](words))
check("the model knows the step", "step 1" in ns["walk_words"]() and "Bake for 20" in ns["walk_words"]())
check("stop", reply("stop").startswith("Okay, stopped at step 1 of 3") and not ns["walk_on"]() and reply("next") is None)
check("carry on", reply("carry on with the steps") == "Step 1 of 3. Mix 2 eggs." and ns["walk_on"]())
check("other words are left alone", reply("open spotify") is None and reply("okay") is None)
reply("next"); reply("next"); check("the end", reply("next") == "That was the last step. All done." and not ns["walk_on"]())
W.update(on=True, touched=time.time() - 3000); check("it ends by itself", not ns["walk_open"]() and ns["walk_words"]() == "")
W.update(on=True, touched=time.time()); long = "Do a thing. " * 60; W["steps"][W["at"]] = long
ns["walk_command"]("again"); check("a long step is said whole", ns["READ_OUT"]["text"].endswith(long))
W.update(on=False); world["answers"] = ["", ""]; world["seen"] = good; got = ns["walk_get"](); check("no steps in the page or the attached file: the screen is looked at", got and got[1], got)
reply("walk me through it"); check("it may be what was just talked about", world["talked"] is True); reply("walk me through this recipe"); check("a named thing is not", world["talked"] is False)
W.update(on=True, touched=time.time(), at=0); check("pause is for the music", reply("pause") is None and W["on"] and not ns["WALK_EAR"].fullmatch("pause")); world["busy"] = True
check("stop ends what runs in the background too", reply("stop").startswith("Stopped that. Okay, stopped at step") and not world["busy"] and not W["on"])
print("all good" if not bad else f"{bad} FAILED"); sys.exit(bool(bad))
