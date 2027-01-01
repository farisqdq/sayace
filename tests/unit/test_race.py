"""A job's step must not wait for a Claude that says nothing. Real processes stand in for Claude Code; the seconds are a tenth
of the real ones. Run: python3 test_race.py"""
import ast, json, os, queue, re, subprocess, sys, tempfile, threading, time, types
HERE = os.path.dirname(os.path.abspath(__file__)); SRC = open(os.path.join(HERE, "../../screen_answer.pyw"), encoding="utf-8").read()
WANT = {"ClaudeWarm", "ClaudeSilent", "LIVE", "live_say", "live_writing", "GEMINI_OUT", "gemini_spent", "gemini_spare", "task_move",
        "app_note", "APP_NOTES", "STOOD", "stood", "stand_why", "StepFlow", "step_so_far"}
NET = {"up": True, "asked": 0}
ns = dict(json=json, os=os, queue=queue, re=re, subprocess=subprocess, threading=threading, time=time, SLOW_NET={"down": False, "at": 0.0, "busy": False},
          limited=lambda: False, plan_limit=lambda t: "hit your limit" in str(t), memory_free=lambda: 9.0, log_error=lambda w: None,
          note_error=lambda w, t: NOTED.append(t))
NOTED = []


def net_test():
    NET["asked"] += 1; ns["SLOW_NET"].update(down=not NET["up"], at=time.time())


ns["slow_net_test"] = net_test
for node in ast.parse(SRC).body:
    name = getattr(node, "name", "") or (getattr(node.targets[0], "id", "") if isinstance(node, ast.Assign) else "")
    if name in WANT:
        exec(compile(ast.Module([node], []), "ace", "exec"), ns)
Warm, Silent, LIVE = ns["ClaudeWarm"], ns["ClaudeSilent"], ns["LIVE"]
Warm.QUIET = {k: v / 10 for k, v in Warm.QUIET.items()}; Warm.PATIENCE = 6.0
MEMORY = {"free": 9.0}; ns["memory_free"] = lambda: MEMORY["free"]
FAKE = tempfile.mkdtemp() + "/fake.py"
open(FAKE, "w").write(r'''
import json, sys, time
mode = sys.argv[1]
def out(x): print(json.dumps(x), flush=True)
def ev(**e): out({"type": "stream_event", "event": e})
def answer(text, pause=0.0, size=40):
    ev(type="message_start")
    for i in range(0, len(text), size):
        ev(type="content_block_delta", delta={"type": "text_delta", "text": text[i:i + size]}); time.sleep(pause)
    ev(type="message_stop")
if mode == "deaf": time.sleep(60)
sys.stdin.read()
if mode == "mute": sys.exit(1)
if mode == "crawl": time.sleep(5); out({"type": "system", "subtype": "init"}); time.sleep(1); answer('{"action":"click","note":"slow PC","who":"crawl"}')
if mode == "slow": time.sleep(2.2); out({"type": "system", "subtype": "init"}); answer('{"action":"click","note":"n","who":"slow"}')
if mode == "old": print("Here is the answer: hello"); sys.exit()
out({"type": "system", "subtype": "init"})
if mode == "good": answer('{"action":"click","note":"I am clicking","who":"%s"}' % sys.argv[2])
if mode == "late": time.sleep(1.8); answer('{"action":"click","note":"late one","who":"late"}')
if mode == "hang": time.sleep(60)
if mode == "busy":
    for i in range(1, 11): out({"type": "system", "subtype": "api_retry", "attempt": i, "error_status": 529, "error": "overloaded"}); time.sleep(0.05 * i)
    out({"type": "result", "is_error": True, "result": "API Error: 529 overloaded"})
if mode == "offline":
    for i in range(1, 40): out({"type": "system", "subtype": "api_retry", "attempt": i, "error_status": None, "error": "unknown"}); time.sleep(0.2)
if mode == "long": answer('{"action":"type","note":"I am building the \\"lava\\" part","text":"' + "x" * 9000 + '"}', 0.03, 60)
if mode == "halfway":
    ev(type="message_start"); ev(type="content_block_delta", delta={"type": "text_delta", "text": '{"action":"cl'}); time.sleep(60)
if mode == "login": out({"type": "result", "is_error": True, "result": "Not logged in. Please run /login"})
if mode == "limit": out({"type": "result", "is_error": True, "result": "You have hit your limit"})
if mode == "again":
    ev(type="message_start"); ev(type="content_block_delta", delta={"type": "text_delta", "text": '{"action":"half'})
    out({"type": "system", "subtype": "api_retry", "attempt": 1, "error_status": 529, "error": "overloaded"}); answer('{"action":"wait","note":"whole"}')
''')
bad = []


def check(what, ok, more=""):
    print(("ok   " if ok else "BAD  ") + what, "" if ok else more)
    if not ok: bad.append(what)


def race(*modes, model="sonnet", during=None):
    """Each process that is started plays the next of these; the last one is played again and again."""
    one, asked, procs, said = Warm(0), [], [], []

    def spawn(which):
        mode = modes[min(len(asked), len(modes) - 1)]; asked.append(which)
        mode = mode[which] if isinstance(mode, dict) else mode
        p = subprocess.Popen([sys.executable, FAKE, mode, which], stdin=subprocess.PIPE, stdout=subprocess.PIPE, text=True); procs.append(p)
        return p
    one.spawn = spawn; one.refill = lambda m: None; stop = threading.Event()

    def listen():
        while not stop.wait(0.01):
            if LIVE["text"] and (not said or said[-1] != LIVE["text"]): said.append(LIVE["text"])
    threading.Thread(target=listen, daemon=True).start()
    if during: threading.Thread(target=during, args=(one,), daemon=True).start()
    t = time.time(); report = error = None
    try: report = one.race("the question\n", model)
    except Silent as e: error = str(e)
    took = time.time() - t; stop.set(); time.sleep(0.15)
    left = sum(p.poll() is None for p in procs)
    check("   nothing is left running " + str(modes), left == 0 and LIVE["text"] == "", (left, LIVE))
    return report, error, asked, took, said


r, e, asked, took, said = race("good")
check("an answer is taken at once", json.loads(r["result"])["action"] == "click" and asked == ["sonnet"] and took < 1.2, (r, took))
r, e, asked, took, said = race("hang", "good")
check("a silent one: another is asked after its twelve seconds", r and asked == ["sonnet", "sonnet"] and 1.1 < took < 2.4, (r, asked, took))
check("and the chat says so", any("asked again" in x for x in said), said)
r, e, asked, took, said = race("deaf", "good")
check("one that does not even start", r and asked == ["sonnet", "sonnet"] and took < 2.6, (r, asked, took))
r, e, asked, took, said = race("late", "hang")
check("the first one still counts when it answers late", r and "late" in r["result"] and asked == ["sonnet", "sonnet"], (r, asked))
r, e, asked, took, said = race("busy", "good")
check("overloaded: another model at once", r and asked == ["sonnet", "opus"] and took < 1.2, (r, asked, took))
check("and the chat says which", any("busy, so I'm asking Opus" in x for x in said), said)
r, e, asked, took, said = race({"sonnet": "busy", "opus": "busy", "haiku": "good"})
r, e, asked, took, said = race({"sonnet": "busy"}, {"opus": "busy", "haiku": "good"}, {"haiku": "good", "opus": "busy"})
check("two models overloaded: the third", r and asked == ["sonnet", "opus", "haiku"], (r, asked, took))
r, e, asked, took, said = race("busy", model="opus")
check("all overloaded: it gives up in the end and says why", e and "overloaded" in e and 5 < took < 14, (e, took, asked))
r, e, asked, took, said = race("hang")
check("nobody answers: it gives up in the end", e and "timed out" in e and 5 < took < 14, (e, took, asked))
r, e, asked, took, said = race("long")
check("one that writes for long is let finish", r and len(r["result"]) > 9000 and asked == ["sonnet"], (e, asked, took))
check("and the chat shows what and how much", any(re.match(r'I am building the "lava" part\. [\d,]+ letters written so far', x) for x in said), said[-3:])
r, e, asked, took, said = race("halfway", "good")
check("one that stops half way", r and "click" in r["result"] and asked == ["sonnet", "sonnet"] and took < 4, (r, asked, took))
r, e, asked, took, said = race("again")
check("one that starts over: only the whole answer counts", r and json.loads(r["result"])["note"] == "whole", r)
r, e, asked, took, said = race("login")
check("not signed in: said at once", e and "/login" in e and asked == ["sonnet"] and took < 1.5, (e, asked, took))
r, e, asked, took, said = race("limit")
check("the plan has run out", r and r.get("limit") and asked == ["sonnet"], r)
r, e, asked, took, said = race("old")
check("an old Claude Code: the other way is taken", r is None and e is None, (r, e))


r, e, asked, took, said = race("mute")
check("one that ends without a word, twice: the other way is taken at once", r is None and e is None and len(asked) == 2 and took < 1.5, (r, e, asked, took))
r, e, asked, took, said = race("mute", "good")
check("one that only broke off once: the next one answers", r and "click" in r["result"] and len(asked) == 2, (r, e, asked))
r, e, asked, took, said = race("crawl", "hang")
check("a slow PC: the first one is left to finish", r and "crawl" in r["result"] and took < 9, (r, e, asked, took))
MEMORY["free"] = 0.8
r, e, asked, took, said = race("slow", "hang")  # (it needs 2.2 to start: the usual limit is 1.5)
MEMORY["free"] = 9.0
check("short of memory: one at a time, and it gets the time it needs", r and "slow" in r["result"] and len(asked) == 1, (r, e, asked, took))


def stop_soon(one): time.sleep(0.6); one.halt = lambda: True


r, e, asked, took, said = race("hang", during=stop_soon)
check("Stop ends it at once", r and r.get("halted") and took < 1.0, (r, took))
NET["up"] = False


def back_soon(one): time.sleep(5.5); NET["up"] = True


r, e, asked, took, said = race("offline", "good", during=back_soon)
check("the internet is down: it waits, then goes on by itself", r and "click" in r["result"] and len(asked) == 2 and took > 5, (r, e, asked, took))
check("and the chat says so", any("internet is down" in x for x in said), said)

# --- which AI steps in, and what is said when none can
class Gone(Exception):
    def __init__(self, code, message): self.code, self.message = code, message


calls = []
def spent(**k): calls.append(1); raise Gone(429, "Your project has exceeded its monthly spending cap.")
ns.update(provider="auto", api_key="made-up", auto_stop=threading.Event(), find_claude=lambda: "claude", add_usage=lambda w: None, TASK_PROMPT="", CLAUDE_TASK_TAIL="",
          MODEL="m", picture_type=lambda p: "image/png", errors=types.SimpleNamespace(APIError=Gone), count_gemini=lambda r: None,
          types=types.SimpleNamespace(Part=types.SimpleNamespace(from_bytes=lambda **k: None)))
client = types.SimpleNamespace(models=types.SimpleNamespace(generate_content=spent))
def silent(ask, png): raise Silent("529 overloaded")
def step(client):
    try: return ns["task_move"](client, None, b"", "Job: x")
    except Exception as e: return f"{type(e).__name__}: {e}"
ns["claude_step_look"] = silent; ns["claude_warm_ok"] = lambda: True; ns["claude_step"] = types.SimpleNamespace(missed=0)
told = step(client); check("Claude is silent and Gemini has no money: Claude's reason is given", "529 overloaded" in told and "spending" not in told and len(calls) == 1, told)
told = step(client); check("and Gemini is not even asked the next time", "529 overloaded" in told and len(calls) == 1, (told, calls))
ns["provider"] = "gemini"; told = step(client); check("somebody who chose Gemini is told about Gemini", told.startswith("Gone") and len(calls) == 2, (told, calls)); ns["provider"] = "auto"
asks = []
def broken(ask, png): asks.append(ask); return '{"action":"type","text":"cut off' if len(asks) == 1 else '{"action":"wait","note":"n"}'
ns["claude_step_look"] = broken
told = step(None); check("an answer cut off: asked once more for a smaller step", told[0]["action"] == "wait" and "smaller step" in asks[1], (told, asks))
check("Roblox Studio is known, other windows add nothing", "Ctrl+9" in ns["app_note"]("the user's real screen. The window in front is: Place1 - Roblox Studio") and ns["app_note"]("Notepad") == "")
print("all good" if not bad else f"{len(bad)} BAD: {bad}")
