"""Tables, phrases (with near misses), the words in other languages, and downloads from a stand-in web server."""
import json, os, re, threading, time, hashlib, shutil, http.server, types
from load import ns
ok = []
def check(name, good, extra=""):
    ok.append(bool(good)); print(("PASS " if good else "FAIL ") + name, "" if good else repr(extra)[:600])
V, L, P, o = ns["VOICES"], ns["LANGUAGES"], ns["VOICE_PACKS"], ns["options"]
facts = {v["name"][:-5]: v for v in json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "voices.json")))}

# ---- tables
check("seven English voices, alan first and the default", len(V) == 7 and list(V)[0] == "alan" and o["voice_name"] == "alan")
check("every sha is 64 hex", all(re.fullmatch(r"[0-9a-f]{64}", p[1]) and re.fullmatch(r"[0-9a-f]{64}", p[3]) for p in P.values()))
check("every size matches the facts", all((p[0], p[1], p[2], p[3], p[4]) == (facts[b]["path"], facts[b]["sha"], facts[b]["size"],
      facts[b]["jsha"], facts[b]["jsize"]) for b, p in P.items()))
check("alan is the file Ace already has", ns["pack_files"]("en_GB-alan-medium")[0][:3] == ns["SPEECH_FILES"][3][:3]
      and ns["pack_files"]("en_GB-alan-medium")[1][:3] == ns["SPEECH_FILES"][4][:3])
check("no duplicate friendly names", len({v[0] for v in V.values()}) == len(V))
check("no duplicate language names", len({ns["plain_words"](e[0]) for e in L.values()}) == len(L)
      and len({ns["plain_words"](e[1]) for e in L.values() if e[0] != e[1]}) == len(L) - 1)
check("every voice named has a pack", all(e[2] in P for e in L.values() if e[2]) and all(v[3] in P for v in V.values()))
bad = [(c, n) for c, e in L.items() for n in e[:2] if ns["language_code"](n) != c]
check("every language is reached by its English and own name", not bad, bad)
check("every language has stop, goodbye and a hello", all(e[3] and e[4] and e[5] for e in L.values()))
bad = [(c, w) for c, e in L.items() for i, english in ((3, "stop"), (4, "goodbye")) for w in e[i].split("|")
       if not (o.__setitem__("talk_language", c), ns["file_here"])[0] and False]
here = ns["file_here"]; ns["file_here"] = lambda name: True
bad = []
for c, e in L.items():
    o["talk_language"] = c
    for i, english in ((3, "stop"), (4, "goodbye")):
        for w in e[i].split("|"):
            if ns["talk_word"](w.capitalize() + ".") != english: bad.append((c, w, ns["talk_word"](w)))
check("stop and goodbye in each language become the English word", not bad, bad)
o["talk_language"] = "ar"
check("Arabic with its vowel marks and hamza still counts", ns["talk_word"]("تَوَقَّف!") == "stop" and ns["talk_word"]("إلى اللقاء") == "goodbye")
check("a sentence with the word in it is left alone", ns["talk_word"]("توقف عن ذلك غدا") == "توقف عن ذلك غدا")
check("Arabic words are not empty to bare_words", ns["bare_words"]("مرحبا يا صديقي") and ns["bare_words"]("مرحبا يا صديقي").count(" ") == 2)
check("call_control hears a translated goodbye", ns["call_control"](ns["talk_word"]("مع السلامة")) == "hang up")
o["talk_language"] = "zh"
check("Chinese is split letter by letter", len(ns["bare_words"]("我现在说中文")) == 11)
ns["ECHO"]["said"].clear(); ns["ECHO"]["said"].append((time.time(), ns["bare_words"]("今天天气很好，我们去公园吧")))
check("its own Chinese sentence is known as its own", ns["own_voice"]("今天天气很好") and not ns["own_voice"]("我想喝一杯咖啡"))
o["talk_language"] = "ar"
ns["ECHO"]["said"].clear(); ns["ECHO"]["said"].append((time.time(), ns["bare_words"]("الطقس جميل اليوم في المدينة")))
check("its own Arabic sentence is known as its own", ns["own_voice"]("الطقس جميل اليوم") and not ns["own_voice"]("أريد فنجان قهوة من فضلك"))
ns["ECHO"]["said"].clear()
o["talk_language"] = "en"
check("English bare_words is as before", ns["bare_words"]("Don't stop, café 5!") == "dont stop caf 5")

# ---- which voice says what
o["talk_language"] = "es"
check("an English notice is said by the English voice", all(ns["in_english"](t) for t in (
    "Done.", "On it.", "Your reminder: hand in the essay.", "I couldn't do that. Try again.", "Getting Arabic, about 250 MB. I'll switch when it's here.")))
check("Spanish is not taken for English", not any(ns["in_english"](t) for t in (
    "Ahora hablo español.", "Claro, no hay problema.", "Okay, claro que sí.", "Son las tres de la tarde.", "No, a mí me gusta.")))
o["talk_language"] = "ar"
check("Arabic/English by its letters", ns["in_english"]("Opening Spotify.") and not ns["in_english"]("افتح Spotify من فضلك الآن"))
o["talk_language"] = "zh"
check("Chinese sentences split after its full stop", ns["spoken_form"]("今天很好。你呢？我很好！") == "今天很好. 你呢? 我很好!", ns["spoken_form"]("今天很好。你呢？我很好！"))
o["talk_language"] = "ar"
check("Arabic question mark splits", "? " in ns["spoken_form"]("كيف حالك؟ أنا بخير."))
o["talk_language"] = "es"
long = ns["spoken_form"]("Esto es una frase muy larga de verdad. " * 20)
check("no English tail on another language", "screen" not in long and len(long) <= 420, long)
o["talk_language"] = "en"
check("English tail as before", ns["spoken_form"]("This is a long sentence, really. " * 20).endswith("on your screen."))
ns["file_here"] = here
o["talk_language"] = "ar"
check("without the speech model a remembered language counts as English", ns["talk_language"]() == "en")
o["talk_language"] = "en"

# ---- phrases
ran = []
ns["voice_change"] = lambda key, phone=False: ran.append(("voice", key)) or "v"
ns["switch_language"] = lambda code, phone=False: ran.append(("lang", code)) or "l"
ns["speed_change"] = lambda step: ran.append(("speed", step)) or "s"
ns["voice_listing"] = lambda: ran.append(("list", "")) or "x"
want = {("list", ""): ["what voices do you have", "What voices have you got?", "hey Ace, list your voices"],
    ("voice", "jenny_dioco"): ["change your voice", "use Jenny's voice", "Ace, use Jennys voice please", "switch to Jenny's voice", "talk like Jenny",
        "use a woman's voice", "use a female voice"],
    ("voice", "joe"): ["talk like Joe", "use Joe's voice", "can you talk like Joe", "use a man's voice"],
    ("voice", "amy"): ["use Amy's voice"], ("voice", "cori"): ["use Cori's voice"], ("voice", "kristin"): ["sound like Kristin"],
    ("voice", "bryce"): ["use Bryce's voice"], ("voice", "alan"): ["go back to your old voice", "use your normal voice"],
    ("speed", 1): ["talk faster", "can you speak a bit faster"], ("speed", -1): ["talk slower", "speak more slowly please"],
    ("speed", 0): ["normal speed", "talk at normal speed", "back to normal speed"],
    ("lang", "ar"): ["speak Arabic", "Speak Arabic, please.", "talk to me in Arabic", "can you speak Arabic"],
    ("lang", "es"): ["talk to me in Spanish", "speak to me in Spanish", "switch to Spanish", "speak Español"],
    ("lang", "fr"): ["switch to French", "change the language to French"], ("lang", "de"): ["let's speak German", "talk in German with me"],
    ("lang", "tr"): ["can you speak Turkish"], ("lang", "zh"): ["speak Mandarin"],
    ("lang", "en"): ["back to English", "speak English again", "go back to English", "switch to English"]}
for (kind, value), phrases in want.items():
    for said in phrases:
        ran.clear(); got = ns["voice_command"](said)
        # (from alan: the next voice is Jenny, and the first man other than alan is Joe)
        o["voice_name"], o["voice_was"] = "alan", "alan"
        check(f"{said!r} -> {kind} {value}", got and ran == [(kind, value)] or said.startswith("use a ") and ran and ran[0][0] == "voice"
              and V[ran[0][1]][2] == ("woman" if "female" in said or "woman" in said else "man"), ran)
ran.clear(); check("what languages do you speak", "Arabic" in (ns["voice_command"]("what languages do you speak") or "") and not ran)
near = ["speak to Jenny about the essay", "translate this to Spanish", "how do you say hello in French", "is Arabic hard", "learn Spanish",
    "speak Spanish to my boss", "talk to me about French history", "switch to Chrome", "change the language in Word to French",
    "open the French file", "talk like a pirate", "talk to Joe about the invoice", "use Jenny's computer", "use a woman's name",
    "what voices are in the choir", "change your mind", "talk faster than light is impossible", "slow down the video",
    "normal speed limit", "speak up", "back to English class", "my English is bad", "email Joe in French", "use haiku", "call Amy",
    "talk to Amy", "use the Alan key", "go back to your old job", "back to Spanish", "change the voice on my TV", "switch to dark mode",
    "talk to me", "say that in French", "do you speak whale", "use voice typing", "what language is this", "play Arabic music"]
for said in near:
    ran.clear(); got = ns["voice_command"](said)
    check(f"left alone: {said!r}", got is None and not ran, (got, ran))
check("empty, punctuation and very long text", all(ns["voice_command"](t) is None for t in ("", "  ", "?!", "speak Arabic " * 40)))
print("%d/%d END" % (sum(ok), len(ok)))
