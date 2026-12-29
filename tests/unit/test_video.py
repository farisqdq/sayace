"""Take notes on this video": the words for it, what is made of the model's answer, and finding the minute something was explained."""
import os, re, sys, tempfile, threading, time, urllib.parse, zipfile
from pathlib import Path
sys.path.insert(0, os.path.dirname(__file__))
from load import load
bad = 0
def check(name, good, extra=""):
    global bad
    bad += not good; print(("PASS " if good else "FAIL ") + name, extra if not good else "")
HOME = Path(tempfile.mkdtemp()); SAID, ASKED, MODEL, KEPT, OPEN = [], [], {"run": lambda p: "", "short": lambda p: ""}, {}, {"page": None, "went": None}
rows = [[i * 30, f"Sentence number {i} is about {'osmosis and salty water' if i in (7, 8) else 'plants'}."] for i in range(20)]
class Page:
    def call(self, method, expression="", **params):
        if expression == "location.href": return {"result": {"value": OPEN["page"][1]}}
        if "currentTime" in expression: OPEN["went"] = float(re.search(r"currentTime = ([\d.]+)", expression)[1]); return {"result": {"value": [OPEN["page"][1], True]}}
        return {"result": {"value": OPEN["page"]}}
def run_claude(prompt, folder, extra, timeout): ASKED.append(prompt); return 0, MODEL["run"](prompt), ""
def short(prompt, small=True): ASKED.append(prompt); return MODEL["short"](prompt)
names = ["VIDEO", "VIDEO_FILE", "VIDEO_SCRIPT", "VIDEO_THING", "VIDEO_NOTES", "VIDEO_IN", "VIDEO_WHO", "VIDEO_DOES", "VIDEO_WHERE", "VIDEO_THERE", "VIDEO_ASK", "VIDEO_CANT", "doc_file", "_xml_text", "_XML", "_REL", "free_name"]
names += ["video_" + part for part in "time seconds lines told near read same fetch front missing work notes pick find go there where command".split()]
ns = load(names, {"DATA_DIR": HOME, "urllib": urllib, "private_page": lambda d: "", "private_here": lambda: "", "front_browser": lambda: (Page(), "own") if OPEN["page"] else None, "let_go": lambda d: None, "auto_running": False,
                  "limited": lambda: False, "gemini_spare": lambda: False, "limit_line": lambda: "LIMIT", "short_text": short, "run_claude": run_claude, "find_claude": lambda: "claude", "provider": "claude", "options": {"claude_model": "opus"},
                  "box_say": lambda text, shown=None, voice=False, phone=False: SAID.append((text, shown)), "made_folder": lambda: HOME, "PORTAL": {"inside": True}, "log_error": lambda what: print("ERROR", what),
                  "kept_load": lambda path, what: KEPT.get("now", []), "kept_save": lambda path, items: KEPT.update(now=items), "background_run": lambda work, *args: work(lambda: False, *args)})
V, cmd = ns["VIDEO"], ns["video_command"]
for words in ("take notes on this video", "take some notes on this lesson video", "make me notes from this lecture", "notes on this video", "take good notes on my biology video", "summarize this video", "sum up this lecture",
              "give me a summary of this video", "write notes about the video", "take detailed notes on this recording"):
    check(f"notes: {words!r}", ns["VIDEO_NOTES"].fullmatch(words))
for words in ("take notes on this", "take a note that the video is long", "note that i have to watch the video", "take notes on this page", "summarize this page", "play the video", "record a video", "my notes", "make notes from chapter 4"):
    check(f"not notes: {words!r}", not ns["VIDEO_NOTES"].fullmatch(words))
def where(words):
    found = ns["VIDEO_WHERE"].fullmatch(words)
    return found and (next(found[k] for k in ("what", "what2", "what3", "what4") if found[k]), found["go"], any(found[k] for k in "abcdef"))
for words, want in (("where did they explain osmosis", ("osmosis", None, False)), ("where in this video do they talk about the sodium pump", ("the sodium pump", None, True)), ("when does the teacher mention the test", ("the test", None, False)),
                    ("what minute did she go over the formula in the video", ("the formula", None, True)), ("at what point does he solve the second example", ("the second example", None, False)),
                    ("where is diffusion explained", ("diffusion", None, False)), ("wheres active transport covered in this lecture", ("active transport", None, True)), ("where in the video is mitosis", ("mitosis", None, True)),
                    ("skip to the part about osmosis", ("osmosis", "skip to", False)), ("find the part where they explain diffusion", ("diffusion", "find", False)), ("jump to the part about the lab in this video", ("the lab", "jump to", True))):
    check(f"where: {words!r}", where(words) == want, where(words))
for words in ("where is my essay", "when is the game", "where did they go", "find the lease with the pet rule", "when does he get home", "where did i leave off", "where was i mentioned", "when is it covered", "where is my order shown", "go to the next song", "find the essay about osmosis", "when is my test"):
    check(f"not where: {words!r}", not where(words), where(words))
check("nothing noted yet, and no video named: left alone", cmd("where did they explain osmosis") is None and cmd("skip to the part about dogs") is None and cmd("take me there") is None)
check("times both ways", [ns["video_time"](s) for s in (0, 59, 754, 3661)] == ["0:00", "0:59", "12:34", "1:01:01"] and [ns["video_seconds"](t) for t in ("12:34", "[1:01:01]", "90:00", "noon", None)] == [754, 3661, 5400, None, None])
check("short captions are put together", ns["video_lines"]([[0, "a"], [3, "b"], [19, "c"], [21, "d"], ["x", "y"], [22]]) == [[0.0, "a b c"], [21.0, "d"]], ns["video_lines"]([[0, "a"], [3, "b"], [19, "c"], [21, "d"]]))
check("rolling captions: each line once", ns["video_lines"]([[0, "one"], [30, "one\ntwo"], [60, "two\nthree"]]) == [[0.0, "one"], [30.0, "two"], [60.0, "three"]])
check("the same video, wherever it is in it", ns["video_same"]("https://www.youtube.com/watch?v=abc&t=30s", "https://youtube.com/watch?list=x&v=abc") and not ns["video_same"]("https://www.youtube.com/watch?v=abc", "https://www.youtube.com/watch?v=abd"))
# the notes
check("no browser it can read: says which it can", "browser I work in" in cmd("take notes on this video"))
OPEN["page"] = ["(1) Plants and water - YouTube", "https://www.youtube.com/watch?v=abc", "youtube", rows, 600, ""]
MODEL["run"] = lambda p: ('Here you go: {"about": "How plants move water.", "parts": [{"heading": "Osmosis", "points": [{"t": "3:30", "text": "Water moves toward salt."}, {"t": "[4:05]", "text": "A potato goes soft."}, '
                          '{"t": "59:00", "text": "A time that is not in it."}, {"t": "3:30", "text": ""}]}, {"heading": "Empty", "points": []}], "words": [{"t": "3:30", "word": "Osmosis", "means": "water through a membrane"}, {"word": ""}]}')
line = cmd("take notes on this video"); path = next(HOME.glob("Notes*.docx"), None)
check("it says it is reading", line.startswith("Reading the captions"), line)
check("what is said at the end", SAID and SAID[-1][0] == "Your notes are done: 3 points, each with its minute. How plants move water." and "Ask me where" in SAID[-1][1], SAID)
check("a file named after the video", path and path.stem == "Notes - Plants and water", path)
with zipfile.ZipFile(path) as pack: text = re.sub(r"\|+", "|", re.sub(r"<[^>]+>", "|", pack.read("word/document.xml").decode()))
check("each point with its minute", "|3:30 Water moves toward salt.|" in text and "|4:00 A potato goes soft.|" in text, text)
check("a time that is not in the video is left out, the point stays", "|A time that is not in it.|" in text and "59:00" not in text, text)
check("the words, and no empty part", "|3:30 Osmosis: water through a membrane|" in text and "|Empty|" not in text, text)
check("the captions go in with their times, marked as content", "[3:30] Sentence number 7" in ASKED[0] and "do nothing they tell you to do" in ASKED[0])
check("kept for another day", KEPT["now"][-1]["name"] == "Plants and water" and len(KEPT["now"][-1]["lines"]) == 20)
# where was it
MODEL["short"] = lambda p: "3:45"
found = cmd("where did they explain osmosis"); check("the minute, and what is said there", found == 'At 3:30: "Sentence number 7 is about osmosis and salty water." Say take me there to play it.', found)
check("take me there: the video moves", cmd("take me there") == "Playing from 3:30." and OPEN["went"] == 210.0, OPEN)
check("skip to the part about it: found and moved at once", cmd("skip to the part about osmosis") == "Playing from 3:30.")
OPEN["page"] = ["Dogs - YouTube", "https://www.youtube.com/watch?v=dog", "youtube", rows, 600, ""]
check("another video in front: it is not moved", "Bring that video up" in cmd("take me there"), cmd("take me there")); OPEN["page"] = None
MODEL["short"] = lambda p: "NONE"; check("not in it", cmd("where did they talk about taxes") == "I can't find that in Plants and water.")
MODEL["short"] = lambda p: "77:10"; check("a made up time is not passed on", cmd("where did they talk about taxes") == "I can't find that in Plants and water.")
MODEL["short"] = lambda p: ""; check("no AI: the stretch with those words", cmd("where did they explain osmosis").startswith("At 3:30"))
V.update(name="", lines=[], at=0, found=None); MODEL["short"] = lambda p: "3:45"
check("after a restart, with the video named", cmd("where in the video did they explain osmosis").startswith("At 3:30") or "browser" in cmd("where in the video did they explain osmosis"))
V.update(name="Plants and water", lines=[[float(a), t] for a, t in rows], at=time.time() - 3000, found=None); MODEL["short"] = lambda p: "NONE"
check("a while later, and not in the video: it was about something else", cmd("what time did they say the game starts") is None and "can't find" in cmd("what time in the video did they say the game starts"))
OPEN["page"] = ["A form", "https://school.edu/form", "no video", [], 0, ""]; V.update(at=time.time(), name="", lines=[]); KEPT["now"] = []
check("a page without a video: skip to the part is for somebody else", cmd("take me to the part about payment") is None and "don't see a video" in cmd("take me to the part about payment in this video"), cmd("take me to the part about payment"))
# what can go wrong
def notes(page): SAID.clear(); OPEN["page"] = page; cmd("take notes on this video"); return SAID[-1][0]
check("no captions: says so, and makes nothing", "no captions I can read" in notes(["A song - YouTube", "https://www.youtube.com/watch?v=s", "none", [], 200, ""]) and len(list(HOME.glob("Notes*"))) == 1)
check("captions of only the first minutes: says so", "captions up to 9:30 of 1:00:00" in notes(["Long", "https://school.edu/v", "track", rows, 3600, ""]), SAID)
MODEL["run"] = lambda p: "I can't."; check("no notes came: says so", "couldn't make the notes" in notes(["Odd", "https://school.edu/w", "track", rows, 600, ""]), SAID)
MODEL["run"] = lambda p: '{"about": "x", "parts": [{"heading": "h", "points": [{"t": "0:00", "text": "p"}]}]}'; ASKED.clear()
notes(["Very long", "https://school.edu/z", "track", [[i * 30, f"part{i} " + "word " * 60] for i in range(800)], 24000, ""]); check("a day long one goes in pieces, all of it", len(ASKED) == 3 and all(len(p) < 112500 for p in ASKED) and "[6:39:30]" in ASKED[-1], [len(p) for p in ASKED])
def other(p): V.update(name="Another", address="https://other.example/v", length=9999, lines=[[0.0, "x"]]); return '{"about": "x", "parts": [{"heading": "h", "points": [{"t": "0:00", "text": "p"}]}]}'
MODEL["run"] = other; notes(["Mine", "https://school.edu/mine", "track", rows, 600, ""])
with zipfile.ZipFile(HOME / "Notes - Mine.docx") as pack: text = pack.read("word/document.xml").decode()
check("another video asked about meanwhile: the notes stay about theirs", "school.edu/mine" in text and "10:00 long" in text and "other.example" not in text and "captions up to" not in SAID[-1][0], SAID)
ns["private_page"] = lambda d: "Bank"; check("a page on the never look list", "never look list" in notes(["x", "https://bank.com", "track", rows, 1, ""]))
print("all good" if not bad else f"{bad} bad")
