# "Carry on" by voice and from the phone; Enter and "more" after a send was cut off.
from h_common import *
def body(t):
    t.o["ask"] = False
    def keep(why="stopped"):
        ns["job_write"]({"task": "open the chat and send the note", "context": "", "plan": [], "done": 0, "memory": ["the note"],
                         "steps": ["typed the note"], "made": [], "began": time.time() - 60, "at": time.time(), "number": 1,
                         "why": why, "doing": {"kind": "send", "what": "I'm pressing Enter to send it"}})
    keys = []
    Dev.key = lambda s, k: keys.append(k) or True
    keep()
    SCRIPT.extend([M("click", "I'm clicking the message box", more=[{"action": "key", "text": "Enter", "target": 0, "point": None, "note": "off it goes"}]),
                   M("key", "I'm pressing Enter.", text="Enter")])
    t.ui(lambda: t.box.heard("carry on"))
    t.wait(lambda: t.box.chat_waiting == "confirm", 20)
    check("voice: carry on starts the kept job", ASKS and "Job: open the chat and send the note" in ASKS[0] and "the note" in ASKS[0], ASKS[:1])
    check("Enter in 'more' is not slipped through", not keys, keys)
    check("and a plain Enter is asked about", t.box.chat_waiting == "confirm" and "already have gone through" in str(t.box.chat_run["confirm"]), t.box.chat_run)
    t.ui(t.box.stop_task); t.done()
    check("stopped there, nothing sent, still remembered", not keys and (ns["job_load"]() or {}).get("doing", {}).get("kind") == "send", ns["job_load"]())
    t.clear(); ns["PORTAL"]["inside"] = True
    t.ui(lambda: t.box.phone_said("carry on with that"))
    t.done()
    check("from the phone", ASKS and "cut off" in ASKS[0] and t.said("Carrying on with"), (ASKS[:1], t.replies()))
    check("finished, gone", ns["job_load"]() is None)
run(body)
