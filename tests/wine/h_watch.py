# When that finishes, do this: real files that grow and are renamed, and the screen watcher.
from h_common import *
def body(t):
    folder = ns["DATA_DIR"].parent / "dl"; folder.mkdir(parents=True, exist_ok=True)
    ns["downloads_folder"] = lambda: folder
    ns["WATCH_PACE"].update(download=.4, still=1.5)
    part = folder / "lecture.zip.crdownload"; (folder / "old.pdf").write_bytes(b"x")
    part.write_bytes(b"a" * 10)
    looked = []; ns["look_text"] = lambda *a, **k: looked.append(1) or "NO"
    reply = "I'll do that when the download is done: move it to my E drive and put the PC to sleep."
    SCRIPT.extend([M("system", "I'm putting it to sleep.", text="sleep"), M(note="Moved it.")])
    ns["POWER_SECONDS"] = 2
    t.typed("when the download finishes, move it to my E drive and put the PC to sleep")
    t.wait(lambda: t.said("I'll do that when"), 8)
    check("the long sentence is answered", t.said(reply), t.replies())
    for i in range(8):
        time.sleep(.5)
        with open(part, "ab") as f: f.write(b"a" * 100)
    check("not done while it grows", not ASKS and not t.said("The download is done"))
    part.rename(folder / "lecture.zip")
    check("done once it is renamed and still", t.wait(lambda: t.said("The download is done: lecture.zip."), 12), t.replies())
    t.done()
    check("the job is told the file's name", ASKS and 'it is the file "lecture.zip"' in ASKS[0] and "move it to my E drive" in ASKS[0], ASKS[:1])
    check("the screen was never looked at", not looked)
    check("the job could put the PC to sleep, after a countdown", t.wait(lambda: POWERED == ["sleep"], 12), (POWERED, ASKS[-1][-500:]))
    del POWERED[:]
    check("chat shows the job without the aside", not any("About the download" in i.get("text", "") for i in t.box.chat_log if i["kind"] == "reply"))
    # no unfinished file: the screen
    t.clear(); ns["watch_wait"] = lambda *a: .3
    state = {"n": 0}
    def look(*a, **k):
        state["n"] += 1
        if state["n"] == 1: raise RuntimeError("the plan ran out")
        return "YES it says done" if state["n"] > 3 else "NO"
    ns["look_text"] = look
    t.typed("when the download finishes, open the notes file")
    check("with nothing unfinished the screen is watched", t.wait(lambda: state["n"] >= 2, 10), state)
    check("a look that fails does not end it, and the job runs", t.wait(lambda: ASKS, 15) and "open the notes file" in ASKS[0], ASKS[:1])
    t.done()
    # one at a time, stop watching, tell me
    t.clear(); ns["look_text"] = lambda *a, **k: "NO"
    t.typed("when that's done, open Steam"); t.wait(lambda: t.said("I'll do that when that is done: open Steam."), 6)
    check("when that's done", t.said("I'll do that when that is done: open Steam."), t.replies())
    first = ns["WATCH"]["stop"]
    t.typed("once the render is finished then email me"); t.wait(lambda: t.said("That replaces"), 6)
    check("a new one replaces the old, and says so", t.said("when the render is done: email me. That replaces what I was watching for before.") and first.is_set(), t.replies())
    t.typed("tell me when the upload is done"); t.wait(lambda: t.said("Watching the screen for upload"), 6)
    check("tell me when stays as it is", t.said("I will not do the job I was holding") and ns["WATCH"]["then"] == "", t.replies())
    t.typed("as soon as the backup is done shut down the PC"); t.wait(lambda: t.said("when the backup is done"), 6)
    stop = ns["WATCH"]["stop"]
    t.typed("stop watching"); t.wait(lambda: t.said("Stopped watching"), 6)
    check("stop watching cancels it", stop.is_set())
    ns["look_text"] = lambda *a, **k: "YES"; ns["POWER_SECONDS"] = 3; time.sleep(1.5)
    check("and nothing happens after", not ASKS and not POWERED and not ns["POWER"]["event"])
    ns["window_titles"] = lambda: ["Ace"]
    t.ui(lambda: t.box.heard("as soon as the backup is done shut down the PC"))
    check("spoken: the backup finishing counts down and shuts down", t.wait(lambda: POWERED == ["shutdown"], 15), (POWERED, t.replies()))
    # a cancelled download leaves nothing: the job is not run
    t.clear(); del POWERED[:]
    part = folder / "big.iso.part"; part.write_bytes(b"abc"); ns["WATCH_PACE"].update(still=.8)
    t.typed("when the download is done, open it"); time.sleep(1.5); part.unlink()
    check("a cancelled download: nothing is run", t.wait(lambda: t.said("went away without leaving a file"), 10) and not ASKS, t.replies())
    # phone, long sentence
    t.clear(); ns["PORTAL"]["inside"] = True
    t.ui(lambda: t.box.phone_said("when the download finishes, move it to my E drive and put the PC to sleep"))
    check("from the phone", t.wait(lambda: t.said("I'll do that when the download is done"), 8), t.replies())
    ns["PORTAL"]["inside"] = False
run(body)
