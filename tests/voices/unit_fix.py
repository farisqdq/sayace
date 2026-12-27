"""The review's fixes: hello never hangs up, a later choice wins over a download, which voice reads what, the phone."""
import json, threading, time, types, ast, re, inspect
from load import ns, path
ok = []
def check(name, good, extra=""):
    ok.append(bool(good)); print(("PASS " if good else "FAIL ") + name, "" if good else repr(extra)[:600])
o, L = ns["options"], ns["LANGUAGES"]
here = ns["file_here"]; ns["file_here"] = lambda name: True

# ---- hello is not goodbye
HELLO = {"it": "Ciao!|Ciao, Ace.", "fr": "Salut !", "cs": "Ahoj.|Čau!", "sk": "Ahoj|Čau", "pl": "Cześć!", "hu": "Szia!", "el": "Γεια σου!",
         "ko": "안녕!|안녕하세요", "nl": "Dag!", "da": "Hej hej!|Hej", "fi": "Moikka!|Moi", "sr": "Ћао|Ćao", "de": "Hallo|Servus", "es": "Hola", "sv": "Hej", "zh": "你好"}
bad = []
for code, words in HELLO.items():
    o["talk_language"] = code
    bad += [(code, w) for w in words.split("|") if ns["call_control"](ns["talk_word"](w)) or ns["STOP_WORDS"].fullmatch(ns["bare_words"](ns["talk_word"](w)))]
check("saying hello is never taken for goodbye or stop", not bad, bad)
missing = []
for code, entry in L.items():
    o["talk_language"] = code
    missing += [(code, w) for i, english in ((3, "stop"), (4, "goodbye")) for w in entry[i].split("|") if ns["talk_word"](w) != english]
check("every stop and goodbye word left still works", not missing, missing)

# ---- a later choice wins over a download started before it
ns["file_here"] = lambda n: n in HAVE or n.startswith("en_GB-alan")
HAVE, SAID, PHONE, SPOKEN, go, FAIL = set(), [], [], [], threading.Event(), [False]
ns["save_settings"] = lambda: None; ns["speech_ready"] = lambda: True
def fetch(files, told):
    go.wait(5)
    if FAIL[0]: raise ConnectionResetError("x")
    HAVE.update(f[3] for f in files)
ns["fetch_checked"] = fetch; ns["voice_news"] = lambda line, phone: SAID.append(line); ns["log_error"] = lambda w: None
def run(asked, fail=False, voice="alan", language="en", have=()):
    end = time.time() + 5
    while ns["FETCH"]["what"] and time.time() < end: time.sleep(0.02)
    go.clear(); SAID.clear(); HAVE.clear(); HAVE.update(have); FAIL[0] = fail
    o.update(voice_name=voice, voice_was="alan", talk_language=language); ns["WANTED"].update(voice="", language="")
    answers = [ns["voice_command"](one) for one in asked]
    go.set(); time.sleep(0.4)
    return answers
a = run(["speak Spanish", "back to English"])
check("Spanish then back to English stays English", o["talk_language"] == "en" and not SAID and a[1] == "Okay, we'll stay in English.", (a, o["talk_language"], SAID))
a = run(["use Jenny's voice", "use Alan's voice"])
check("Jenny then Alan keeps Alan", o["voice_name"] == "alan" and not SAID and a[1] == "Okay, I'll keep Alan's voice.", (a, o["voice_name"], SAID))
a = run(["use Jenny's voice", "use Alan's voice"], fail=True)
check("a download given up on fails without a word", not SAID, SAID)
a = run(["use Jenny's voice", "use Alan's voice", "use Jenny's voice"])
check("asked for again after changing their mind: it switches", o["voice_name"] == "jenny_dioco" and SAID == ["Hi, this is how I sound now."] and "switch when" in a[2], (a, o["voice_name"], SAID))
a = run(["speak French", "back to English", "speak French"])
check("the same for a language", o["talk_language"] == "fr" and "switch when" in a[2], (a, o["talk_language"]))
a = run(["use Jenny's voice", "use Amy's voice"])
check("a second voice that has to wait does not cancel the first", o["voice_name"] == "jenny_dioco" and "still getting Jenny" in a[1], (a, o["voice_name"]))
joe = {f[3] for f in ns["pack_files"]("en_US-joe-medium")}
a = run(["use Jenny's voice", "use Joe's voice"], have=joe)
check("a voice already here, picked meanwhile, stays", o["voice_name"] == "joe", (a, o["voice_name"]))
a = run(["use Alan's voice"])
check("nothing waiting: as before", a == ["I'm already using Alan's voice."], a)

# ---- which voice reads what, while another language is spoken
ns["file_here"] = lambda name: True
NOTICES = ["Nothing is running.", "Muted.", "Locked.", "Volume up.", "Timer set for 5 minutes.", "Restarting. I'll be back in about 20 seconds.",
    "I'm already using Jenny's voice.", "Your Claude plan has run out until 3 PM.", "Gemini key: none.", "Okay, changing that.", "Stopped.",
    "No backups are scheduled.", "Speed: slow.", "Opening Spotify.", "Here's what you missed.", "Ace was opened somewhere else.", "Undid the rewrite."]
THEIRS = {"de": ["Im Moment nicht.", "Am besten im Sommer.", "Ja, am Freitag.", "Ich bin mir nicht sicher, frag mich im Juli."],
    "da": ["Det må du have.", "Du kan have det godt."], "nl": ["Sorry, geen idee.", "Sorry, dat weet ik niet precies."],
    "fr": ["Sorry, je ne sais pas."], "es": ["No, no va a llover.", "Ahora hablo español."], "sv": ["Sorry, det vet jag inte."]}
for code, lines in THEIRS.items():
    o["talk_language"] = code; ns["MODEL_SAID"].clear()
    bad = [t for t in NOTICES if not ns["in_english"](t)]
    check(code + ": Ace's English notices are read by the English voice", not bad, bad)
    bad = [t for t in lines if ns["in_english"](t)]
    check(code + ": short replies in the language keep their own voice", not bad, bad)
# the model's own answer is known, whatever its words look like (through the real call_answer_now)
ANSWERS = {"de": "Im Jahr gibt es 365 Tage. Have fun, you know.", "ru": "iPhone 15 Pro Max", "ar": "استخدم Microsoft Word PowerPoint"}
PARTS = []
class Talk:
    def ask(s, message, model, timeout, on=None):
        text = ANSWERS[o["talk_language"]]
        for i in range(0, len(text), 5): on(text[i:i + 5])
        return {"result": text}
ns["claude_talk"] = Talk(); ns["claude_warm_ok"] = lambda: True; ns["events"] = types.SimpleNamespace(put=lambda e: None)
ns["phone_speak"] = lambda text, kind="whole", turn=None: PARTS.append((text, ns["in_english"](text) if text else False))
o.update(local_model="", ai="claude")
for code, text in ANSWERS.items():
    o["talk_language"] = code; ns["MODEL_SAID"].clear(); PARTS.clear()
    params = list(inspect.signature(ns["call_answer_now"]).parameters)
    ns["call_answer_now"](**{n: {"words": "x", "context": "", "call": "phone", "provider": "claude"}.get(n, "") for n in params})
    check(code + ": every part of the model's answer goes to that language's voice", PARTS and not any(english for _t, english in PARTS) and not ns["in_english"](text), PARTS)

# ---- a choice made on the phone is said there, and a language without a voice is explained
TOLD, SPEAKS = [], []
ns["portal_tell"] = lambda **k: TOLD.append(k); ns["phone_speak"] = lambda text, *a: SPEAKS.append(text)
ns["phone_settings"] = lambda: {}; ns["no_voice_check"] = lambda: None
o.update(voice_name="alan", talk_language="en")
ns["phone_set"]({"voice": "joe"})
check("phone: a voice switched at once says one line", SPEAKS == ["Hi, this is how I sound now."], SPEAKS)
SPEAKS.clear(); ns["phone_set"]({"voice": "joe"})
check("phone: the same voice again is only written", not SPEAKS, SPEAKS)
ns["phone_set"]({"language": "es"})
check("phone: the hello of a new language is said", SPEAKS == [L["es"][5]], SPEAKS)
TOLD.clear(); ns["phone_set"]({"language": "ja"})
check("phone: a language without a voice gets a note", any("no voice for Japanese" in str(t.get("text")) for t in TOLD), TOLD)
print("%d/%d END" % (sum(ok), len(ok)))
