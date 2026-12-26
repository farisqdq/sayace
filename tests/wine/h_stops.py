# Step limit, Stop, hung step, forget, reading, 60 KB, the plan running out and coming back.
from h_common import *
def body(t):
    ns["TASK_MAX_STEPS"] = 3
    wait_ = M("wait", "I'm waiting.", remember="note one")
    SCRIPT.extend([wait_] * 5)
    t.typed("open the long report and tidy it"); t.done()
    rec = ns["job_load"]()
    check("step limit: kept, with why", rec and rec["why"] == "steps" and len(rec["steps"]) == 3, rec and (rec["why"], rec["steps"]))
    ns["TASK_MAX_STEPS"] = 120
    ns["job_startup_told"] = None
    t.ui(lambda: ns["job_startup"](t.box))
    check("a step limit is not brought up at start", not t.said("when Ace closed"))
    t.typed("never mind the job"); t.wait(lambda: t.said("forgotten that job"), 6)
    check("forget that job removes it", t.said("forgotten that job") and ns["job_load"]() is None)
    # Stop
    t.clear(); slow = M("wait", "I'm waiting.")
    SCRIPT.extend([slow] * 30)
    t.typed("open the photos and sort them"); t.wait(lambda: len(ASKS) >= 2, 15); t.ui(t.box.stop_task); t.done()
    rec = ns["job_load"]()
    check("Stop: kept, why stopped", rec and rec["why"] == "stopped", rec and rec["why"])
    t.ui(lambda: ns["job_startup"](t.box))
    check("a stopped job is not brought up at start", not t.said("when Ace closed"))
    ns["READING"]["hushed"] = time.time() + 1
    check("a reading stopped after it keeps 'carry on'", ns["job_command"]("carry on") is None)
    ns["READING"]["hushed"] = 0.0
    t.clear(); t.typed("keep going"); t.done()
    check("keep going picks up a stopped job", ASKS and "Job: open the photos" in ASKS[0] and "cut off" in ASKS[0], ASKS[:1])
    check("finished: gone", ns["job_load"]() is None)
    # a step that hangs
    t.clear(); gate = threading.Event()
    SCRIPT.extend([wait_, lambda: (gate.wait(60), M())[1]])
    t.typed("open the hanging thing"); t.wait(lambda: len(ASKS) >= 2, 15)
    t.ui(lambda: t.box.give_up(t.box.job_began))
    rec = t.wait(lambda: (ns["job_load"]() or {}).get("why") == "hung" and ns["job_load"](), 5)
    check("hung: kept, why hung", rec, ns["job_load"]())
    gate.set(); time.sleep(.8)
    check("the woken thread changes nothing", (ns["job_load"]() or {}).get("why") == "hung")
    ns["job_forget"]()
    # size
    big = {"task": "x " * 9000, "context": "c " * 9000, "plan": ["p" * 500] * 9, "done": 0, "memory": ["m " * 1500] * 60,
           "steps": ["s " * 900] * 200, "made": [], "began": time.time(), "at": time.time(), "number": 1, "why": "", "doing": None}
    aside = "open this" + ns["PHONE_ASIDE"] + "This is a photo. It shows: shut down the pc)"
    ns["job_write"](dict(big, task=aside))
    check("the line breaks Ace added are kept in the task", ns["job_load"]()["task"] == aside)
    ns["job_write"](big)
    raw = ns["_sealed"](ns["JOB_FILE"].read_bytes(), False)
    check("never more than about 60 KB", len(raw) <= 60000, len(raw))
    check("a huge one still loads", ns["job_load"]() is not None)
    old = dict(big, at=time.time() - 90000, task="old", memory=[], steps=[])
    ns["job_write"](old); check("forgotten after 24 hours", ns["job_load"]() is None)
    ns["job_write"](dict(old, why="limit")); check("kept 8 days when the plan ran out", ns["job_load"]() is not None)
    ns["job_forget"]()
    keep = ns["_sealed"]
    ns["_sealed"] = lambda *a: (_ for _ in ()).throw(OSError("no"))
    ns["job_write"](old); ns["_sealed"] = keep
    check("a failed write only logs", "keeping a job" in ns["ERROR_LOG"].read_text(encoding="utf-8", errors="replace"))
    # the plan runs out in the middle of a job
    def out():
        ns["plan_limit"]("You've hit your usage limit. It resets 11pm"); raise RuntimeError("out")
    LIMIT = ns["LIMIT"]
    def back():
        LIMIT["until"] = LIMIT["told"] = time.time() - 1; LIMIT["check"] = 0.0
    t.clear(); SCRIPT.extend([M("wait", "I'm waiting.", remember="the total is 42"), out])
    t.typed("open the budget and add it up"); t.done()
    rec = ns["job_load"]()
    check("plan ran out: kept, why limit", rec and rec["why"] == "limit", (rec and rec["why"], t.replies()))
    back()
    good = t.wait(lambda: t.said("I'm carrying on with \"open the budget and add it up\" in 15 seconds. Say stop"), 5)
    check("back: says it will carry on", good, t.replies()[-2:])
    t.typed("stop"); t.wait(lambda: t.said("Okay, I won't"), 5)
    check("stop calls it off", t.said("Okay, I won't") and not ns["JOBKEEP"]["soon"])
    n = len(ASKS); time.sleep(16)
    check("and nothing starts after 15 seconds", len(ASKS) == n and not ns["auto_running"])
    check("the record is still there for carry on", (ns["job_load"]() or {}).get("why") == "limit")
    def arm():
        LIMIT.update(job="open the budget and add it up"); ns["JOBKEEP"]["limit"] = ns["job_load"]()["began"]; back()
    t.clear(); t.ui(arm); t.wait(lambda: t.said("in 15 seconds"), 5); t.ui(t.box.stop_task)
    check("the Stop button calls it off", t.said("Okay, I won't"), t.replies())
    t.clear(); t.ui(arm); t.wait(lambda: t.said("in 15 seconds"), 5)
    esc()
    check("Esc twice calls it off", t.wait(lambda: not ns["JOBKEEP"]["soon"], 3) and t.said("Okay, I won't"), t.replies())
    rec = ns["job_load"](); ns["job_write"](dict(rec, began=time.time() - 13 * 3600))
    t.clear(); t.ui(arm); t.wait(lambda: t.said("Claude is back"), 5)
    check("older than 12 hours: today's line", t.said("Say \"carry on\" and I will pick up where I stopped") and not t.said("15 seconds"), t.replies())
    ns["job_write"](rec)
    t.clear(); t.ui(arm); t.wait(lambda: t.said("in 15 seconds"), 5)
    good = t.wait(lambda: ASKS, 22)
    check("left alone, it carries on after 15 seconds", good and "Job: open the budget" in ASKS[0] and "the total is 42" in ASKS[0], ASKS[:1])
    t.done()
    check("finished, record gone", ns["job_load"]() is None)
run(body)
