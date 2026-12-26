# Fixes after review: a held shut down while a job runs, the carried-on question, the lapse, a watch ending in "shut down".
from h_common import *
def body(t):
    P = ns["POWER"]
    ns["window_titles"] = lambda: ["Ace"]
    ns["POWER_SECONDS"] = 30
    t.o["ask"] = True
    notes = lambda: any("has just added" in a for a in ASKS)
    def job():
        t.clear(); SCRIPT.extend([M("wait", "Waiting.")] * 100)
        t.typed("open the report and read every page of it")
        t.wait(lambda: len(ASKS) > 1, 10)
    def held():
        return bool(t.wait(lambda: P["held"], 5))
    def off():
        ev = P["event"]
        if ev: ev.set()
        P.update(event=None, held=None)
    for name, send in (("typed", t.typed), ("spoken", lambda w: t.ui(lambda: t.box.heard(w))),
                       ("in a call or follow up", lambda w: t.ui(lambda: t.box.job_said(w, meant=True)))):
        job()
        send("shut down the pc")
        check(name + " while a job runs: says so and waits", held() and t.wait(lambda: t.said("A job is still running"), 4) and not P["event"], t.replies())
        send("cancel")
        check(name + " cancel drops it and the job goes on", t.wait(lambda: not P["held"], 4) and t.wait(lambda: t.said("will not shut down"), 4)
              and ns["auto_running"] and not ns["auto_stop"].is_set(), t.replies())
        send("shut down the pc"); held()
        send("yes")
        check(name + " yes starts the countdown", t.wait(lambda: P["event"], 5), (P["held"], t.replies()))
        send("cancel")
        check(name + " cancel in the countdown leaves the job", t.wait(lambda: not P["event"], 4) and ns["auto_running"] and not ns["auto_stop"].is_set())
        check(name + ": none of it went to the job as a note", not notes() and not ns["task_notes"], ns["task_notes"])
        t.ui(t.box.stop_task); t.done(); off()
    job(); n = len(ASKS)
    t.ui(lambda: t.box.job_said("yes", meant=True))
    check("with nothing held a yes is still the job's", t.wait(lambda: notes(), 6))
    t.ui(t.box.stop_task); t.done(); off()
    job()
    ns["PORTAL"]["inside"] = True
    t.ui(lambda: t.box.phone_said("shut down the pc"))
    check("phone while a job runs", held() and not P["event"], t.replies())
    t.ui(lambda: t.box.phone_said("cancel"))
    check("phone cancel leaves the job", t.wait(lambda: not P["held"], 4) and ns["auto_running"] and not ns["auto_stop"].is_set())
    ns["PORTAL"]["inside"] = False
    t.ui(t.box.stop_task); t.done(); off()
    check("nothing was powered", POWERED == [], POWERED)

    # the question lapses, and says so
    ns["HELD_FOR"] = 2
    ns["window_titles"] = lambda: ["Ace", "*essay.txt - Notepad"]
    t.clear(); t.typed("shut down the pc"); t.wait(lambda: t.said("unsaved work"), 6)
    check("lapse: says nobody answered", t.wait(lambda: t.said("Nobody said yes, so I did not shut down."), 8) and not P["held"], t.replies())
    t.clear(); t.typed("turn off the computer"); t.wait(lambda: t.said("unsaved work"), 6); t.typed("cancel"); time.sleep(3)
    check("lapse: nothing more after cancel", not t.said("Nobody said yes"), t.replies())
    ns["HELD_FOR"] = 120; ns["window_titles"] = lambda: ["Ace"]

    # a watch that ends in just "shut down" or "sleep"
    ns["POWER_SECONDS"] = 1; ns["watch_wait"] = lambda *a: .3; ns["look_text"] = lambda *a, **k: "YES"
    for words, kind in (("when the render is finished, shut down", "shutdown"), ("when that's done, sleep", "sleep")):
        t.clear(); t.typed(words)
        check("watch: " + words, t.wait(lambda: POWERED == [kind], 12) and not ASKS, (POWERED, t.replies()))
        del POWERED[:]; time.sleep(.5)

    # carried on, with "Ask before risky steps" off
    t.o["ask"] = False; t.o["countdown"] = 0
    def carried(kind, moves):
        ns["job_write"]({"task": "email my essay to the teacher", "context": "", "began": time.time(), "at": time.time(), "why": "",
                         "plan": [], "done": 0, "memory": [], "steps": [], "made": [], "number": 3,
                         "doing": {"kind": kind, "what": "I'm clicking Send to send the email"}})
        t.clear(); SCRIPT.extend(moves); clicks = []; CLICK["do"] = lambda: clicks.append(1)
        t.typed("carry on")
        return clicks
    def question(part):
        return t.wait(lambda: t.box.chat_waiting == "confirm" and part in str((t.box.chat_run or {}).get("confirm")), 12)
    look = M("click", "I'm opening the Sent folder to see whether the send went through", point=(100, 100))
    send = M("click", "I'm clicking Send to send the email", risky=True, point=(800, 800))
    clicks = carried("send", [look, look, send])
    check("a look that reads as a send is asked about", question("Sent folder"))
    t.ui(lambda: t.box.answer_task(True))
    check("the send itself is still asked about", question("clicking Send") and len(clicks) == 1, clicks)
    t.ui(lambda: t.box.answer_task(False)); t.done()
    check("no: not sent", len(clicks) == 1, clicks)
    clicks = carried("send", [send, send, M(note="Sent.")])
    check("asked once before sending", question("may already have gone through"))
    t.ui(lambda: t.box.answer_task(True)); t.done()
    check("yes: sent once, not asked twice for the same step", len(clicks) == 1 and t.said("Sent."), (clicks, t.replies()))
    clicks = carried("send", [send, send, send, M(note="x")])
    question("may already"); t.ui(lambda: t.box.answer_task(True))
    check("a second send after the approved one is asked about", question("may already") and len(clicks) == 1, clicks)
    t.ui(lambda: t.box.answer_task(False)); t.done()
    # the yes was for one spot: a different one is asked about again
    clicks = carried("send", [send, M("click", "I'm clicking Send to send the email", risky=True, point=(200, 300))])
    question("may already"); t.ui(lambda: t.box.answer_task(True)); time.sleep(1.5)
    check("another spot after a yes is asked about", question("may already") and not clicks, clicks)
    t.ui(lambda: t.box.answer_task(False)); t.done()
    for cut, note in (("send", "I'm submitting it"), ("submit", "Submitting it to post my answer")):
        clicks = carried(cut, [M("click", note, point=(300, 300))])
        check("cut off doing %s, then %r: asked" % (cut, note), question("may already") and not clicks, clicks)
        t.ui(lambda: t.box.answer_task(False)); t.done()
run(body)
