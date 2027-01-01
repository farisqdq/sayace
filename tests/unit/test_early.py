"""A job's step is started while Claude is still writing the rest of it. Real processes stand in for Claude Code; the seconds are a
tenth of the real ones. Run: python3 test_early.py"""
import ast, json, os, queue, re, subprocess, sys, tempfile, threading, time
HERE = os.path.dirname(os.path.abspath(__file__)); SRC = open(os.path.join(HERE, "../../screen_answer.pyw"), encoding="utf-8").read()
WANT = {"ClaudeWarm", "ClaudeSilent", "LIVE", "live_say", "live_writing", "step_so_far", "StepFlow", "claude_step_look"}
logged, task_notes = [], []
ns = dict(json=json, os=os, queue=queue, re=re, subprocess=subprocess, threading=threading, time=time, SLOW_NET={"down": False, "at": 0.0, "busy": False},
          limited=lambda: False, plan_limit=lambda t: "hit your limit" in str(t), memory_free=lambda: 9.0, log_error=logged.append, slow_net_test=lambda: ns["SLOW_NET"].update(at=time.time()),
          auto_stop=threading.Event(), task_notes=task_notes, claude_warm_ok=lambda: True, options={"claude_model": "sonnet"}, picture_type=lambda p: "image/png")
import base64; ns["base64"] = base64
for node in ast.parse(SRC).body:
    name = getattr(node, "name", "") or (getattr(node.targets[0], "id", "") if isinstance(node, ast.Assign) else "")
    if name in WANT: exec(compile(ast.Module([node], []), "ace", "exec"), ns)
Warm, Silent, LIVE, Flow, so_far = ns["ClaudeWarm"], ns["ClaudeSilent"], ns["LIVE"], ns["StepFlow"], ns["step_so_far"]
Warm.QUIET = {k: v / 10 for k, v in Warm.QUIET.items()}; Warm.PATIENCE = 6.0
bad = []


def check(what, ok, more=""):
    print(("ok   " if ok else "BAD  ") + what, "" if ok else more)
    if not ok: bad.append(what)


# ----- reading a step that is not finished
def extra(n, text): return {"action": "type", "text": text, "target": n, "point": None, "note": f"I'm typing field {n}."}


MOVE = {"action": "type", "note": "I'm filling in \"the\" form, {really}.", "text": "a, b] } \\ \" \u00e9", "content": "", "risky": False, "target": 120, "point": [12.5, 300],
        "plan": ["one", "two"], "plan_done": 1, "remember": "The code is [4,5], {x}.", "more": [extra(2, "Re]ed"), extra(3, "12 \"Oak\" Lane, }"), extra(13, "")]}
for how, whole in (("one line", json.dumps(MOVE)), ("spread out", json.dumps(MOVE, indent=2)), ("in a fence, with words before it", "Here it is:\n```json\n" + json.dumps(MOVE) + "\n```\nDone {ok}"), ("unescaped letters", json.dumps(MOVE, ensure_ascii=False))):
    rest = {k: v for k, v in MOVE.items() if k != "more"}; wrong = []; order = []
    for cut in range(len(whole) + 1):
        fields, extras, far = so_far(whole[:cut])
        if any(k not in rest or rest[k] != v for k, v in fields.items()) or extras != MOVE["more"][:len(extras)]: wrong.append((cut, fields, extras))
        order.append((len(fields), len(extras), far))
    check(f"cut off anywhere, only what is finished is read ({how})", not wrong and order == sorted(order), wrong[:2])
    check(f"and in the end all of it ({how})", so_far(whole) == (rest, MOVE["more"], 2), so_far(whole))
check("a number may still grow", so_far('{"action":"click","target":1') == ({"action": "click"}, [], 0) and so_far('{"target":1,')[0] == {"target": 1})
check("no further actions", so_far('{"action":"done","more":[]}') == ({"action": "done"}, [], 2) and so_far('{"action":"done","more":[')[2] == 1)
check("nothing, or not a step at all", so_far("") == ({}, [], 0) and so_far("No idea what to do.") == ({}, [], 0) and so_far("{")[0] == {} and so_far("{}") == ({}, [], 2) and so_far("{oops") == ({}, [], 0))
check("more that is no list", so_far('{"action":"click","more":"none","x":1}') == ({"action": "click", "more": "none", "x": 1}, [], 2))
began = time.time(); long = json.dumps({**MOVE, "text": "x" * 12000})
for cut in range(0, len(long), 6): so_far(long[:cut])
check("quick enough to do at every word of a long one", time.time() - began < 1.5, time.time() - began)

# ----- a Claude that writes slowly
FAKE = tempfile.mkdtemp() + "/fake.py"
open(FAKE, "w").write(r'''
import json, sys, time
mode, text = sys.argv[1], open(sys.argv[0] + ".txt", encoding="utf-8").read()
def out(x): print(json.dumps(x), flush=True)
def ev(**e): out({"type": "stream_event", "event": e})
def write(text, pause=0.02, size=12):
    for i in range(0, len(text), size): ev(type="content_block_delta", delta={"type": "text_delta", "text": text[i:i + size]}); time.sleep(pause)
sys.stdin.read(); out({"type": "system", "subtype": "init"}); ev(type="message_start")
half = text.index('"target": 3') if '"target": 3' in text else len(text)
if mode == "good": write(text); ev(type="message_stop"); time.sleep(30)
if mode == "dies": write(text[:half]); sys.exit(1)
if mode == "hangs": write(text[:half]); time.sleep(60)
if mode == "over": write(text[:half]); ev(type="message_start"); write(text); ev(type="message_stop")
if mode == "error": write(text[:half]); out({"type": "result", "is_error": True, "result": "API Error: 500"}); time.sleep(30)
if mode == "dull": time.sleep(60)
''')


def flow(*modes, text=json.dumps(MOVE), may=lambda first: True):
    open(FAKE + ".txt", "w", encoding="utf-8").write(text); one, procs = Warm(0), []

    def spawn(which):
        p = subprocess.Popen([sys.executable, FAKE, modes[min(len(procs), len(modes) - 1)]], stdin=subprocess.PIPE, stdout=subprocess.PIPE, text=True); procs.append(p)
        return p
    one.spawn, one.refill, one.halt = spawn, lambda m: None, ns["auto_stop"].is_set
    made = Flow(one, "the question\n", "sonnet"); made.procs = procs; made.at = time.time(); made.going = made.start(may); made.took = time.time() - made.at
    return made


def gone(f): time.sleep(0.1); return not [p for p in f.procs if p.poll() is None] and LIVE["text"] == ""


f = flow("good"); first = f.took
check("the first action is there long before the rest", f.going and first < 0.5 and {k: f.move[k] for k in Flow.NEEDED} == {k: MOVE[k] for k in Flow.NEEDED} and "remember" not in f.move, (first, f.move))
got, at = [], []
for one in f.extras(): got.append(one); at.append(time.time() - f.at)
check("the further ones come one by one, as they are written", got == MOVE["more"] and at[0] < at[1] - 0.05 < at[2] - 0.1 and first < at[0] - 0.1, (first, at))
check("and it says how long was waited in all", abs(f.waited - (at[2] - first)) < 0.1, (f.waited, first, at))
rest = f.rest(); check("what came with it: the plan and what to remember", rest["remember"] == MOVE["remember"] and rest["plan"] == ["one", "two"] and rest["plan_done"] == 1, rest)
check("nothing is left running", gone(f))
f = flow("good"); rest = f.rest(); took = time.time() - f.at
check("without the further ones: only what to remember is waited for", rest["remember"] == MOVE["remember"] and took < at[0] + 0.1 and gone(f) and list(f.extras()) == [], (took, at, rest))
late = {k: MOVE[k] for k in ("action", "note", "text", "content", "risky", "target", "point")}; late.update(more=MOVE["more"], plan=MOVE["plan"], plan_done=1, remember=MOVE["remember"])
f = flow("good", text=json.dumps(late)); rest = f.rest(); check("what to remember, written after the further ones: it is waited for", rest.get("remember") == MOVE["remember"] and rest.get("plan") == ["one", "two"] and gone(f), rest)
f = flow("good"); rest = f.rest(False); check("with no time to wait: what is there", rest["action"] == "type" and time.time() - f.at < first + 0.2 and gone(f), rest)
f = flow("good"); time.sleep(1.2); began = time.time(); got = list(f.extras())
check("what was written meanwhile is there at once", got == MOVE["more"] and time.time() - began < 0.3, (time.time() - began, got)); f.close(); check("   and nothing is left running", gone(f))
f = flow("good"); f.close(); check("it can be dropped at once", gone(f) and not f.read() and f.rest()["action"] == "type")
seen = []
f = flow("good", may=lambda first: seen.append(first) or False)
check("one that may not start yet is read whole, and asked about once", not f.going and len(seen) == 1 and json.loads(f.report["result"]) == MOVE and not f.report.get("cut") and gone(f), (seen, f.report))

# ----- it breaks off after something has been done of it
for mode in ("dies", "hangs", "over", "error"):
    f = flow(mode, "good"); got = list(f.extras()); took = time.time() - f.at; rest = f.rest()
    check(f"{mode} half way: what was written is used, and no other Claude is asked in its place", f.going and got == MOVE["more"][:1] and len(f.procs) == 1 and rest["remember"] and took < 4.5 and gone(f), (got, len(f.procs), took))
f = flow("dull", "good"); check("one that says nothing: another is asked, as ever, and that one is started early", f.going and len(f.procs) == 2 and list(f.extras()) == MOVE["more"], len(f.procs)); f.close(); check("   and nothing is left running", gone(f))

# ----- stopped, and told something
f = flow("hangs"); next(f.extras()); threading.Timer(0.3, ns["auto_stop"].set).start(); began = time.time(); got = list(f.extras())[1:]
check("Stop ends the wait at once", got == [] and time.time() - began < 0.7, time.time() - began); f.rest(); check("   and nothing is left running", gone(f)); ns["auto_stop"].clear()
f = flow("good"); more = f.extras(); next(more); task_notes.append("no, the other form"); check("something the user said: no further action is taken", next(more, None) is None); task_notes.clear(); f.close()

# ----- through the door the job uses
step = Warm(0); ns["claude_step"] = step
step.spawn = lambda which: subprocess.Popen([sys.executable, FAKE, "good"], stdin=subprocess.PIPE, stdout=subprocess.PIPE, text=True); step.refill = lambda m: None; step.halt = lambda: False
open(FAKE + ".txt", "w").write(json.dumps(MOVE)); look = ns["claude_step_look"]
check("no job has said that it may start early: the whole answer, as before", isinstance(look("q", b"x"), str) and json.loads(look("q", b"x")) == MOVE)
threading.current_thread().may_start = lambda first: True; f = look("q", b"x")
check("a job that lets it start gets the step while it is being written", isinstance(f, Flow) and f.move["flow"] is f and f.move["action"] == "type"); f.close()
threading.current_thread().may_start = lambda first: 1 / 0; logged.clear(); f = look("q", b"x")
check("trouble in deciding is no reason to start", f == "" and logged, (f, logged))
check("the log is clean otherwise", len(logged) == 1, logged)
print(f"{len(bad)} bad"); sys.exit(bool(bad))
