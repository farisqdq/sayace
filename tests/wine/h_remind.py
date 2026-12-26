# The remind action: two reminders, bad ones, the same again the next day, "cancel those", named days in the chat.
from h_common import *
def body(t):
    day = lambda n, hm: time.strftime("%Y-%m-%d ", time.localtime(time.time() + n * 86400)) + hm
    one, two = day(3, "19:00") + " | Chem lab is due tomorrow", day(4, "19:00") + " | Essay is due tomorrow"
    move = M("remind", "I'm setting your reminders.", text=one, risky=True,
             more=[{"action": "remind", "text": two, "target": 0, "point": None, "note": ""},
                   {"action": "remind", "text": "2026-02-30 10:00 | not a day", "target": 0, "point": None, "note": ""},
                   {"action": "remind", "text": day(-1, "10:00") + " | too late", "target": 0, "point": None, "note": ""},
                   {"action": "remind", "text": day(200, "10:00") + " | too far", "target": 0, "point": None, "note": ""},
                   {"action": "remind", "text": "tomorrow | no", "target": 0, "point": None, "note": ""}])
    SCRIPT.extend([move, M(note="I looked at your assignments.")])
    t.typed("check my assignments and remind me the evening before each one is due"); t.done()
    rems = t.o["reminders"]
    check("two reminders set", [r["text"] for r in rems] == ["Reminder: Chem lab is due tomorrow.", "Reminder: Essay is due tomorrow."], rems)
    check("never asked about, nothing risky", not t.box.chat_waiting)
    name = lambda n: time.strftime("%A", time.localtime(time.time() + n * 86400))
    want = f"I looked at your assignments. I set 2 reminders: chem lab {name(3)} 7 PM, essay {name(4)} 7 PM."
    check("the done line says what was set, made by code", t.replies()[-1] == want, (t.replies()[-1], want))
    second = ASKS[1]
    check("bad date, past, too far and no time are each refused", "is not a real date" in second and "already past" in second
          and "120 days away" in second and "text must be like" in second, second[-1200:])
    t.clear(); SCRIPT.extend([M("remind", "I'm setting them.", text=one.replace("Chem lab is", "The chem lab is")), M(note="Done.")])
    t.typed("check my assignments again and remind me the evening before"); t.done()
    check("the next day's run does not set it twice", len(t.o["reminders"]) == 2 and "set earlier" in ASKS[1]
          and t.replies()[-1] == "Done.", (t.o["reminders"], t.replies()))
    ns["REMINDED"].update(items=list(t.o["reminders"]), at=time.time())
    t.typed("cancel those"); t.wait(lambda: t.said("took out those 2 reminders"), 6)
    check("cancel those takes them out", t.said("took out those 2 reminders") and not t.o["reminders"], t.replies())
    t.clear(); SCRIPT.extend([move, M(note="Done.")])
    t.typed("check my assignments once more and remind me the evening before"); t.done()
    check("cancelled ones are not set again", not t.o["reminders"], t.o["reminders"])
    check("fingerprints are encrypted", b"chem" not in ns["REMINDED_FILE"].read_bytes().lower())
    # after it rang
    t.o["reminders"] = []
    made = []
    check("set once", ns["job_remind"](day(5, "08:00") + " | Bring\x00 the\x07 form " + "x" * 300, made).startswith("set a reminder"))
    text = t.o["reminders"][0]["text"]
    check("control characters out, 120 at most", "\x00" not in text and "\x07" not in text and len(text) <= 131, (len(text), text))
    t.o["reminders"] = []
    check("not set again after it rang", "set earlier" in ns["job_remind"](day(5, "08:00") + " | Bring the form " + "x" * 300, made))
    made = []
    got = [ns["job_remind"](day(6, "%02d:%02d" % (8 + i // 4, i % 4 * 10)) + " | task %d" % i, made) for i in range(23)]
    check("20 a job at most", len(made) == 20 and "too many" in got[-1], (len(made), got[-1]))
    t.o["reminders"] = [{"at": time.time() + 9999, "text": "x%d" % i} for i in range(40)]
    check("40 in all at most", "too many" in ns["job_remind"](day(7, "08:00") + " | one more", []) and len(t.o["reminders"]) == 40)
    ns["REMINDED"].update(items=[{"at": 1, "text": "gone"}], at=time.time() - 901)
    check("after 15 minutes 'cancel those' means nothing here", ns["remind_cancel"]("cancel those") is None)
    ns["REMINDED"].update(items=[], at=0)
    check("and with nothing set, neither", ns["remind_cancel"]("undo those reminders") is None)
    t.o["reminders"] = []
    t.clear(); t.typed("remind me on thursday at 7pm to call mum"); t.wait(lambda: t.said("Thursday at 7:00 PM"), 6)
    check("named day typed in the chat", t.said("I will remind you on Thursday at 7:00 PM") or t.said("today at 7:00 PM"), t.replies())
    t.ui(lambda: t.box.heard("remind me to hand in the essay next monday"))
    t.wait(lambda: len(t.o["reminders"]) == 2, 8)
    check("named day spoken", len(t.o["reminders"]) == 2 and time.localtime(t.o["reminders"][1]["at"]).tm_hour == 9, t.o["reminders"])
run(body)
