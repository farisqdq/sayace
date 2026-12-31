
import os, time, threading, json, re
ns = {"__name__": "sa"}; exec(compile(open(os.environ.get("APP", r"Z:\home\user\sayace\screen_answer.pyw"), encoding="utf-8").read(), "screen_answer", "exec"), ns)
for n in ("extension_server", "launcher_watch"): ns[n] = lambda *a: None
ns["wake_watch"] = lambda *a: None
ns["wake_loop"] = lambda *a, **k: None; ns["get_speech"] = lambda: None; ns["internet_up"] = lambda: True; ns["tv_hush"] = lambda *a: None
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


FAIL = {"move": None}; whole = []; MOVE = {"ask_at": 0, "wait": .4, "started": 0}; jobs = []; asks = []; ANS = {"boom": False}
def fake_move(client, config, png, ask):
    MOVE["started"] += 1; end = time.time() + MOVE["wait"]
    while time.time() < end: time.sleep(.02)
    job = re.search(r"Job: (.*)", ask)[1]; jobs.append(job); whole.append(ask)
    if FAIL["move"]: raise FAIL["move"]
    if "question" in job and "The user answered" not in ask and MOVE["started"] == MOVE["ask_at"]: return {"action": "ask", "note": "Which file do you mean?", "text": "Which file do you mean?"}, "claude"
    return {"action": "done", "note": "Did " + job}, "claude"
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
        def ui(f):
            done = threading.Event(); out = []
            def go():
                try: out.append(f())
                finally: done.set()
            root.after(0, go); done.wait(15); return out[0] if out else None
        def wait(f, sec=12):
            e = time.time() + sec
            while time.time() < e and not f(): time.sleep(.01)
            return f()
        def typed(t):
            def go(): box.open_chat(); box.chat_entry.delete(0, "end"); box.chat_entry.insert(0, t); box.chat_send()
            ui(go)
        from PIL import ImageGrab
        SHOTS = "Z:\\tmp\\"
        CALL, EAR, C = ns["CALL"], ns["EAR"], ns["STATE_COLOURS"]
        EAR["running"] = True
        class Voice:
            def poll(s): return None
            def kill(s): pass
        def pill(): return ui(lambda: (box.grip.cget("text") if box.grip.winfo_manager() else "", box.grip.cget("fg")))
        def label(): return ui(lambda: (box.hud_state.cget("text"), box.hud_state.cget("fg")) if box.hud else None)
        def callw(): return ui(lambda: (box.call_state.cget("text"), box.call_state.cget("fg")) if box.call_panel else None)
        def side(): return ui(lambda: (box.side_state.cget("text"), box.side_state.cget("fg")))
        def shot(name):
            if name.startswith(("not_", "talk_key", "needs_you_real")): ui(box.hide_chat); ui(lambda: root.deiconify())
            time.sleep(.8)
            def go():
                root.update()
                if box.call_panel:
                    p = box.call_panel; ImageGrab.grab((p.winfo_x(), p.winfo_y(), p.winfo_x() + p.winfo_width(), p.winfo_y() + p.winfo_height())).save(SHOTS + "call_%s.png" % name)
                w, h, x, y = box.shape
                ImageGrab.grab((max(0, x - 40), 0, x + w + 40, h + 6)).resize(((w + 80) * 3, (h + 6) * 3)).save(SHOTS + "shot_%s.png" % name)
            ui(go)
        def all3(word, name, prefix=None):
            "pill, small label, call window (made to exist together) and the chat bar all say the same word in the same colour"
            want = prefix or word
            def good():
                p, s = pill(), side()
                return p[0].startswith(want) and p[1] == C[word] and s == (word, C[word])
            t = time.time(); got = wait(good, 2); took = time.time() - t
            check(name + ": pill and chat bar, within a quarter second (%.2fs)" % took, got and took < .3, (pill(), side()))
        def make_label():
            def go():
                panel, box.call_panel = getattr(box, "call_panel", None), None
                box.voice_hud("You said: hello")
                box.call_panel = panel
            ui(go)
        ui(lambda: box.collapse()); ui(box.hide_chat); time.sleep(1)
        check("idle: nothing to say", pill()[0] == "" and side()[0] == "", (pill(), side()))
        shot("idle")
        ui(lambda: box.start_call()); time.sleep(.5)
        real_call = CALL["on"]; check("a real call opened", real_call and callw() is not None)
        make_label()
        def every(word, name, setup, undo, prefix=None):
            ui(setup); all3(word, name, prefix)
            time.sleep(.15)
            l, c = label(), callw()
            check(name + ": label says %s in its colour" % word, l == (word, C[word]), l)
            check(name + ": call window says %s in its colour" % word, c and c[0].startswith(word) and c[1] == C[word], c)
            shot(name); ui(undo); time.sleep(.3)
        every("Listening", "listening", lambda: None, lambda: None)
        every("Thinking", "thinking", lambda: setattr(box, "call_thinking", True), lambda: setattr(box, "call_thinking", False))
        every("Talking", "talking", lambda: ns.__setitem__("speaking", Voice()), lambda: ns.__setitem__("speaking", None))
        every("Working", "working", lambda: (ns.__setitem__("auto_running", True), setattr(box, "chat_run", {"kind": "run", "plan": [], "done": 0, "steps": ["Opening the folder"], "state": "working"})),
              lambda: (ns.__setitem__("auto_running", False), setattr(box, "chat_run", None)), "Working: Opening the folder")
        every("Needs you", "needs_you", lambda: setattr(box, "chat_waiting", "confirm"), lambda: setattr(box, "chat_waiting", None))
        every("Muted", "muted", lambda: box.call_press("mute"), lambda: box.call_press("unmute"))
        ui(lambda: CALL.__setitem__("parts", "open the")); ui(lambda: ns.__setitem__("speaking", Voice()))
        check("while Ace talks the status is Talking, never Listening", wait(lambda: callw()[0] == "Talking", 1), callw()); ui(lambda: (ns.__setitem__("speaking", None), CALL.__setitem__("parts", "")))
        check("Listening and Talking have different colours", C["Listening"] != C["Talking"])
        # a real question and a real job inside the call
        seen = []
        def watch():
            def tick():
                if box.call_panel: seen.append((box.call_state.cget("text"), box.grip.cget("text"), box.call_state.cget("fg"), box.grip.cget("fg")))
                root.after(20, tick)
            tick()
        ui(watch)
        cid = CALL["id"]; ui(lambda: box.call_said(cid, "who is person one")); wait(lambda: any(s[0] == "Thinking" for s in seen), 3)
        check("real question in a call shows Thinking", any(s[0] == "Thinking" and s[1] == "Thinking" for s in seen), seen[-3:])
        wait(lambda: callw()[0] == "Listening", 6); MOVE["wait"] = 1.5; seen.clear()
        MOVE["ask_at"] = MOVE["started"] + 1
        ui(lambda: box.call_said(cid, "open the question thing on my screen"))
        check("real job in a call shows Working", wait(lambda: callw()[0] == "Working", 8), callw())
        check("real job that asks shows Needs you", wait(lambda: callw()[0] == "Needs you", 8), callw())
        time.sleep(.2); check("needs you: pill matches", pill()[0] == "Needs you", pill()); shot("needs_you_real")
        typed("the first one"); wait(lambda: not ns["auto_running"], 10); time.sleep(.6)
        bad = [s for s in seen if s[0].split(",")[0] != s[1].split(":")[0] or s[2] != s[3]]
        check("pill and call window never disagreed (%d looks)" % len(seen), len(seen) > 20 and not bad, bad[:5])
        ui(box.end_call); MOVE["ask_at"] = 0; time.sleep(5)
        # no call: a typed job, with the chat closed and then open
        MOVE["wait"] = 6; typed("open slow thing"); check("typed job: chat bar says Working", wait(lambda: side()[0] == "Working", 5), side())
        check("typed job: the running block says Working", wait(lambda: "Co-work  \u00b7  Working" in ui(lambda: box.chat_text.get("1.0", "end")), 2), ui(lambda: box.chat_text.get("1.0", "end"))[-200:])
        ui(box.hide_chat); check("chat closed: the pill says Working", wait(lambda: pill()[0].startswith("Working"), 2), pill()); shot("working_job")
        wait(lambda: not ns["auto_running"], 10); check("after the job the pill is quiet", wait(lambda: pill()[0] == "", 3), pill())
        # not listening, with the reason
        o.update(wake=True, safe=True); check("safe mode", wait(lambda: pill()[0] == "Not listening: safe mode", 1), pill()); make_label()
        check("safe mode on the label", label() == ("Not listening", C["Not listening"]), label()); shot("not_safe")
        o.update(safe=False); ns["wake"]["problem"] = "No microphone could be opened."; ns["wake"]["proc"] = None
        check("no microphone", wait(lambda: pill()[0] == "Not listening: no microphone", 1), pill()); shot("not_mic")
        ns["wake"]["problem"] = "the listener stopped"; check("listener stopped", wait(lambda: pill()[0] == "Not listening: the listener stopped", 1), pill())
        o.update(wake=False); ns["LIMIT"].update(until=time.time() + 3600, check=time.time() + 3600)
        check("plan used up", wait(lambda: pill()[0].startswith("Claude is out until "), 1), pill()); shot("not_plan")
        ns["LIMIT"].update(until=0.0, check=0.0); check("then quiet again", wait(lambda: pill()[0] == "", 1), pill())
        # the Talk key, no call: the real label
        o["calls"] = False
        ns["listen_worker"] = lambda *a, **k: None
        ui(box.start_listening); check("Talk key: pill, label Listening", wait(lambda: pill()[0] == "Listening" and label() == ("Listening", C["Listening"]), 1), (pill(), label())); shot("talk_key")
        ui(lambda: ImageGrab.grab((300, 0, 980, 200)).save(SHOTS + "shot_label.png"))
        ui(lambda: box.handle("voice_note", "Got it...")); check("words being made out: Thinking", wait(lambda: pill()[0] == "Thinking" and label()[0] == "Thinking", 1), (pill(), label()))
        ui(lambda: box.handle("heard_nothing", None)); check("then nothing", wait(lambda: pill()[0] == "", 1), pill())
        cost = ui(lambda: (lambda t: [ns["state_tick"](box) for _ in range(1000)] and (time.time() - t))(time.time()))
        check("one look costs next to nothing (%.3f ms)" % cost, cost < 1.0, cost)
    except Exception:
        import traceback; check("ran through", False, traceback.format_exc())
    print("%d/%d END" % (sum(ok), len(ok)), flush=True); os._exit(0)
Box = ns["AnswerBox"]; ns["box_ref"] = []; orig = Box.__init__
def init(self, *a, **k): orig(self, *a, **k); ns["box_ref"].append(self)
Box.__init__ = init
threading.Thread(target=drive, daemon=True).start(); ns["main"]()
