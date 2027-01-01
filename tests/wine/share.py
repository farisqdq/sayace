"""A job on the real screen while the user works in another window. Two Notepads: one is the job's, one the user's."""
import sys, os, time, threading, ctypes, subprocess, re
from ctypes import wintypes
APP = os.environ["APP"]
src = open(APP, encoding="utf-8").read()
cut = src.rindex('if __name__ == "__main__"')
ns = {"__name__": "screen_answer", "__file__": APP}
exec(compile(src[:cut], "screen_answer", "exec"), ns)
u = ctypes.WinDLL("user32"); n = good = 0
def check(name, ok, extra=""):
    global n, good
    n += 1; good += bool(ok); print(("PASS " if ok else "FAIL ") + name, "" if ok else str(extra)[:400], flush=True)
front, owner = ns["front_window"], ns["window_owner"]
before = ns["top_windows"]()
def notepad(name, x):
    f = os.path.join(os.environ["TEMP"], name + ".txt"); open(f, "w").write("")
    p = subprocess.Popen(["notepad", f]); end = time.time() + 15
    while time.time() < end:
        for w in ns["top_windows"]():
            t = ctypes.create_unicode_buffer(200); u.GetWindowTextW(ctypes.c_void_p(w), t, 200)
            if name in t.value: u.MoveWindow(ctypes.c_void_p(w), x, 40, 420, 300, True); return p, w
        time.sleep(.1)
    raise SystemExit("no notepad")
job, J = notepad("jobside", 20); mine, M = notepad("userside", 120)   # the user's lies half over the job's
def text(w):
    u.FindWindowExW.restype = ctypes.c_void_p; e = u.FindWindowExW(ctypes.c_void_p(w), None, "Edit", None)
    b = ctypes.create_unicode_buffer(4000); u.SendMessageW(ctypes.c_void_p(e), 0xD, 4000, b); return b.value
ns["bring_front"](J); time.sleep(.3)
check("a window can be brought to the front", front() == J); check("and the other one", ns["bring_front"](M) and front() == M); ns["bring_front"](J); time.sleep(.2)
real_last = ns["last_input"]; hands = {"extra": 0, "at": 0.0}
k = ctypes.windll.kernel32; k.GetTickCount.restype = ctypes.c_uint
def last():   # the user's own hand: the later of the real one and the pretended one
    return max(real_last(), hands["extra"]) or 1
ns["last_input"] = last
def touch(): hands["extra"] = k.GetTickCount()
o = ns["options"]; o.update(safe=False, names=False, reach="folder", folder="", ask=False, clicks="mouse"); o["yield"] = True
ns["proof_of_job"] = lambda *a: None; ns["find_claude"] = lambda: None; ns["claude_warm_ok"] = lambda: False
events = ns["events"]; heard = []
def drain():
    while not events.empty(): heard.append(events.get())
def run(script, limit=60):
    """script: what the model answers, each with what the user does meanwhile."""
    del heard[:]; asks = []
    area = (0, 0, 1024, 768)
    dev = ns["ScreenDevice"](area, J); ns["browser"] = dev
    def move(client, config, png, ask):
        i = len(asks); asks.append((ask, png, front()))
        if i >= len(script): return {"action": "done", "note": "Done it."}, "claude"
        step, during = script[i]
        if during: during()
        return dict(step), "claude"
    ns["task_move"] = move; ns["auto_stop"].clear(); began = time.time()
    t = threading.Thread(target=ns["run_task"], args=("write in the box",), daemon=True); t.start(); t.join(limit); took = time.time() - began
    drain(); done = [p for k_, p in heard if k_ == "task_done"]; return asks, (done[-1][2] if done else None), took, dev
def P(x, y): return [round(y / 768 * 1000, 1), round(x / 1024 * 1000, 1)]
where = P(60, 200)
click = lambda t: {"action": "type", "text": t, "point": where, "note": "typing"}
key = lambda t: {"action": "type", "text": t, "note": "typing on"}
# 1. the user only moves the mouse about, all the time
stop = threading.Event()
def busy_hands():
    while not stop.is_set(): touch(); time.sleep(.03 if (time.time() % 1.4) < .8 else .62)
threading.Thread(target=busy_hands, daemon=True).start()
asks, end, took, _ = run([(click("one "), lambda: time.sleep(.5)), (key("two "), lambda: time.sleep(.5)), (key("three"), lambda: time.sleep(.5))])
stop.set(); time.sleep(.7)
check("the job gets done while the mouse keeps moving", text(J).split() == ["one", "two", "three"] and end == "Done it.", (text(J), end)); check(f"without looking again or long waits ({took:.1f} s for 3 steps)", len(asks) == 4 and took < 14, (len(asks), took))
# 2. the user goes to another window while Ace thinks
def away(): time.sleep(.2); ns["bring_front"](M); touch(); time.sleep(.3)
asks, end, took, dev = run([(key(" four"), away), (key(" five"), None), (key(" six"), lambda: time.sleep(.3))])
check("the job's words land in the job's window", text(J).split() == ["one", "two", "three", "four", "five", "six"], text(J)); check("and none in the user's", text(M) == "", text(M))
check("the user has their own window back while Ace thinks", asks[1][2] == M and asks[2][2] == M, [a[2] for a in asks]); check("and at the end", front() == M, (front(), J, M)); check(f"in good time ({took:.1f} s)", took < 14, took)
# 3. the place to click is covered by the user's window: look again, with the job's window in front
ns["bring_front"](J); time.sleep(.3)
over = P(300, 200)
asks, end, took, _ = run([({"action": "type", "text": " seven", "point": over, "note": "x"}, away)])
check("a covered place is uncovered first, and still counts as the same", text(J).split()[-1] == "seven" and text(M) == "" and len(asks) == 2, (text(J), text(M), len(asks)))
# 4. the place really changed meanwhile
ns["bring_front"](J); time.sleep(.3)
def changes():
    u.FindWindowExW.restype = ctypes.c_void_p; e = u.FindWindowExW(ctypes.c_void_p(J), None, "Edit", None)
    u.SendMessageW(ctypes.c_void_p(e), 0xC, 0, ctypes.c_wchar_p("\r\n".join(["MMMMMMMMMMMMMMMMMMMMMMMMMMMMMMMMMMMMMMMMMMM"] * 14))); touch(); time.sleep(.3)
asks, end, took, _ = run([(click(" no"), changes)])
check("when the place itself changed, it looks again before acting", len(asks) == 2 and " no" not in text(J) and "look at it afresh" in asks[1][0], (len(asks), text(J)[-40:]))
# 5. things that do not touch the screen do not wait at all
stop.clear(); threading.Thread(target=lambda: [(touch(), time.sleep(.05)) for _ in iter(lambda: stop.is_set(), True)], daemon=True).start()
asks, end, took, _ = run([({"action": "wait", "note": "waiting"}, None)]); check(f"a step that needs no hands does not wait for the user's ({took:.1f} s)", took < 5, took)
# 6. somebody who never pauses: it says what it is waiting for, and goes on after a while
t0 = time.time(); said = []; ns["wait_for_user"](limit=3, typing=3, late=lambda: said.append(1)); stop.set(); check("never a pause: said once, and then it goes on", 2.5 < time.time() - t0 < 5 and said == [1], (time.time() - t0, said))
# 7. Esc twice says why
ns["STOP_WHY"].update(at=time.time(), text="Stopped, because you pressed Esc twice.")
def halt(): ns["auto_stop"].set()
asks, end, took, _ = run([(key("x"), halt)]); check("stopped with Esc: it says so", end == "Stopped, because you pressed Esc twice.", end)
for p in (job, mine): p.kill()
print(f"{good}/{n} END", flush=True); os._exit(0)
