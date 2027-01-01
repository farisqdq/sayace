"""A name of the user's own for Ace: what counts as it, what stays as it was said, and which names are refused. (5.74)"""
import os, sys, types
sys.path.insert(0, os.path.dirname(__file__))
from load import load
opts = {"calls": True, "own_name": "", "own_spelled": [], "own_also": True, "my_words": [], "wake": True, "safe": False}
LOOK, SAVED, SET, WAV = {}, [], [], {"s": 1.5}
import threading, time, re, io, wave
extra = dict(options=opts, wake={"said": ""}, save_settings=lambda: SAVED.append(dict(opts)), set_wake=lambda on: SET.append(on), quick_words=lambda path, hint: LOOK["f"](path, hint),
             wav_seconds=lambda p: WAV["s"], talk_foreign=lambda: False, NOT_WORDS={"you", "okay"}, CALL_NOISE={"you"}, speech_ready=lambda: False, threading=threading, apps_found={"list": []},
             mic_busy=threading.Event(), busy=threading.Event(), auto_running=False, MIC_TEST={"on": False}, said_once=lambda w: w, call_control=lambda w: "hang up" if w.strip(" .!").lower() in ("hang up", "goodbye") else None, wave=wave, STOP_WORDS=re.compile("stop|cancel|halt"))
names = """WAKE_SAID WAKE_NEAR WAKE_TWICE WAKE_LOOSE ASKS WAKE_SLIP wake_heard nameless only_name after_name to_ace NAME_HINT NAME_HINT_2 name_near request_in still_named COMMON_WORDS sounds_like word_near fix_words
 hearing_hint say_plain OWN_GREET OWN_LEAD OWN_EVERYDAY OWN_OTHERS OWN_TAKEN own_name own_ace own_names own_hint own_find own_heard own_typed name_words own_fault own_set own_spelling own_learn OWN_SET OWN_BACK OWN_ASK
 OWN_LEARN OWN_ONLY OWN_ALSO OWN_BESIDE own_command own_button own_asked own_pieces wav_sound wav_store""".split()
ns = load([n for n in names if n not in extra], extra)
bad = count = 0
def check(name, good, got=""):
    global bad, count
    count += 1; bad += not good
    print(("PASS " if good else "FAIL ") + name, repr(got) if not good else "")
def call_it(name, also=True, spelled=()): opts.update(own_name=name, own_also=also, own_spelled=list(spelled))
H, T = ns["own_heard"], ns["own_typed"]

# no name of their own: nothing at all is different
for said in ("Ace, open Spotify.", "Hey Jarvis, open Spotify.", "Friday is fine", "", "No, Ace, the other one.", "call Max", ", Jarvis."):
    check(f"no own name: {said!r} stays", H(said) == said and H(said, True) == said and T(said) == said)
asked = []; LOOK["f"] = lambda p, hint: asked.append(hint) or "Ace."
check("no own name: the same quick look", ns["name_words"]("x") == "Ace." and asked == [ns["NAME_HINT"]]); ns["name_words"]("x", again=True); check("  and the same second one", asked[-1] == ns["NAME_HINT_2"])
check("no own name: the hint for the speech model", ns["hearing_hint"]().startswith("Ace is a voice assistant on a Windows PC. Apps: "))
check("no own name: only Ace on show", ns["own_names"]() == '"Ace"' and ns["own_ace"]())

call_it("Jarvis")
for said, want in (("Jarvis.", "Ace."), ("Jarvis", "Ace"), ("Hey Jarvis!", "Hey Ace!"), ("You're Jarvis.", "Hey Ace."), ("yo, jarvis, open Spotify.", "Hey Ace, open Spotify."), ("Jarvis, open Spotify.", "Ace, open Spotify."),
                   ("Jarvis open Spotify", "Ace open Spotify"), ("No, Jarvis, the other one.", "No, Ace, the other one."), ("Stop, Jarvis.", "Stop, Ace."), ("Thank you, Jarvis.", "Thank you, Ace."), ("Jarvis hang up", "Ace hang up"), ("Jarvis goodbye", "Ace goodbye"), ("Jarvis can you open it", "Ace can you open it"), ("Jarvis: stop", "Ace: stop"),
                   ("Jervis, what time is it?", "Ace, what time is it?"), ("Jar vis, open it.", "Ace, open it."), ("Okay Jarvis, what's next?", "Hey Ace, what's next?"), ("Jarvis. What is seven times eight?", "Ace. What is seven times eight?")):
    check(f"{said!r}", H(said) == want, H(said))
for said in ("Jarvis is my favorite one.", "I told Jarvis to open it.", "Who is Jarvis?", "Call Jarvis", "Service is slow today.", "Just open it.", "Travis, come here.", "Hey guys.", "Ace, open Spotify.", "", "...", "Marvelous.", "Open Spotify, Jarvis.", "See you on Friday, Jarvis.", "Text my friend, Jarvis", "Jarvis can't make it Friday.", "Jarvis will be late, tell the team", "Jarvis, Sarah and Tom"):
    check(f"{said!r} is left alone", H(said) == said, H(said))
check("while it listens for the name, the name is enough", H("Jarvis I need some help with this", True) == "Ace I need some help with this" and H("Jarvis is here", True) == "Ace is here")
for said, rest in (("Jarvis, open Spotify.", "open Spotify."), ("Hey Jarvis. What is 7 times 8?", "What is 7 times 8"), ("You're Jarvis, turn it up.", "turn it up")):
    check(f"{said!r} wakes it with a request", ns["wake_heard"](H(said, True)) == rest.strip(" .?"), ns["wake_heard"](H(said, True)))
check("the name alone wakes it", ns["wake_heard"](H("Jarvis.", True)) == "" and ns["only_name"](H("Hey Jarvis!", True)))
check("it was said to Ace", ns["to_ace"](H("Jarvis, stop.")) and ns["to_ace"](H("Open it, Jarvis.")) and not ns["to_ace"](H("Jarvis is my friend.")))
check("without the name in front", ns["nameless"](H("Jarvis, stop.")) == "stop.", ns["nameless"](H("Jarvis, stop.")))
for said, want in (("Jarvis, open Spotify", "open Spotify"), ("hey jarvis open spotify", "open spotify"), ("Jarvis", "Jarvis"), ("Jarvis is a name", "Jarvis is a name"), ("No, Jarvis, stop", "No, Jarvis, stop"), ("what does Jarvis mean", "what does Jarvis mean"), ("Jarvis, Sarah and Tom", "Jarvis, Sarah and Tom"), ("Jarvis will be late, tell the team", "Jarvis will be late, tell the team"), ("Jervis, can you review this?", "Jervis, can you review this?"), ("Jarvis, I am here now", "Jarvis, I am here now"), ("thanks Jarvis", "thanks Jarvis")):
    check(f"typed: {said!r}", T(said) == want, T(said))
check("the speech model is told", ns["hearing_hint"]().startswith("Jarvis is a voice assistant") and "Jarvis" in ns["own_hint"]() and "Jarvis" in ns["own_hint"](True))
check("both on show", ns["own_names"]() == '"Jarvis" or "Ace"')

LOOK["f"] = lambda p, hint: "Hey Jarvis, open"
check("the quick look finds it", ns["name_near"]("x") == "Hey Ace, open", ns["name_near"]("x")); check("  and keeps what was made out", ns["wake"]["said"] == "Hey Jarvis, open")
LOOK["f"] = lambda p, hint: "Ace."; check("Ace works beside it", ns["name_near"]("x") == "Ace.")
check("a misspelled name in the whole sentence", ns["request_in"]("Charvis, open Spotify.", "Ace, open", "x") == "open Spotify", ns["request_in"]("Charvis, open Spotify.", "Ace, open", "x"))
heard = {"own": "He is.", "own2": "He is.", "ace": "Hey Ace.", "ace2": "Hey Ace!"}; seen = []
def look(p, hint): kind = "ace" if hint == ns["NAME_HINT"] else "ace2" if hint == ns["NAME_HINT_2"] else "own2" if "!" in hint else "own"; seen.append(kind); return heard[kind]
LOOK["f"] = look
check("Ace beside it: what sounds close is looked at with Ace's own hint", ns["name_words"]("x") == "Hey Ace." and seen == ["own", "ace"], seen)
for near in ("You're A.", "You'll ace what's the weather", "Nice.", "Eights, open Spotify", "Hey is it"): heard["own"] = near; seen.clear(); ns["name_words"]("x"); check(f"  {near!r} is", seen == ["own", "ace"], seen)
for far in ("The first turns slowly his head on.", "Your mother called.", "Turn it up.", "Okay."): heard["own"] = far; seen.clear(); check(f"  {far!r} is not", ns["name_words"]("x") == far and seen == ["own"], seen)
heard.update(own="Jarvis.", own2="Jarvis?"); seen.clear(); check("the bare name gets a second look", ns["name_words"]("x") == "Ace?" and seen == ["own", "own2"], seen)
heard.update(own2="The first turns slowly."); seen.clear(); check("  that finds out when it was something else", ns["wake_heard"](ns["name_words"]("x")) is None and seen == ["own", "own2"], seen)
heard.update(own="Jarvis, open Spotify."); seen.clear(); check("  with a request behind it, one look is enough", ns["name_words"]("x") == "Ace, open Spotify." and seen == ["own"], seen)
call_it("Jarvis", also=False); heard.update(own="Nice."); seen.clear(); check("  and with Ace off, one is always enough", ns["name_words"]("x") == "Nice." and seen == ["own"], seen)
LOOK["f"] = lambda p, hint: "Ace."
check("only the new name: Ace does nothing", ns["name_near"]("x") == "" and ns["name_words"]("x") == ""); check("  one name on show", ns["own_names"]() == '"Jarvis"' and not ns["own_ace"]()); check("  and it isn't in the hint", "Ace" not in ns["own_hint"]() + ns["own_hint"](True))
LOOK["f"] = lambda p, hint: "Ice."; ns["name_near"]("x"); check("  nor what sounds like Ace, said twice", ns["name_near"]("x") == "")
LOOK["f"] = lambda p, hint: "Jarvis."; check("  the new one does", ns["name_near"]("x") == "Ace.")

call_it("Jarvis", spelled=["chavez", "jar this"])
check("the way they say it", H("Chavez, open Spotify.") == "Ace, open Spotify." and H("Hey jar this, stop") == "Hey Ace, stop", H("Chavez, open Spotify."))
call_it("Friday")
for said in ("Friday is fine.", "Friday night lights", "Friday works for me", "Friday will work for me"): check(f"everyday word: {said!r} isn't the name", H(said, True) == said, H(said, True))
for said in ("Friday, open Spotify.", "Hey Friday I need help", "Friday.", "Friday what's the weather"): check(f"  {said!r} is", "Ace" in H(said, True), H(said, True))
call_it("Big Mac"); check("two words", H("Hey Big Mac, open it.") == "Hey Ace, open it." and H("Bigmac, open it.") == "Ace, open it." and H("Big trouble, open it.") == "Big trouble, open it.", H("Bigmac, open it."))
call_it("Max"); check("dictated whole: known to begin with the name", ns["own_find"]("Max, bring the form")); check("  and plain talk about Max isn't it", H("Max is coming over tonight.") == "Max is coming over tonight.")
for odd in ("Jar'vis", "x; rm", "J", "a b c", 5, None, "$(calc)", "Jarvis\n"): call_it(odd); check(f"a damaged setting {odd!r} counts as none", ns["own_name"]() == "" and H("Ace, stop") == "Ace, stop")

call_it("")
C = lambda said: ns["own_command"](ns["say_plain"](said), said)
check("call yourself Jarvis", "I'm Jarvis now" in (C("Call yourself Jarvis.") or "") and opts["own_name"] == "Jarvis" and SAVED[-1]["own_name"] == "Jarvis" and SET == [True], (C("Call yourself Jarvis."), opts))
check("what's your name", C("What's your name?") == "Jarvis. Ace works too.", C("What's your name?"))
check("only listen to Jarvis", "only listen to Jarvis" in C("Only listen to Jarvis") and not opts["own_also"]); check("  then its name is", C("whats your name") == "Jarvis."); check("  and Ace again", "both work" in C("Listen to Ace too") and opts["own_also"])
check("stop listening to Ace", "only listen to Jarvis" in C("stop listening to Ace")); check("only listen to somebody else is no command", C("only listen to Kanye") is None)
check("go back to Ace", C("Go back to Ace") == "Okay, I'm Ace again, and I don't listen to Jarvis anymore." and opts["own_name"] == "" and opts["own_also"], opts)
for said, name in (("change your name to Zephyr", "Zephyr"), ("I want to call you Samantha from now on", "Samantha"), ("your name is Nova now", "Nova"), ("rename yourself to big mac", "Big Mac"), ("From now on I'll call you Jarvis.", "Jarvis"), ("I want to call you Jarvis", "Jarvis"), ("call yourself McQueen", "McQueen"), ("call yourself Zoé", "")):
    opts["own_name"] = ""; told = C(said); check(f"{said!r}", opts["own_name"] == name, (told, opts["own_name"]))
opts["own_name"] = ""
for said in ("I'll call you Sarah.", "Can I call you Jarvis?", "Your name is Jarvis."): told = C(said); check(f"{said!r}: it says how, and changes nothing", "say: call yourself " in (told or "") and not opts["own_name"], told)
for said in ("I'll call you back", "I'll call you later", "can I call you tomorrow", "I'm going to call you on Monday", "can I call you Monday", "call Jarvis", "call mom", "your name is stupid", "what is his name", "name three countries", "change my name to Sam", "I want to call you an ambulance", "go back to the last version", "I'll call you soon", "I will call you soon.", "I'll call you anyway", "I'll call you shortly", "Can I call you instead?", "Let me call you Tuesday night", "Your name is wrong", "I want to call you soon", "I'll call you, Sarah.", "call yourself an assistant", "Soon I'll call you"):
    check(f"{said!r} is no new name", C(said) is None and not opts["own_name"], (C(said), opts["own_name"]))
for name in ("stop", "yes", "okay", "the", "mute", "open", "hey", "call", "J", "X2", "a", "Jarvis the third one"): told = ns["own_set"](name); check(f"{name!r} is refused, with a reason", not opts["own_name"] and ("wake up by accident" in told or "won't work" in told), told)
check("an accent is taken off", "I'm Zoe now" in ns["own_set"]("Zoé") and opts["own_name"] == "Zoe"); check("  an empty one is Ace", "Ace again" in ns["own_set"]("  ") and not opts["own_name"])
check("another one's name comes with a warning", "An iPhone answers to that too" in ns["own_set"]("Siri")); check("  so does an everyday word", "a word people say" in ns["own_set"]("Friday")); check("  and a short one", "It's short" in ns["own_set"]("Zeke"))
opts["wake"] = False; check("with the wake word off it says so", "wake word is off" in ns["own_set"]("Jarvis")); opts["wake"] = True
S = ns["own_spelling"]; call_it("Jarvis")
for raw, want in (("Charvis.", "charvis"), ("Hey Jarbus!", "jarbus"), ("Jar this", ""), ("Yes.", ""), ("What is the weather like today?", ""), ("Stop.", ""), ("Open it.", ""), ("Elephant.", ""), ("", "")): check(f"learned from {raw!r}: {want!r}", S(raw) == want, S(raw))
check("learning needs the microphone at the PC", "still being downloaded" in ns["own_learn"]()); threading.current_thread().phone = "x"; check("  and says so on the phone", "at your PC" in ns["own_learn"]()); check("  a new name from there is taken all the same", "I'm Nova now" in ns["own_set"]("Nova")); threading.current_thread().phone = None

# one recording of the name said three times, cut up at the quiet in between
import array, math, random, tempfile
from pathlib import Path
random.seed(4); spot = Path(tempfile.mkdtemp()) / "sa_name.wav"
def sound(parts): return b"".join(array.array("h", (int(random.randint(-25, 25) + loud * math.sin(i / 7)) for i in range(int(16000 * sec)))).tobytes() for sec, loud in parts)
for what, parts, many in (("three, calmly", [(.6, 0), (.5, 9000), (.9, 0), (.5, 7000), (.8, 0), (.6, 9000), (1.8, 0)], 3), ("three, in a row", [(.1, 0), (.5, 9000), (.45, 0), (.5, 9000), (.45, 0), (.5, 9000), (1.8, 0)], 3), ("one of two words", [(.5, 0), (.3, 9000), (.2, 0), (.4, 6000), (1.8, 0)], 1),
                          ("softly", [(.5, 0), (.5, 700), (.9, 0), (.5, 600), (1.8, 0)], 2), ("a click", [(.5, 0), (.05, 20000), (.9, 0), (.5, 9000), (1.8, 0)], 1), ("nothing", [(3, 0)], 0)):
    ns["wav_store"](spot, sound(parts)); pieces = ns["own_pieces"](spot); check(f"pieces: {what}", len(pieces) == many, len(pieces))
opts.update(own_name="", my_words=["Miller"]); check("My words work as before", ns["fix_words"]("call Muller now") == "call Miller now" and ns["fix_words"]("one meal please") == "one meal please", ns["fix_words"]("call Muller now"))
print(f"{count - bad}/{count} " + ("all good" if not bad else f"{bad} FAILED")); sys.exit(bool(bad))
