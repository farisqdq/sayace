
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

opened = []; os.startfile = lambda p, *a: opened.append(str(p))
def drive():
    try:
        time.sleep(1.5); box = ns["box_ref"][0]; steady(box); o = ns["options"]; o.update(voice_reply=False, safe=False, reminders=[], schedules=[], notes=[])
        ns["apps_found"].update(at=time.time(), list=[("Notepad", "notepad.exe"), ("Google Chrome", "chrome.exe"), ("Discord", "discord.exe")]); ns["SITES"].update(at=time.time(), list=[("Canvas", "https://canvas.school.edu/"), ("YouTube", "https://www.youtube.com/")])
        ns["weather_line"] = lambda: "WEATHER"
        for t in ["yes", "no", "ok", "thanks", "next", "more", "continue", "go on", "stop", "why", "what", "explain", "shorter", "again", "repeat that", "really", "how", "and then", "make it shorter", "try again", "undo", "help", "hello", "hi", "good morning", "lol", "nice", "cool", "what about tomorrow", "who won", "back", "up", "down", "open it", "close it", "do it", "send it", "delete it", "what can you do", "who are you", "pause", "play", "louder", "what did you do", "what happened", "whats new", "how are you", "is it done", "what is this", "open the essay", "open canvas and check my grades", "go to youtube", "open youtube", "start the essay", "run the numbers", "what is 2 plus 2", "5 and 6", "add milk to my list", "note that the essay is due friday", "cite this", "my sources", "something is wrong with my essay", "what did I miss in class", "save proof", "did I turn in my essay", "copy that", "paste", "delete", "enter", "tab", "close", "minimize", "screenshot", "lock", "sleep", "shut down", "restart", "quit", "exit", "mute", "one", "two", "ten", "1", "25", "a", "b", "c", "d", "true", "false", "the first one", "the second one", "option b", "send", "submit", "cancel", "never mind"]:
            try: got = ns["quick_command"](t)
            except Exception as e: got = "EXC " + repr(e)
            print("Q %-36s -> %s" % (t, (" ".join(str(got).split())[:90] if got is not None else "-")), flush=True)
    except Exception:
        import traceback; print("FAIL driver", traceback.format_exc(), flush=True)
    print("END", flush=True); os._exit(0)
Box = ns["AnswerBox"]; ns["box_ref"] = []; orig = Box.__init__
def init(self, *a, **k): orig(self, *a, **k); ns["box_ref"].append(self)
Box.__init__ = init
threading.Thread(target=drive, daemon=True).start(); ns["main"]()
