"""Plain python3 tests of the parts that touch no Windows call. Run: python3 h_unit.py"""
import ast, os, re, sys, time, hashlib, datetime
os.environ["TZ"] = "America/New_York"; time.tzset()
SRC = open(os.environ.get("APP", os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "screen_answer.pyw")), encoding="utf-8").read()
tree = ast.parse(SRC)
want = ["read_time", "DAY_NAMES", "NUMBER_WORDS", "UNIT_SECONDS", "read_reminder", "read_named_day", "THEN_WORDS", "then_words",
        "_PC", "POWER_SAID", "power_words", "power_asked", "power_kind", "doing_kind", "HAND_IN_WORDS", "SEND_WORDS", "_SENDS",
        "RUNNABLE", "runs", "JOB_CARRY", "UNSAVED_TITLE", "watch_wait", "RESTART_WORDS", "wants_restart", "STOP_WORDS",
        "power_beside", "HELD_YES", "CALL_OFF", "HELD_FOR", "power_wait", "download_worker", "download_files",
        "downloads_folder", "HALF_FILES", "WATCH_PACE"]
ns = {"re": re, "time": time, "datetime": datetime}
for node in tree.body:
    names = [node.name] if isinstance(node, (ast.FunctionDef, ast.ClassDef)) else [
        t.id for t in getattr(node, "targets", []) if isinstance(t, ast.Name)]
    if any(n in want for n in names):
        exec(compile(ast.Module([node], []), "ace", "exec"), ns)
ok = []
def check(name, good, extra=""):
    ok.append(bool(good)); print(("PASS " if good else "FAIL ") + name, "" if good else extra)

# named days, "now" is Saturday 26 December 2026, 10:00
NOW = time.mktime((2026, 12, 26, 10, 0, 0, 0, 0, -1))
def got(text):
    r = ns["read_reminder"](text, NOW)
    if not r: return None
    return (time.strftime("%a %d %H:%M", time.localtime(r[1])), r[2])
DAYS = [
    ("remind me on Thursday at 7pm to call mum", ("Thu 31 19:00", "Reminder: call mum.")),
    ("remind me to hand in the essay on Friday at 5", ("Fri 01 17:00", "Reminder: hand in the essay.")),
    ("remind me next Monday at 8am to bring the form", ("Mon 28 08:00", "Reminder: bring the form.")),
    ("remind me Thursday to feed the fish", ("Thu 31 09:00", "Reminder: feed the fish.")),
    ("remind me on friday at 9 to pay rent", ("Fri 01 09:00", "Reminder: pay rent.")),
    ("remind me on sunday at 12 to eat", ("Sun 27 12:00", "Reminder: eat.")),
    ("remind me on saturday at 5pm to stretch", ("Sat 26 17:00", "Reminder: stretch.")),
    ("remind me on saturday at 8am to stretch", ("Sat 02 08:00", "Reminder: stretch.")),
    ("remind me saturday to stretch", ("Sat 02 09:00", "Reminder: stretch.")),
    ("remind me next saturday at 5pm to stretch", ("Sat 02 17:00", "Reminder: stretch.")),
    ("remind me to call john on tuesday", ("Tue 29 09:00", "Reminder: call john.")),
    ("remind me to call john this wednesday at 6:30 pm", ("Wed 30 18:30", "Reminder: call john.")),
    ("remind me to call john at 4 on monday", ("Mon 28 16:00", "Reminder: call john.")),
    ("remind me to call john on friday at 3", ("Fri 01 15:00", "Reminder: call john.")),
    ("remind me on friday to call sam at 6pm", ("Fri 01 18:00", "Reminder: call sam.")),
    ("on monday remind me to pack at 7", ("Mon 28 07:00", "Reminder: pack.")),
    ("remind me at 5pm on friday to water the plants", ("Fri 01 17:00", "Reminder: water the plants.")),
    ("remind me at 7 30 thursday to leave", ("Thu 31 07:30", "Reminder: leave.")),
    ("on friday remind me to hand in the lab", ("Fri 01 09:00", "Reminder: hand in the lab.")),
    ("monday at 8 remind me to pack", ("Mon 28 08:00", "Reminder: pack.")),
    ("Hey Ace, can you please remind me on Friday at 5 p.m. to email Sam?", ("Fri 01 17:00", "Reminder: email sam.")),
    ("remind me on thursday that the library books are due", ("Thu 31 09:00", "Reminder: the library books are due.")),
    ("remind me about the dentist on monday at 2", ("Mon 28 14:00", "Reminder: the dentist.")),
    # what it understood before stays the same
    ("remind me at 6pm to call home", ("Sat 26 18:00", "Reminder: call home.")),
    ("remind me to call mum at 6pm", ("Sat 26 18:00", "Reminder: call mum.")),
    ("remind me at 7:30 to leave", ("Sat 26 19:30", "Reminder: leave.")),
    ("remind me tomorrow at 8am to bring the form", ("Sun 27 08:00", "Reminder: bring the form.")),
    ("remind me in 20 minutes to check the oven", ("Sat 26 10:20", "Reminder: check the oven.")),
    ("remind me to bring the friday worksheet at 6pm", ("Sat 26 18:00", "Reminder: bring the friday worksheet.")),
    ("remind me to talk about friday at 6pm", ("Sat 26 18:00", "Reminder: talk about friday.")),
    ("remind me in 5 minutes to plan friday", ("Sat 26 10:05", "Reminder: plan friday.")),
    ("remind me tomorrow at 8am to see monday", ("Sun 27 08:00", "Reminder: see monday.")),
    # left alone
    ("remind me to water the plants every friday", None),
    ("remind me every friday at 5 to water the plants", None),
    ("remind me about black friday", None),
    ("remind me to buy the sunday paper", None),
    ("what did you remind me on friday", None),
    ("remind me of what we did last friday", None),
    ("can you remind me what day friday is", None),
    ("remind me to finish the report before friday", None),
    ("remind me to hand it in after monday", None),
    ("remind me on friday at 25 to x", None),
    ("set a timer for friday", None),
    ("friday is my favorite day", None),
    ("remind me", None),
    ("", None),
]
for text, want_ in DAYS:
    check("day: " + repr(text), got(text) == want_, got(text))
check("day: no time given says 9 AM", "9 AM" in ns["read_reminder"]("remind me Thursday to x", NOW)[3])
check("day: list and clear unchanged", ns["read_reminder"]("cancel my reminders") == ("clear",) and ns["read_reminder"]("what are my reminders") == ("list",))
check("day: very long words", ns["read_reminder"]("remind me on friday to " + "x " * 5000, NOW) is not None)

THEN = [
    ("when the download finishes, move it to my E drive and put the PC to sleep", ("the download", "move it to my E drive and put the PC to sleep")),
    ("when that's done, open Steam", ("that", "open Steam")),
    ("once the render is finished then email me", ("the render", "email me")),
    ("as soon as the backup is done shut down the PC", ("the backup", "shut down the PC")),
    ("After the download has finished downloading, open it.", ("the download", "open it")),
    ("when the game is downloaded launch it", ("the game", "launch it")),
    ("hey ace when the install completes restart the computer", ("the install", "restart the computer")),
    ("when thats done put the pc to sleep", ("that", "put the pc to sleep")),
    ("once the video has finished rendering, upload it to youtube", ("the video", "upload it to youtube")),
    ("when the download is done tell me", ("the download", "tell me")),
    ("please when the scan is complete close the window", ("the scan", "close the window")),
]
for text, want_ in THEN:
    r = ns["then_words"](text)
    check("then: " + repr(text), r and r[:2] == want_, r)
NEAR = ["when is the download finished", "when the download finishes how long will it take", "once upon a time there was a dog",
        "after that is done what should i do", "when i am done with this open steam", "when the movie is over what should we watch",
        "tell me when the download is done", "after school is over i want to play games", "when was the war finished",
        "once the essay is done it should be 5 pages", "as soon as possible open steam", "when you finish open steam",
        "open steam when the download is done", "when the download is done", "what do i do when the render finishes",
        "after the download finishes my pc is slow", "when my pc is done updating it restarts", "when you're done open steam",
        "when we are done eating call mom", "when the game is over", "after the war ended who ran the country",
        "once the cake is done should i open the oven?", "when it's done it's done", "when the download finishes can you move it?",
        "remind me when the download is done", "let me know when it is done", "when he is finished send him the file",
        "after i finished school i moved to boston", ""]
for text in NEAR:
    check("then: left alone " + repr(text), ns["then_words"](text) is None, ns["then_words"](text))

pw = ns["power_words"]
for text, kind in [("put the pc to sleep", "sleep"), ("shut down the pc", "shutdown"), ("turn off the computer", "shutdown"),
                   ("restart the pc", "restart"), ("put my laptop to sleep", "sleep"), ("shut my computer down", "shutdown"),
                   ("reboot the computer", "restart"), ("turn the pc off", "shutdown"), ("sleep the pc", "sleep")]:
    check("power: " + repr(text), pw(text) == kind, pw(text))
for text in ["restart", "restart ace", "turn off the tv", "restart yourself", "shut down", "go to sleep", "turn off the computer screen",
             "how do i restart the pc", "dont shut down the pc", "restart the song", "turn off the lights", "sleep", "shut up",
             "put the tv to sleep", "close the pc game", "turn off do not disturb", "restart chrome", "", "shut down the server"]:
    check("power: left alone " + repr(text), pw(text) == "", pw(text))
check("power: 'restart ace' still restarts Ace", ns["wants_restart"]("restart ace") and not ns["wants_restart"]("restart the pc"))
pa = ns["power_asked"]
check("asked: compound", pa("move it to my E drive and put the PC to sleep") == {"sleep"})
check("asked: and shut down", pa("finish the essay and then shut down") == {"shutdown"})
check("asked: negated", pa("copy the files but don't shut down the pc") == set() and pa("do it without restarting, never restart the computer") == set())
check("asked: not asked", pa("open the shutdown guide and summarise it") == set() and pa("restart the router") == set()
      and pa("shut down the server") == set() and pa("how to restart a computer") == set(), pa("open the shutdown guide"))

dk = ns["doing_kind"]
check("doing: send", dk("click", "", 'button "Send" I\'m clicking Send', "", True, None) == "send")
check("doing: hand in", dk("click", "", "I'm clicking Turn in", "", True, None) == "submit" and dk("click", "", "Submit", "", False, None) == "submit")
check("doing: delete, run", dk("delete_file", "a", "", "", False, None) == "delete" and dk("run", "dir", "", "", False, None) == "run"
      and dk("open", "a.exe", "", "", False, None) == "run" and dk("click", "", "Remove", "", False, None) == "delete")
check("doing: ordinary things are nothing", dk("click", "", "I'm clicking Next", "", False, None) == "" and dk("type", "send it", "", "", False, None) == ""
      and dk("key", "Ctrl+A", "", "", False, None) == "" and dk("scroll", "down", "", "", False, None) == "")
check("doing: Enter and a risky click count after a send was cut off", dk("key", "Enter", "", "", False, {"kind": "send"}) == "send"
      and dk("click", "", "Confirm", "", True, {"kind": "submit"}) == "submit")

carry = re.compile(ns["JOB_CARRY"])
check("carry: the phrases", all(carry.fullmatch(t) for t in ["carry on", "carry on with that", "pick up where you left off",
                                                            "keep going", "finish the job", "resume the job"]))
CN = ["carry on reading", "carry on with the essay", "keep going with the story", "finish the job application", "resume the video",
      "carry on wayward son", "keep going up", "pick up where i left off", "resume", "continue reading", "can i carry on a bag",
      "keep going straight", "finish the job tomorrow and tell bob", "resume my download", "carry", "what does carry on mean"]
check("carry: 16 near misses left alone", not any(carry.fullmatch(t) for t in CN), [t for t in CN if carry.fullmatch(t)])
u = ns["UNSAVED_TITLE"]
check("unsaved titles", all(u.search(t) for t in ["*notes - Notepad++", "Book1 *", "My file - Unsaved", "Untitled - Notepad", "doc (not saved)"])
      and not any(u.search(t) for t in ["Chrome", "essay.docx - Word", "2 * 3 calculator", "Saved - Editor"]))
w = ns["watch_wait"]
t = time.time()
check("watch pace", w(20, 1, t, "x") == 20 and w(20, 20, t, "x") == 50 and w(20, 40, t - 1900, "x") == 120
      and w(20, 90, t - 7300, "x") == 300 and w(20, 40, t - 1900, "") == 50)
# a spoken "when that finishes" sentence must not be taken for one about selected text
for node in tree.body:
    names = [node.name] if isinstance(node, ast.FunctionDef) else [t.id for t in getattr(node, "targets", []) if isinstance(t, ast.Name)]
    if any(n == "selection_kind" or n.startswith("SELECTION") for n in names):
        exec(compile(ast.Module([node], []), "ace", "exec"), ns)
spoken = ["when the download finishes move it to my E drive and put the PC to sleep", "when thats done open steam", "carry on with that"]
check("spoken: not taken for a request about selected text", not any(ns["selection_kind"](x) for x in spoken))
# sentences 5.57 understood read the same as they did there
WAS = {'remind me at 6pm to hand in the essay on friday':
           ('add', 1798326000.0, 'Reminder: hand in the essay on friday.', 'Okay, I will remind you at 6:00 PM.'),
       'remind me tomorrow at 5 to pack for the trip on saturday':
           ('add', 1798408800.0, 'Reminder: pack for the trip on saturday.', 'Okay, I will remind you at 5:00 PM tomorrow.'),
       'remind me to check black friday at 5':
           ('add', 1798322400.0, 'Reminder: check black friday.', 'Okay, I will remind you at 5:00 PM.'),
       'remind me about casual friday at 8am':
           ('add', 1798376400.0, 'Reminder: casual friday.', 'Okay, I will remind you at 8:00 AM tomorrow.'),
       'remind me to watch the eagles play monday at 8':
           ('add', 1798333200.0, 'Reminder: watch the eagles play monday.', 'Okay, I will remind you at 8:00 PM.'),
       'remind me to buy a ticket for the good friday at 3':
           ('add', 1798315200.0, 'Reminder: buy a ticket for the good friday.', 'Okay, I will remind you at 3:00 PM.'),
       'remind me at 7pm to watch the movie we saw last week on sunday':
           ('add', 1798329600.0, 'Reminder: watch the movie we saw last week on sunday.', 'Okay, I will remind you at 7:00 PM.'),
       'remind me at 8am to tell sam i cant come on monday':
           ('add', 1798376400.0, 'Reminder: tell sam i cant come on monday.', 'Okay, I will remind you at 8:00 AM tomorrow.'),
       'remind me to tell sam at 3 that practice moved to thursday at 5':
           ('add', 1798322400.0, 'Reminder: tell sam at 3 that practice moved to thursday.', 'Okay, I will remind you at 5:00 PM.'),
       'remind me to submit the form at 5 today not on friday':
           None,
       'remind me to call john friday at 3':
           ('add', 1798315200.0, 'Reminder: call john friday.', 'Okay, I will remind you at 3:00 PM.'),
       'remind me 6pm to plan on monday':
           ('add', 1798326000.0, 'Reminder: plan on monday.', 'Okay, I will remind you at 6:00 PM.'),
       'remind me today to pack on monday':
           None,
       'remind me to tell sam at 3 that practice is on thursday':
           None,
       'remind me that the party is on saturday':
           None,
       'remind me to tell mum practice moved to next thursday':
           None,
       'remind me tonight to pack for the test on friday':
           None,
       'remind me in an hour to call on friday':
           ('add', 1798300800.0, 'Reminder: call on friday.', 'Okay, in 1 hour.')}
for text, a in WAS.items():
    b = ns["read_reminder"](text, NOW)
    check("as before: " + repr(text), a == b, (a, b))

check("then: one verb", all(ns["then_words"](t) for t in ["when that's done, sleep", "once the render is done then restart",
                                                           "when the backup is finished shutdown"]))
pk = ns["power_kind"]
check("then: bare ending is the PC", [pk("shut down"), pk("sleep"), pk("restart")] == ["shutdown", "sleep", "restart"])

# words while a job runs
P, pb = ns.setdefault("POWER", {}), ns["power_beside"]
P.update(event=None, held=None)
check("beside: a power sentence", pb("Shut down the PC.") and pb("ace please put the pc to sleep", asking=True))
check("beside: nothing held, yes and cancel are the job's", not pb("yes") and not pb("cancel") and not pb("shut down the server"))
P["held"] = ("shutdown", time.time())
check("beside: held takes yes and cancel", pb("Yes.") and pb("cancel") and pb("do it anyway") and pb("never mind"))
check("beside: stop stays the job's brake, other words stay notes", not pb("stop") and not pb("yes and then open the file"))
check("beside: the job's own question takes a bare yes or no", not pb("yes", asking=True) and not pb("cancel", asking=True))
check("beside: overheard never says yes", not pb("yes", meant=False) and pb("cancel", meant=False))
P["held"] = ("shutdown", time.time() - ns["HELD_FOR"] - 1)
check("beside: an old question takes nothing", not pb("yes") and not pb("cancel"))

# the PC sleeps part way through a countdown
class Clock:
    now = 1000.0
    def time(s): return s.now
def countdown(jump):
    clock, done, told = Clock(), [], []
    class Event:
        n = 0
        def wait(s, t):
            s.n += 1
            clock.now += jump if s.n == 5 else t
            return False
        def is_set(s): return False
    class Q:
        def put(s, item): item[1](type("B", (), {"chat_say": lambda self, line, **k: told.append(line)})())
    ev = Event()
    env = {"time": clock, "POWER": {"event": ev, "kind": "shutdown", "held": None}, "POWER_DOES": {"shutdown": "shut down"},
           "auto_running": False, "did": lambda *a: None, "activity_flush": lambda: None, "events": Q(),
           "portal_tell": lambda **k: None, "power_now": done.append, "log_error": lambda w: None}
    exec(compile(ast.Module([n for n in tree.body if getattr(n, "name", "") == "power_wait"], []), "ace", "exec"), env)
    env["power_wait"]("shutdown", ev, 1060.0, False)
    return done, told, env["POWER"]["event"]
for jump in (7200.0, 30.0):
    done, told, left = countdown(jump)
    check(f"slept {jump:.0f} s in the countdown: called off and said", not done and left is None and "called it off" in "".join(told),
          (done, told))
check("an unbroken countdown still shuts down", countdown(0.2)[0] == ["shutdown"])

# a half file left over from a failed download, real files
import tempfile, threading
from pathlib import Path
def watched(script, old_age=600, stale=60.0):
    d = Path(tempfile.mkdtemp())
    if old_age is not None:
        left = d / "Unconfirmed 111.crdownload"; left.write_bytes(b"x" * 100); os.utime(left, (time.time() - old_age,) * 2)
    fired, screen = [], []
    class Q:
        def put(s, item): fired.append(item[0])
    ns.update(os=os, Path=Path, events=Q(), watch_worker=lambda *a, **k: screen.append(1), then_run=None)
    ns["downloads_folder"] = lambda: d
    ns["WATCH_PACE"].update(download=0.2, still=0.5, stale=stale)
    stop = threading.Event()
    t = threading.Thread(target=ns["download_worker"], args=("download", "open it", stop), daemon=True); t.start()
    script(d, fired)
    end = time.time() + 4
    while t.is_alive() and time.time() < end: time.sleep(0.05)
    stop.set()
    return fired, screen, t.is_alive()
def grow(path, times=5):
    for _ in range(times):
        time.sleep(0.2)
        with open(path, "ab") as f: f.write(b"a" * 1000)
def real(d, fired):
    part = d / "movie.mp4.crdownload"; part.write_bytes(b"a"); grow(part); part.rename(d / "movie.mp4")
fired, screen, alive = watched(real)
check("left over half file: the real download still ends the watch", fired == ["record_window"] and not screen and not alive,
      (fired, screen, alive))
def nothing(d, fired): time.sleep(1.5)
fired, screen, alive = watched(nothing, stale=0.8)
check("only a dead half file: the screen is watched", screen == [1] and not fired and not alive, (fired, screen, alive))
def cancelled(d, fired):
    time.sleep(0.6); (d / "Unconfirmed 111.crdownload").unlink()
fired, screen, alive = watched(cancelled, old_age=5)
check("a half file taken away before it grew: a cancelled download, not the screen", fired == ["watch_done"] and not screen, (fired, screen))
def other(d, fired):
    part = d / "big.iso.crdownload"; part.write_bytes(b"a"); grow(part)
    (d / "shot.png").write_bytes(b"p"); time.sleep(1.5)
    check("a briefly stalled download beside a new file is still waited for", not fired, fired)
    grow(part, 2); part.rename(d / "big.iso")
fired, screen, alive = watched(other, old_age=None)
check("and it ends when that one arrives", fired == ["record_window"] and not alive, (fired, alive))
print("%d/%d END" % (sum(ok), len(ok)))
