# The countdown: cancelled by button, word, Stop, Esc; running out; held back for unsaved work; asked for in a job.
import subprocess
from h_common import *
def body(t):
    P = ns["POWER"]
    real_titles = ns["window_titles"]
    note = subprocess.Popen(["notepad.exe"]); time.sleep(3)
    titles = real_titles()
    check("a real window's title is read, Untitled counts as unsaved", any(ns["UNSAVED_TITLE"].search(x) for x in titles), titles)
    note.kill(); time.sleep(.5)
    ns["window_titles"] = lambda: ["Ace"]
    ns["POWER_SECONDS"] = 30
    def start(text="put the pc to sleep"):
        t.clear(); t.typed(text)
        return t.wait(lambda: P["event"] and getattr(t.box, "power_panel", None) and t.ui(lambda: t.box.power_panel.winfo_exists()), 8)
    check("typed: a countdown window", start() and t.said("The PC will go to sleep in 30 seconds. Say cancel to stop it."), t.replies())
    ev = P["event"]
    check("the window is really on the screen, with its Cancel button", t.wait(lambda: t.ui(lambda: t.box.power_cancel.winfo_viewable()), 4))
    t.ui(lambda: t.box.power_cancel.event_generate("<Button-1>"))
    check("the Cancel button calls it off", t.wait(lambda: ev.is_set(), 4) and t.said("will not go to sleep"), t.replies())
    check("and the window goes", t.wait(lambda: not t.ui(lambda: t.box.power_panel.winfo_exists()), 3))
    for word in ("cancel", "stop", "never mind"):
        start(); ev = P["event"]; t.typed(word)
        check("the word %r calls it off" % word, t.wait(lambda: ev.is_set(), 6), t.replies())
    start(); ev = P["event"]; t.ui(lambda: t.box.heard("stop"))
    check("spoken stop", t.wait(lambda: ev.is_set(), 6))
    start(); ev = P["event"]; t.ui(t.box.stop_task)
    check("the Stop button calls it off", ev.is_set() and t.said("will not go to sleep"), t.replies())
    start(); ev = P["event"]; esc()
    check("Esc twice calls it off", t.wait(lambda: ev.is_set(), 4), t.replies())
    ns["PORTAL"]["inside"] = True
    start(); ev = P["event"]; t.ui(lambda: t.box.phone_said("cancel"))
    check("cancel from the phone", t.wait(lambda: ev.is_set(), 6), t.replies())
    ns["PORTAL"]["inside"] = False
    check("nothing was powered", POWERED == [], POWERED)
    ns["POWER_SECONDS"] = 2
    start("restart the pc")
    check("running out restarts, once", t.wait(lambda: POWERED == ["restart"], 8) and not P["event"], POWERED)
    time.sleep(1.5); check("once only", POWERED == ["restart"], POWERED); del POWERED[:]
    # held back
    ns["window_titles"] = lambda: ["Ace", "*essay.txt - Notepad"]
    t.clear(); t.typed("shut down the pc"); t.wait(lambda: t.said("unsaved work"), 6)
    check("unsaved window: says so, no countdown", t.said("\"*essay.txt - Notepad\" looks like it has unsaved work.") and not P["event"], t.replies())
    time.sleep(3); check("and nothing happens by itself", not POWERED)
    t.typed("cancel"); t.wait(lambda: t.said("will not shut down"), 6)
    check("cancel drops it", not P["held"])
    t.typed("yes"); t.done(8); check("a later yes does nothing", not P["event"] and not POWERED)
    t.clear(); t.typed("turn off the computer"); t.wait(lambda: t.said("unsaved work"), 6)
    t.typed("it is fine")
    check("fine: now it counts down and shuts down", t.wait(lambda: POWERED == ["shutdown"], 10), (POWERED, t.replies())); del POWERED[:]
    start("put my computer to sleep")
    check("sleep is not held by an unsaved window", t.wait(lambda: POWERED == ["sleep"], 8)); del POWERED[:]
    ns["window_titles"] = lambda: ["Ace"]
    ns["auto_running"] = True
    line = ns["power_ask"]("restart")
    check("a running job holds it", "A job is still running" in line and not P["event"], line)
    ns["auto_running"] = False; P["held"] = None
    ns["POWER_SECONDS"] = 2
    t.clear(); ns["power_ask"]("shutdown"); ns["auto_running"] = True
    check("a job begun during the countdown holds the shut down", t.wait(lambda: t.said("A job started, so I have not let the PC shut down"), 8) and not POWERED and P["held"], (POWERED, t.replies()))
    ns["auto_running"] = False; P["held"] = None
    # in a job
    t.clear(); SCRIPT.extend([M("system", "I'm shutting it down.", text="shut down"), M(note="Tidied.")])
    t.typed("open the report and tidy it up then look at the headings"); t.done()
    check("a job not asked to may not", "did not ask" in ASKS[1] and not P["event"] and not POWERED, ASKS[1][-500:])
    ns["POWER_SECONDS"] = 2
    t.clear(); SCRIPT.extend([M("system", "I'm noting that.", text="shut down"), M(note="Tidied.")])
    t.typed("open the report and tidy it up and then shut down the pc"); t.done()
    check("asked for in the job: after it, with the countdown", t.wait(lambda: POWERED == ["shutdown"], 10) and t.said("in 2 seconds"), (POWERED, t.replies()))
    del POWERED[:]
    ns["POWER_SECONDS"] = 30
    t.clear(); SCRIPT.extend([M("system", "Noting.", text="sleep")] + [M("wait", "Waiting.")] * 20)
    t.typed("open the report and then put the pc to sleep"); t.wait(lambda: len(ASKS) > 2, 15); t.ui(t.box.stop_task); t.done(); time.sleep(1.5)
    check("a stopped job does not go on to sleep", not P["event"] and not POWERED, (POWERED, t.replies()))
    t.clear()
    for words in ("restart", "turn off the tv", "restart the song"):
        check("left alone: " + words, ns["power_words"](words) == "" and not P["event"])
run(body)
