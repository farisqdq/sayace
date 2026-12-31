
import os, time, threading, json, re
ns = {"__name__": "sa"}; exec(compile(open(os.environ.get("APP", r"Z:\home\user\sayace\screen_answer.pyw"), encoding="utf-8").read(), "screen_answer", "exec"), ns)
for n in ("extension_server", "launcher_watch"): ns[n] = lambda *a: None
ns["wake_watch"] = lambda *a: None
ok = []
def check(name, good, extra=""): ok.append(bool(good)); print(("PASS " if good else "FAIL ") + name, extra if not good else "", flush=True)
def steady(box):
    import sys, traceback
    main = threading.main_thread().ident; last = [time.time()]
    def beat(): last[0] = time.time(); box.root.after(50, beat)
    e = time.time() + 40
    while time.time() < e:
        try: box.root.after(0, beat); break
        except RuntimeError: time.sleep(.5)
    def watch():
        told = 0
        while True:
            time.sleep(.1)
            if time.time() - last[0] > .7 and time.time() - told > 3: told = time.time(); print("   window busy:", "".join(traceback.format_stack(sys._current_frames()[main])[-4:]), flush=True)
    threading.Thread(target=watch, daemon=True).start()


whole = []; MOVE = {"wait": .4, "started": 0}; jobs = []; asks = []; ANS = {"boom": False}
def fake_move(client, config, png, ask):
    MOVE["started"] += 1; end = time.time() + MOVE["wait"]
    while time.time() < end: time.sleep(.02)
    job = re.search(r"Job: (.*)", ask)[1]; jobs.append(job); whole.append(ask); return {"action": "done", "note": "Did " + job}, "claude"
ns["task_move"] = fake_move
class Talk:
    ready = []
    def ask(s, message, model, timeout, on=None):
        t = json.loads(message)["message"]["content"][0]["text"].split("The user says: ")[1]; asks.append(t); time.sleep(.3)
        if ANS["boom"]: raise SystemError("boom")
        return {"result": "JOB" if "job please" in t else "Answer to " + t}
    def rest(s): pass
ns["claude_talk"] = Talk(); ns["claude_warm_ok"] = lambda: True; ns["find_claude"] = lambda: "claude"; ns["short_text"] = lambda *a, **k: ""; ns["connect_browser"] = lambda: (_ for _ in ()).throw(RuntimeError()); ns["chat_name"] = lambda *a: None
ns["capture_png"] = lambda *a, **k: (ns["blank_png"](), None)
ns["claude_talk_ready"] = lambda *a: None
class Dev:
    real = True
    def __init__(s, *a): pass
    def __getattr__(s, n): return lambda *a, **k: None
    def rect(s): return (0, 0, 1000, 700)
    def elements(s): return []
    def where(s): return "Desktop"
ns["ScreenDevice"] = Dev; ns["let_go"] = lambda b: None

spoke = []; ns["speak"] = lambda t, rest=False: spoke.append(t)
ns["capture_png"] = lambda *a, **k: (ns["blank_png"](), None); ns["big_ear_warm"] = lambda *a: None
ns["get_ready"] = lambda *a: None; ns["buzz"] = lambda *a, **k: None
for f in (ns["DATA_DIR"] / "recipes.bin", ns["DATA_DIR"] / "lessons.bin", ns["DATA_DIR"] / "facts.bin"):
    try: f.unlink()
    except OSError: pass
MOVE["wait"] = 19
ns["internet_up"] = lambda: True
def drive():
    try:
        time.sleep(1.5); box = ns["box_ref"][0]; root = box.root; o = ns["options"]; o.update(voice_reply=False, calls=True, wake=False, safe=False, follow_up=False, quiet_until=0, my_voice=False, local_model="", job_ears=False, ask=True, **{"yield": False}); busy = ns["busy"]
        def ui(f):
            done = threading.Event(); out = []
            root.after(0, lambda: (out.append(f()), done.set())); done.wait(15); return out[0] if out else None
        def wait(f, sec=12):
            e = time.time() + sec
            while time.time() < e and not f(): time.sleep(.05)
            return f()
        def typed(t):
            def go(): box.open_chat(); box.chat_entry.delete(0, "end"); box.chat_entry.insert(0, t); box.chat_send()
            ui(go)
        chat = lambda: ui(lambda: box.chat_text.get("1.0", "end"))
        replies = lambda: [i.get("text") for i in box.chat_log if i["kind"] == "reply"]
        last = lambda: (replies() or [""])[-1]
        idle = lambda: not busy.is_set() and not ns["auto_running"]
        ui(box.new_chat)
        o["voice_reply"] = True
        # a spoken job that is slow
        ui(lambda: box.heard("open the slow one"))
        check("job started", wait(lambda: ns["auto_running"], 8))
        check("no seconds in the first 4 s", not wait(lambda: " s\n" in chat() or ", 3 s" in chat(), 4), chat())
        check("seconds shown after 5 s", wait(lambda: "Working out what to do next, 6 s" in chat(), 5), chat())
        check("it counts up", wait(lambda: "Working out what to do next, 8 s" in chat(), 4), chat())
        check("no reason before it is well past", "is slow" not in chat())
        check("reason once well past", wait(lambda: "Claude is slow right now" in chat(), 10), chat())
        check("Still on it said once", wait(lambda: spoke.count("Still on it.") == 1, 3), spoke)
        check("counter goes with the answer", wait(lambda: idle() and "Claude is slow" not in chat() and ", 1" not in chat(), 8), chat())
        check("still only once", spoke.count("Still on it.") == 1, spoke)
        o["voice_reply"] = False; spoke.clear()
        # stopped while counting
        MOVE["wait"] = 12; typed("open the second one")
        check("counting", wait(lambda: "what to do next, 6 s" in chat(), 12), chat())
        ui(box.stop_task)
        check("counter gone at once on Stop", wait(lambda: "what to do next, " not in chat(), 1), chat())
        wait(idle, 14)
        # a question from the job is not slowness
        def asking(client, config, png, ask):
            if "answered:" in ask: return {"action": "done", "note": "Done it."}, "claude"
            return {"action": "ask", "text": "Which customer is it for?", "note": "x"}, "claude"
        ns["task_move"] = asking
        typed("open the third one"); wait(lambda: box.chat_waiting == "ask", 8); time.sleep(7)
        check("no counter while it waits for the user", ", 6 s" not in chat() and not (getattr(box, "slow", None)), chat())
        typed("Smith"); check("finishes", wait(idle, 10))
        def allowing(client, config, png, ask):
            if "who allowed" in ask or "approved" in ask: return {"action": "done", "note": "Done it."}, "claude"
            return {"action": "click", "note": "I'm deleting the file", "point": [500, 500], "risky": True}, "claude"
        ns["task_move"] = allowing
        typed("delete the thing"); wait(lambda: box.chat_waiting == "confirm", 8); time.sleep(7)
        check("no counter at an Allow button", not getattr(box, "slow", None) and ", 6 s" not in chat(), chat())
        ui(lambda: box.answer_task(False)); wait(idle, 8)
    except Exception:
        import traceback; check("ran through", False, traceback.format_exc())
    print("%d/%d END" % (sum(ok), len(ok)), flush=True); os._exit(0)
Box = ns["AnswerBox"]; ns["box_ref"] = []; orig = Box.__init__
def init(self, *a, **k): orig(self, *a, **k); ns["box_ref"].append(self)
Box.__init__ = init
threading.Thread(target=drive, daemon=True).start(); ns["main"]()
