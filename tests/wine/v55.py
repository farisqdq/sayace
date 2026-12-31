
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
        time.sleep(1.5); box = ns["box_ref"][0]; root = box.root; steady(box); o = ns["options"]; busy = ns["busy"]; CALL = ns["CALL"]
        o.update(voice_reply=False, calls=True, wake=False, safe=False, follow_up=False, quiet_until=0, my_voice=False, local_model="", reminders=[], schedules=[], read_back=True, games=True, tv={}, tv_was=[], pause=2.5, pause_add=0.0)
        def ui(f): done = threading.Event(); root.after(0, lambda: (f(), done.set())); done.wait(15)
        def wait(f, sec=12):
            e = time.time() + sec
            while time.time() < e and not f(): time.sleep(.01)
            return f()
        idle = lambda: not busy.is_set() and not ns["auto_running"]
        hud = []; real_hud = box.voice_hud; box.voice_hud = lambda *a, **k: (hud.append(a[0] if a and a[0] else ""), real_hud(*a, **k))[1]
        ui(box.new_chat); time.sleep(.3); RB = ns["READBACK"]
        say = lambda t: ui(lambda: box.heard(t))
        # --- numbers are said back
        J = "Make an invoice for Miller for $245 due the 3rd, job please"
        say(J); check("a spoken job with money in it is read back, and not started", wait(lambda: any("Miller, $245, the 3rd. Right?" in h for h in hud), 6) and not jobs, (hud, jobs))
        say("no, 254"); check("a fix is put in and read back", wait(lambda: any("Miller, $254, the 3rd. Right?" in h for h in hud), 6) and not jobs, (hud, jobs))
        say("yes"); check("yes starts it with the right number", wait(lambda: any("$254" in j for j in jobs), 10) and not any("$245" in j for j in jobs), jobs); wait(idle, 10); time.sleep(.5); del jobs[:]
        say(J); wait(lambda: RB["words"], 5); say("never mind"); time.sleep(1); check("never mind drops it", not jobs and "Okay, I left it." in hud, (jobs, hud[-3:]))
        say(J); wait(lambda: RB["words"], 5); say("what is the capital of France"); check("something else is an ordinary request", wait(lambda: any("capital of France" in a for a in asks + jobs), 8) and not RB["words"], (asks, jobs)); wait(idle, 10); time.sleep(.5); del jobs[:]
        say("job please tidy the desk"); check("a job with nothing to get wrong starts at once", wait(lambda: any("tidy the desk" in j for j in jobs), 8), (jobs, hud[-2:])); wait(idle, 10); time.sleep(.5); del jobs[:]
        o["read_back"] = False; say(J); check("switched off: no read back", wait(lambda: any("$245" in j for j in jobs), 8), jobs); wait(idle, 10); time.sleep(.5); o["read_back"] = True
        ui(lambda: (box.open_chat(), box.chat_entry.delete(0, "end"), box.chat_entry.insert(0, J.replace("245", "777")), box.chat_send())); check("typed: no read back", wait(lambda: any("$777" in j for j in jobs), 8), jobs); wait(idle, 10); time.sleep(.5)
        # --- games
        G = ns["GAME"]; play = [False]; real_front = ns["game_in_front"]; check("nothing full screen here is taken for a game", real_front() is False)
        closed = []; ns["game_room"] = lambda: closed.append(1); ns["game_in_front"] = lambda: play[0]
        ui(lambda: box.hide_chat() if box.side_open else None); time.sleep(.6); ui(lambda: (root.deiconify(), setattr(box, "expanded", False))); play[0] = True
        check("a game on the whole screen puts the bar away", wait(lambda: G["on"] and root.state() == "withdrawn", 9), (G, root.state(), box.expanded)); check("and gives memory back", wait(lambda: closed, 2))
        spoken = []; ns["speak"] = lambda t, *a: spoken.append(t); o["voice_reply"] = True; ns["MISSED"]["list"].clear(); o["reminders"] = [{"at": time.time() - 1, "text": "Reminder: leave for practice"}]; ui(box.ring_reminders)
        check("a reminder in a game is still said aloud, with no window over it", wait(lambda: any("leave for practice" in t for t in spoken), 3) and not getattr(box, "hud", None), (spoken, getattr(box, "hud", None))); check("once on the list for afterwards", len(ns["MISSED"]["list"]) == 1, ns["MISSED"])
        play[0] = False; check("leaving the game: the bar is back and it tells what was held", wait(lambda: not G["on"] and root.state() == "normal" and any("While you were in the game: Reminder: leave for practice." in h for h in hud), 9), (G, root.state(), hud[-2:]))
        o["games"] = False; play[0] = True; time.sleep(5); check("switched off: it stays", not G["on"]); play[0] = False; o["voice_reply"] = False
        # --- the TV and a call
        vol = {"v": 20}; sets = []; ns["tv_info"] = lambda *a: {"device": {"PowerState": "on"}}
        def tvv(ip, wanted=None):
            if wanted is not None: vol["v"] = wanted; sets.append(wanted)
            return vol["v"]
        ns["tv_volume"] = tvv; o["tv"] = {"ip": "10.0.0.9", "name": "TV"}; o["tv_quiet"] = 5
        ui(box.start_call); check("a call turns the TV down", wait(lambda: vol["v"] == 15, 5), (vol, o["tv_was"])); ui(box.end_call); check("and the end of it puts it back", wait(lambda: vol["v"] == 20 and o["tv_was"] == [], 5), (vol, o["tv_was"], sets))
        o["tv"] = {}
        # --- settings
        t = time.time(); ui(lambda: (box.open_settings() if hasattr(box, "open_settings") else box.build_settings())); print("   settings built in %.2fs" % (time.time() - t), flush=True)
        log = ns["ERROR_LOG"].read_text(errors="replace")[-1500:] if ns["ERROR_LOG"].exists() else ""; check("no errors logged by this version", "5.55" not in log and "new55" not in log, log[-600:])
    except Exception:
        import traceback; print("FAIL driver", traceback.format_exc(), flush=True)
    print("%d/%d END" % (sum(ok), len(ok)), flush=True); os._exit(0)
Box = ns["AnswerBox"]; ns["box_ref"] = []; orig = Box.__init__
def init(self, *a, **k): orig(self, *a, **k); ns["box_ref"].append(self)
Box.__init__ = init
threading.Thread(target=drive, daemon=True).start(); ns["main"]()
