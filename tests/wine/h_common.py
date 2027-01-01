# Shared by the h_ drivers: the app under Wine with a stand-in AI, its own APPDATA, and power_now replaced.
import os, sys, time, threading, json, re, shutil, traceback
DATA = os.environ.get("H_DATA", r"Z:\tmp\h_ace_data")
if not os.environ.get("H_KEEP"):
    shutil.rmtree(DATA, ignore_errors=True)
os.makedirs(DATA, exist_ok=True)
os.environ["APPDATA"] = DATA
ns = {"__name__": "sa"}
exec(compile(open(os.environ.get("APP", r"Z:\home\user\sayace\screen_answer.pyw"), encoding="utf-8").read(), "screen_answer", "exec"), ns)
POWERED = []
ns["power_now"] = lambda kind: POWERED.append(kind)  # NEVER the real thing
for n in ("extension_server", "launcher_watch", "door_watch", "wake_watch", "update_loop", "portal_loop"):
    ns[n] = lambda *a, **k: None
ok = []
def check(name, good, extra=""):
    ok.append(bool(good)); print(("PASS " if good else "FAIL ") + name, extra if not good else "", flush=True)

SCRIPT, ASKS = [], []
def M(action="done", note="Done.", text="", risky=False, plan=None, plan_done=0, remember="", more=None, point=(500, 500)):
    return {"action": action, "note": note, "text": text, "content": "", "risky": risky, "target": 0, "point": list(point),
            "plan": plan or [], "plan_done": plan_done, "remember": remember, "more": more or []}
def fake_move(client, config, png, ask):
    ASKS.append(ask); time.sleep(.25)
    move = SCRIPT.pop(0) if SCRIPT else M(note="All done.")
    if callable(move):
        move = move()
    return move, "claude"
REAL_MOVE, ns["task_move"] = ns["task_move"], fake_move
class Talk:
    ready = []
    def ask(s, message, model, timeout, on=None):
        t = json.loads(message)["message"]["content"][0]["text"].split("The user says: ")[1]; time.sleep(.2)
        return {"result": "JOB"}
    def rest(s): pass
    def close(s): pass
ns["claude_talk"] = Talk(); ns["claude_warm_ok"] = lambda: True; ns["find_claude"] = lambda: "claude"
ns["short_text"] = lambda *a, **k: ""; ns["chat_name"] = lambda *a: None; ns["claude_talk_ready"] = lambda *a: None
ns["connect_browser"] = lambda: (_ for _ in ()).throw(RuntimeError())
ns["capture_png"] = lambda *a, **k: (ns["blank_png"](), None)
CLICK = {"do": None}
class Dev:
    real = True
    def __init__(s, *a): pass
    def __getattr__(s, n): return lambda *a, **k: None
    def rect(s): return (0, 0, 1000, 700)
    def elements(s): return []
    def where(s): return "Desktop"
    def key(s, t): return True
    def click(s, *a):
        if CLICK["do"]: CLICK["do"]()
ns["ScreenDevice"] = Dev; ns["let_go"] = lambda b: None
SAID = []
ns["speak"] = lambda text, *a, **k: SAID.append(text)

def esc(box=None):
    import ctypes
    for _ in range(2):  # held long enough to be seen by the poll, as a finger would
        ctypes.windll.user32.keybd_event(0x1B, 0, 0, 0); time.sleep(.15); ctypes.windll.user32.keybd_event(0x1B, 0, 2, 0); time.sleep(.12)
def run(drive_body):
    Box = ns["AnswerBox"]; held = []
    orig = Box.__init__
    def init(self, *a, **k): orig(self, *a, **k); held.append(self)
    Box.__init__ = init
    def drive():
        try:
            time.sleep(2.0); box = held[0]; root = box.root; o = ns["options"]
            o.update(voice_reply=False, calls=True, wake=False, safe=False, follow_up=False, quiet_until=0, my_voice=False,
                     local_model="", countdown=0, typed=True)
            o["yield"] = False
            class T: pass
            t = T(); t.box = box; t.o = o
            def ui(f):
                done = threading.Event(); out = []
                root.after(0, lambda: (out.append(f()), done.set())); done.wait(15); return out[0] if out else None
            def wait(f, sec=12):
                e = time.time() + sec
                while time.time() < e and not f(): time.sleep(.02)
                return f()
            def typed(text):
                def go(): box.open_chat(); box.chat_entry.delete(0, "end"); box.chat_entry.insert(0, text); box.chat_send()
                ui(go)
            def replies(): return [i.get("text", "") for i in box.chat_log if i.get("kind") == "reply"]
            def said(part): return any(part in r for r in replies())
            def clear():
                del box.chat_log[:]; del SCRIPT[:]; del ASKS[:]; box.chat_run = None
            t.ui, t.wait, t.typed, t.replies, t.said, t.clear = ui, wait, typed, replies, said, clear
            t.idle = lambda: not ns["busy"].is_set() and not ns["auto_running"]
            t.done = lambda sec=20: (wait(lambda: ns["auto_running"], 3), wait(t.idle, sec))[1]
            drive_body(t)
        except Exception:
            check("ran through", False, traceback.format_exc())
        print("%d/%d END" % (sum(ok), len(ok)), flush=True); os._exit(0)
    threading.Thread(target=drive, daemon=True).start(); ns["main"]()
