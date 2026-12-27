# What a job stops for, in the real app: paying, a command typed into a terminal, a program started, a saved password going to
# the wrong place, and deleting for good are always put to the user. What only sounds like it is not.
import os, sys; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from j_lib import *

def drive(box):
    o = ns["options"]; busy = ns["busy"]; o.update(countdown=0, job_ears=False, never_look=[], reach="pc", ask=False); o["yield"] = False
    ns["capture_png"] = lambda *a, **k: (ns["blank_png"](), None); ns["api_key"] = "dummy"; did = []; PAGE = {"at": "Shop | https://shop.example/cart", "items": []}
    class Page:  # a browser page with buttons that have names
        real = False; window = home = focus = None
        def elements(s): return [dict(kind="button", text=t, x=100 + 50 * i, y=100) for i, t in enumerate(PAGE["items"])]
        def where(s): return PAGE["at"]
        def rect(s): return (0, 0, 1000, 700)
        def page_text(s, *a, **k): return ""
        def screenshot(s, *a, **k): return ns["blank_png"]()
        def __getattr__(s, name):
            if name.startswith("__"): raise AttributeError(name)
            return lambda *a, **k: did.append((name,) + a)
    SCRIPT, n, asks = [], [0], []
    def step(action, text="", target=0, note="", content="", risky=""):
        return {"action": action, "text": text, "point": None, "content": content, "note": note or action, "target": target, "risky": risky, "plan": [], "plan_done": 0, "remember": ""}
    def move_(client, config, png, ask):
        asks.append(ask); m = SCRIPT[min(n[0], len(SCRIPT) - 1)]; allowed = "who allowed" in ask.rpartition("\n")[0][-400:] and n[0]
        n[0] += 1; return dict(m), "claude"
    ns["task_move"] = move_
    shown = []; orig = ns["AnswerBox"].handle
    def handle(self, kind, payload):
        if kind == "task_confirm": shown.append((payload[0], ns["PORTAL"]["pc_only"]))
        return orig(self, kind, payload)
    ns["AnswerBox"].handle = handle
    def ui(f):
        done = threading.Event(); box.root.after(0, lambda: (f(), done.set())); done.wait(15)
    def job(items, moves, answer=False, page=None, device=Page):
        """Runs one job. Returns what was asked, and what was done on the page."""
        del shown[:], did[:], asks[:]; PAGE["items"] = items; PAGE["at"] = page or "Shop | https://shop.example/cart"; n[0] = 0
        SCRIPT[:] = moves + [step("done", note="All done.")]; dev = device()
        ns["connect_browser"] = lambda *a, **k: dev; ns["ScreenDevice"] = lambda *a, **k: dev; ns["browser"] = dev; ns["let_go"] = lambda b: None
        ui(lambda: box.start_task("do the thing")); end = time.time() + 25; answered = 0
        while time.time() < end:
            if box.chat_waiting == "confirm" and len(shown) > answered:
                answered = len(shown); time.sleep(.2); ui(lambda: box.answer_task(answer))
            if n[0] and not busy.is_set() and not ns["auto_running"]: break
            time.sleep(.05)
        time.sleep(.3); return list(shown), [d for d in did if d[0] in ("click", "type", "replace", "key", "press", "secret", "choose")]
    asked, acted = job(["Place order"], [step("click", target=1, note="I'm clicking the button")])
    check("paying is asked about, though the model said nothing", len(asked) == 1 and "Place order" in asked[0][0] and asked[0][1], (asked, asks[-1:] and asks[-1][-600:]))
    check("and a no means it is not clicked", not acted, acted)
    asked, acted = job(["Continue"], [step("click", target=1, note="I'm placing the order")]); check("the model's own words count too", len(asked) == 1 and not acted, (asked, acted))
    asked, acted = job(["Start free trial"], [step("click", target=1)]); check("a free trial that turns into paying", len(asked) == 1 and not acted, (asked, acted))
    asked, acted = job(["Sort order"], [step("click", target=1, note="I'm sorting the list")]); check("Sort order is just clicked", not asked and acted, (asked, acted))
    asked, acted = job(["Subscribe"], [step("click", target=1, note="I'm subscribing")], page="Cats | https://www.youtube.com/watch?v=1"); check("Subscribe on YouTube is just clicked", not asked and acted, (asked, acted))
    asked, acted = job(["Subscribe"], [step("click", target=1, note="I'm subscribing")]); check("Subscribe in a shop is not", len(asked) == 1 and not acted, (asked, acted))
    asked, acted = job(["Delete forever"], [step("click", target=1, note="I'm removing it")]); check("deleting for good is asked about", len(asked) == 1 and not acted, (asked, acted))
    asked, acted = job(["Place order"], [step("click", target=1), step("click", target=1)], answer=True); check("a yes: it is clicked once", len(asked) == 1 and len(acted) == 1, (asked, acted))
    asked, acted = job(["Place order", "Buy now"], [step("click", target=1), step("click", target=1), step("click", target=2)], answer=True); check("a yes covers that one button only", len(asked) == 2, (asked, acted))
    # a saved sign-in in a page
    ns["load_signins"] = lambda: {"bank": {"user": "me", "secret": "made-up-pw", "host": "bank.example"}}; ns["save_signins"] = lambda *a: None
    asked, acted = job(["Password"], [step("secret", "bank password", target=1)], page="Sign in | https://bank.example/login"); check("the right site: typed without asking", not asked and "made-up-pw" in str(did), (asked, did, asks[-1][-300:]))
    asked, acted = job(["Password"], [step("secret", "bank password", target=1)], page="bank.example | https://evil.example/login"); check("a look-alike never gets it", "made-up-pw" not in str(did), (asked, did))
    # real windows: a terminal, and a password on the real screen
    term = open_window("Terminal", "#303030", 60, 200, 400, 300); notes = open_window("Notes", "#00c800", 600, 200, 360, 280)
    real = ns["ScreenDevice_"] if "ScreenDevice_" in ns else None
    class Screen(Page):
        real = True
        def __init__(s, win): s.window = s.home = win
        def where(s): return "Terminal"
        def elements(s): return []
    ns["SHELLS"] = ns["SHELLS"] + ("TkTopLevel",)
    ns["landing_window"] = lambda device, point=None: device.window
    asked, acted = job([], [step("type", "del /q *.*", note="I'm typing")], device=lambda: Screen(term.window))
    check("typing into a terminal is asked about, with every word", len(asked) == 1 and "del /q *.*" in asked[0][0] and asked[0][1], asked); check("and not typed on a no", "del /q" not in str(did), did)
    asked, acted = job([], [step("type", "dir", note="I'm typing"), step("type", "dir", note="I'm typing"), step("key", "Enter", note="I'm pressing Enter")], answer=True, device=lambda: Screen(term.window))
    check("allowed once: typed, and its Enter needs no second yes", len(asked) == 1 and "dir" in str(did), (asked, did))
    ns["SHELLS"] = ns["SHELLS"][:-1]
    asked, acted = job([], [step("type", "hello", note="I'm typing")], device=lambda: Screen(notes.window)); check("typing into another window is not", not asked and "hello" in str(did), (asked, did))
    asked, acted = job([], [step("secret", "bank password", note="I'm signing in")], device=lambda: Screen(notes.window))
    check("a saved password into a window that is not plainly the right one is asked about", len(asked) == 1 and "made-up-pw" not in str(did) and "made-up-pw" not in asked[0][0], (asked, did))
    opened = []; os.startfile = lambda p, *a: opened.append(str(p))
    asked, acted = job([], [step("open", "C:\\Users\\setup.exe")], device=lambda: Screen(notes.window)); check("a program is not started without a yes", len(asked) == 1 and not opened, (asked, opened))
    p = ns["ERROR_LOG"]; text = p.read_text() if p.exists() else ""; check("nothing went wrong on the way", "NameError" not in text and "TypeError" not in text, text[-900:])

ns["ERROR_LOG"].unlink(missing_ok=True); start(drive)
