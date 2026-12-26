# A job cut off for real: os._exit in the middle of sending.
from h_common import *
def body(t):
    t.o["ask"] = True
    plan = ["Open the homework", "Read the questions", "Write the answers", "Email them", "Tell me"]
    pw = "hunter2secretpw"
    ns["save_signins"]({"school": {"user": "kid@school.example", "secret": pw, "host": ""}})
    SCRIPT.extend([M("wait", "I'm waiting.", plan=plan, plan_done=2, remember="The lab is due Friday. My password is " + pw),
                   M("click", "I'm clicking Send to send the email", risky=True, plan_done=2),
                   M("click", "I'm clicking Send to send the email", risky=True, plan_done=2)])
    t.typed("open my chem homework and email it to the teacher")
    t.wait(lambda: t.box.chat_waiting == "confirm", 20)
    check("sending is asked about", t.box.chat_waiting == "confirm")
    rec = ns["job_load"]()
    check("a record is there while the job runs", rec and rec["why"] == "" and rec["plan"] == plan and rec["done"] == 2, rec)
    check("nothing about to be sent is noted before approval", rec["doing"] is None, rec["doing"])
    raw = ns["JOB_FILE"].read_bytes()
    check("the record is encrypted", b"chem" not in raw and raw[:4] != b"{\"ta")
    check("no sign-in value in it", pw not in json.dumps(rec) and "kid@school" not in json.dumps(rec), json.dumps(rec)[:600])
    def die():
        r = ns["job_load"]()
        check("doing is written before the send", r["doing"] and r["doing"]["kind"] == "send", r["doing"])
        print("%d/%d END" % (sum(ok), len(ok)), flush=True); os._exit(0)
    CLICK["do"] = die
    t.ui(lambda: t.box.answer_task(True))
    time.sleep(20); check("died in the click", False)
run(body)
