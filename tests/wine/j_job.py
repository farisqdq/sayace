import os, sys, random; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from j_lib import *

def drive(box):
    o = ns["options"]; busy = ns["busy"]
    o.update(countdown=0, job_ears=False, never_look=["Secretbank", "chase.com"], reach="pc")
    o["yield"] = False
    ns["api_key"] = "dummy"
    bank = open_window("Secretbank - accounts", "#ff00ff", 60, 200, 400, 300)
    note = open_window("Notes", "#00c800", 600, 200, 360, 280)
    rect = ns["ScreenDevice"]((0, 0, 1280, 800)).area
    def at(x, y): return [int(y / 800 * 1000), int(x / 1280 * 1000)]
    def step(action, text="", point=None, content="", note_=""):
        return {"action": action, "text": text, "point": point, "content": content, "note": action, "target": 0, "risky": "", "plan": [], "plan_done": 0, "remember": ""}
    SCRIPT = [step("click", point=at(260, 350)), step("click", point=at(780, 340)), step("navigate", "https://www.chase.com/"),
              step("open", "https://chase.com/login"), step("window", "Secretbank", content="close"), step("done", "That is on your never look list, so I left it alone.")]
    asks, pictures, n = [], [], [0]
    def move(client, config, png, ask):
        import io
        asks.append(ask); pictures.append(ns["Image"].open(io.BytesIO(png)).convert("RGB"))
        m = SCRIPT[min(n[0], len(SCRIPT) - 1)]; n[0] += 1; time.sleep(.3); return m, "claude"
    ns["task_move"] = move
    opened = []; os.startfile = lambda p, *a: opened.append(str(p))
    front(note.window)
    was = got(bank).get("clicks")
    box.root.after(0, lambda: box.start_task("tidy up"))
    end = time.time() + 60
    while time.time() < end and not (n[0] >= len(SCRIPT) and not busy.is_set() and not ns["auto_running"]): time.sleep(.2)
    last = asks[-1] if asks else ""
    print("   chat:", [i.get("text", "")[:200] for i in box.chat_log][-4:], "busy", busy.is_set(), ns["auto_running"], box.chat_waiting, flush=True)
    import traceback
    for ident, frame in sys._current_frames().items():
        text = "".join(traceback.format_stack(frame))
        if "run_task" in text: print(text[-1200:], flush=True)
    p = ns["ERROR_LOG"]
    print("   errors:", p.read_text()[-900:] if p.exists() else "", flush=True)
    print("   steps asked:", n[0], "| steps text:", last.partition("Steps so far:\n")[2][:900].replace("\n", " / "), flush=True)
    check("the job ran through its steps", n[0] >= len(SCRIPT), n)
    check("the prompt says what the black parts are", asks and asks[0].startswith(ns["PRIVATE_PROMPT"]), asks[:1] and asks[0][:80])
    pics = [p for p in pictures]
    check("no picture the job saw holds the private colour", pics and all(count(p, MAGENTA) == 0 for p in pics), [count(p, MAGENTA) for p in pics])
    check("the job's click in the private window did not land", got(bank).get("clicks") == was, got(bank))
    check("the job's click elsewhere did", got(note).get("clicks") >= 1, got(note))
    check("no private address was opened", not opened, opened)
    check("the private window is still there", bool(u.FindWindowW(None, "Secretbank - accounts")))
    check("each refusal reads as a step that did not work", last.count("did not work: that is private") >= 3, last.count("did not work: that is private"))

start(drive)
