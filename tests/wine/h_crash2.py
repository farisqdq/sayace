# The next start: finds the record, says the line, carries on, and asks before sending again.
from h_common import *
def body(t):
    t.o["ask"] = False
    ns["options"]["countdown"] = 0
    good = t.wait(lambda: t.said("job stopped at part 3 of 5 when Ace closed. Say carry on and I'll pick it up."), 12)
    check("the line at the next start", good, t.replies())
    check("nothing started by itself", not ns["auto_running"] and not ASKS)
    check("the line comes once", sum("when Ace closed" in r for r in t.replies()) == 1)
    send = M("click", "I'm clicking Send to send the email", risky=True, plan_done=2)
    SCRIPT.extend([M("wait", "I'm looking first.", plan_done=2), send])
    t.typed("carry on")
    t.wait(lambda: t.box.chat_waiting == "confirm", 20)
    first = ASKS[0] if ASKS else ""
    check("first ask has the notes", "The lab is due Friday" in first, first[-900:])
    check("first ask has the plan", "Email them" in first and "(2 finished)" in first)
    check("first ask says it was cut off and what it was doing", "cut off" in first and "you were about to: I'm clicking Send" in first
          and "never repeat it without checking" in first, first[-900:])
    check("first ask has the earlier steps", "I'm waiting" in first)
    check("asked before sending again, though Ask is off", t.box.chat_waiting == "confirm"
          and "may already have gone through" in str(t.box.chat_run["confirm"][0]), t.box.chat_run)
    t.ui(lambda: t.box.answer_task(False)); t.done()
    rec = ns["job_load"]()
    check("said no: record kept, still knows what it was doing", rec and rec["why"] == "stopped" and rec["doing"]["kind"] == "send", rec and (rec["why"], rec["doing"]))
    t.clear(); clicks = []; CLICK["do"] = lambda: clicks.append(1)
    SCRIPT.extend([send, send])
    t.typed("pick up where you left off")
    t.wait(lambda: t.box.chat_waiting == "confirm", 20)
    check("asked again on the next carry on", t.box.chat_waiting == "confirm" and not clicks)
    t.ui(lambda: t.box.answer_task("all")); t.done()
    check("after yes it is sent once", len(clicks) == 1, clicks)
    check("a finished job leaves no record", ns["job_load"]() is None and not ns["JOB_FILE"].exists())
    t.clear(); t.typed("carry on")
    t.done(8)
    check("with no record, carry on is as before (an ordinary request)", ASKS and "Job: carry on" in ASKS[0] and "cut off" not in ASKS[0], ASKS[:1])
    ns["JOB_FILE"].write_bytes(b"not a record at all")
    check("a corrupt record is ignored and removed", ns["job_load"]() is None and not ns["JOB_FILE"].exists())
    ns["JOB_FILE"].write_bytes(ns["_sealed"](b'{"task": 5}', True))
    check("a wrong shaped record too", ns["job_load"]() is None and not ns["JOB_FILE"].exists())
    check("and forget that job with none is left alone", ns["job_command"]("forget that job") is None)
run(body)
