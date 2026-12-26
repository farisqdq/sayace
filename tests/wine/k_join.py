"""5.58: the places where its parts meet: the page reader, the page watcher and the shut down question keep to the never look list."""
import os, sys; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from j_lib import *

def drive(box):
    o = ns["options"]; quick = ns["quick_command"]; told = []
    ns["portal_tell"] = lambda **k: told.append(k); ns["power_now"] = lambda kind: told.append({"POWERED": kind})
    (ns["DATA_DIR"] / "watches.bin").unlink(missing_ok=True)
    bank = open_window("Secretbank - accounts*", "#ff00ff", 60, 60, 400, 300)
    note = open_window("Notes", "#00c800", 600, 200, 360, 280)
    o["never_look"] = ["Secretbank"]
    front(bank.window); ns["outside_window"]["handle"] = bank.window
    for words in ("read this", "read this article", "read the screen", "what is on my screen"):
        said = quick(words)
        check("private in front: " + words, said == "I don't look at Secretbank. It's on your never look list.", said)
    about = [one for one in asked_ai if "Condense this conversation" not in str(one)]  # (that one is about older chats)
    check("  and the AI was not asked", not about, str(about)[:300])
    said = quick("shut down the pc")
    check("unsaved work in a private window: said without its name",
          "A window on your never look list looks like it has unsaved work" in said and "bank" not in (said + str(told)).lower(), (said, told))
    check("  nothing counts down", ns["POWER"]["event"] is None and ns["POWER"]["held"])
    check("  cancel drops it", "will not shut down" in str(quick("cancel")) and not ns["POWER"]["held"])
    front(note.window); ns["outside_window"]["handle"] = note.window

    page = {"url": "https://www.secret.example/jobs", "title": "Jobs"}; calls = []
    class Device:
        title = "Jobs"; real = False
        def call(s, method, **k):
            code = k.get("expression", ""); calls.append(code)
            if code.startswith("location.href + '\\n'"): return {"result": {"value": page["url"] + "\n" + page["title"]}}
            if code == ns["ARTICLE_SCRIPT"]: return {"result": {"value": [page["title"], "SECRET WORDS " * 40, page["url"]]}}
            if code == ns["WATCH_PAGE_SCRIPT"]:
                return {"result": {"value": [page["url"], page["title"], 200, "<body><ul><li><a href='/a'>Baker, 20 hours</a></li><li><a href='/b'>Driver, nights</a></li></ul></body>"]}}
            return {"result": {}}
        def close(s): pass
    ns["front_browser"] = lambda: (Device(), "task"); ns["let_go"] = lambda d: None
    loads = []; ns["watch_plain"] = lambda url: loads.append(url) or (200, page.get("lands", url), "<body><ul><li><a href='/a'>Baker, 20 hours</a></li><li><a href='/b'>Driver, nights</a></li></ul></body>")
    ns["port_open"] = lambda p: False
    o["never_look"] = ["secret.example"]
    check("private page: its words are not taken", ns["front_page_words"]() is None and ns["ARTICLE_SCRIPT"] not in calls, calls)
    said = quick("watch this page for new jobs")
    check("private page: not watched", "never look list" in said and not ns["load_watches"]() and ns["WATCH_PAGE_SCRIPT"] not in calls and not loads, (said, calls, loads))
    o["never_look"] = []
    check("not on the list: its words are taken", (ns["front_page_words"]() or ("", ""))[1].startswith("SECRET WORDS"))
    said = quick("watch this page")
    check("not on the list: watched", "once an hour" in said and len(ns["load_watches"]()) == 1, said)
    del loads[:]; watch = ns["load_watches"]()[0]; watch["plain"] = True
    check("  and loaded when due (sanity)", ns["watch_load"](watch)[0] == "ok" and loads, loads)
    del loads[:]; o["never_look"] = ["secret.example"]
    check("put on the list later: no longer loaded", ns["watch_load"](watch)[0] == "skip" and not loads, loads)
    said = quick("what are you watching")
    check("  and the list says why", "not checked: it's on your never look list" in said, said)
    o["never_look"] = ["other.example"]; page["lands"] = "https://login.other.example/x"
    check("sent on to a private site: nothing is taken from it", ns["watch_load"](watch)[:2] == ("skip", []))
    o["never_look"] = []
    said = quick("when all the downloads are done, open Steam") if ns["download_files"]() is not None else ""
    check("a job after it: right words, and how to end it", "when all the downloads are done: open Steam. Say stop watching to cancel." in said or
          "when the downloads are done: open Steam. Say stop watching to cancel." in said, said)
    said = quick("what are you watching")
    check("  what are you watching names it", "waiting for something to finish, and then I'll do this: open Steam." in said and "Secret" in said, said)
    said = quick("stop watching")
    check("  stop watching ends it first", ns["WATCH"]["stop"].is_set() and len(ns["load_watches"]()) == 1, said)
    said = quick("stop watching")
    check("  and then the page", not ns["load_watches"](), said)

def tidy(box):  # the list must not stay in the settings of the setup the next driver uses
    try: drive(box)
    finally: ns["options"]["never_look"] = []; ns["save_settings"]()
start(tidy)
