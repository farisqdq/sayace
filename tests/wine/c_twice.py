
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
def drive():
    try:
        time.sleep(1.5); box = ns["box_ref"][0]; root = box.root; steady(box); o = ns["options"]; o.update(voice_reply=False, calls=True, wake=False, safe=False, follow_up=False, quiet_until=0, my_voice=False, local_model=""); busy = ns["busy"]
        def ui(f): done = threading.Event(); root.after(0, lambda: (f(), done.set())); done.wait(15)
        def wait(f, sec=12):
            e = time.time() + sec
            while time.time() < e and not f(): time.sleep(.01)
            return f()
        def typed(t):
            def go(): box.open_chat(); box.chat_entry.delete(0, "end"); box.chat_entry.insert(0, t); box.chat_send()
            ui(go)
        said = lambda t: any(i.get("text") == t for i in box.chat_log)
        idle = lambda: not busy.is_set() and not ns["auto_running"]
        for k in range(4): typed("what is number %d" % k); good = wait(lambda: said("Answer to what is number %d" % k), 6); check("typed question %d answered" % (k + 1), good)
        for k in range(4): typed("open thing %d" % k); good = wait(lambda: "open thing %d" % k in jobs, 8); check("typed job %d done" % (k + 1), good, (jobs, box.chat_log[-2:], busy.is_set(), ns["auto_running"])); wait(lambda: not busy.is_set(), 5)
        wait(idle, 5)
        # typed at every moment around the end of the one before
        for k, late in enumerate((0, .1, .2, .3, .38, .4, .41, .43, .46, .5)):
            n = MOVE["started"]; typed("open first %d" % k); wait(lambda: MOVE["started"] > n, 8); time.sleep(late); typed("open second %d" % k)
            good = wait(lambda: any("second %d" % k in a for a in whole), 9); 
            if not good: check("typed %.2f s into the last step" % late, False, jobs[-3:])
            wait(idle, 6); time.sleep(.15); wait(idle, 6)
        check("the next one, typed at any moment around the end of the last, is done", all(any("second %d" % k in a for a in whole) for k in range(10)), [k for k in range(10) if not any("second %d" % k in a for a in whole)])
        MOVE["wait"] = 2; typed("open slow one"); time.sleep(1.6); ui(box.stop_task); t = time.time(); typed("open after stop"); MOVE["wait"] = .3; check("after Stop the next one starts by itself", wait(lambda: "open after stop" in jobs, 9), jobs[-3:]); print("   %.1fs after Stop" % (time.time() - t), flush=True); wait(idle, 5)
        # an answer or a file is being made
        busy.set(); typed("open while busy"); time.sleep(.5); early = "open while busy" in jobs; busy.clear(); check("typed while an answer is being written: done right after", not early and wait(lambda: "open while busy" in jobs, 8), jobs[-2:]); wait(idle, 5)
        busy.set(); ui(lambda: box.heard("open spoken while busy")); time.sleep(.3); busy.clear(); check("said while busy: done right after", wait(lambda: any("spoken while busy" in j for j in jobs), 9), jobs[-2:]); wait(idle, 5)
        for k in range(3): ui(lambda: box.heard("open spoken %d" % k)); good = wait(lambda: any("spoken %d" % k in j for j in jobs), 9); check("said out loud, %d in a row" % (k + 1), good, jobs[-2:]); wait(idle, 5)
        # the answer hotkey
        shots = []
        def ask_any(png): shots.append(1); time.sleep(.3); box.waiting = False; time.sleep(1); busy.clear()
        ns["ask_any"] = ask_any; ns["provider"] = "claude"
        ui(box.start_ask); wait(lambda: len(shots) == 1, 5); time.sleep(.6); ui(box.start_ask); check("the hotkey pressed again as the answer ends", wait(lambda: len(shots) == 2, 6), shots); wait(idle, 5); time.sleep(.3); ui(box.start_ask); check("and a third time", wait(lambda: len(shots) == 3, 6), shots); wait(lambda: not busy.is_set(), 5); box.waiting = False
        real_end = box.end_call
        def ended(why=""): import traceback; print("   ENDED", why, "".join(traceback.format_stack()[-4:-1])[-700:], flush=True); return real_end(why)
        box.end_call = ended
        ui(lambda: box.start_call()); call = ns["CALL"]["id"]; box.spoken = []
        for k in range(3): ui(lambda: box.call_said(call, "who is person %d" % k)); check("in a call, question %d" % (k + 1), wait(lambda: said("Answer to who is person %d" % k), 6))
        ANS["boom"] = True; ns["short_text"] = lambda *a, **k: 1 / 0; ui(lambda: box.call_said(call, "who is broken")); wait(lambda: jobs and "who is broken" in jobs[-1], 9); wait(idle, 5); ANS["boom"] = False
        ui(lambda: box.call_said(call, "who is next")); check("a quick answer that failed does not block the one after it", wait(lambda: said("Answer to who is next"), 6), (asks[-4:], jobs[-2:], box.call_thinking, box.next_up, busy.is_set(), ns["auto_running"], ns["user_talking"](), box.call_queue, ns["CALL"]["on"], ns["task_notes"], box.chat_waiting))
    except Exception:
        import traceback; check("ran through", False, traceback.format_exc())
    print("%d/%d END" % (sum(ok), len(ok)), flush=True); os._exit(0)
Box = ns["AnswerBox"]; ns["box_ref"] = []; orig = Box.__init__
def init(self, *a, **k): orig(self, *a, **k); ns["box_ref"].append(self)
Box.__init__ = init
threading.Thread(target=drive, daemon=True).start(); ns["main"]()
