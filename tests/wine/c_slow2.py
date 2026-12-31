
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
ns["internet_up"] = lambda: False
class Slow:
    def ask(s, message, model, timeout, on=None):
        time.sleep(17.5); return {"result": "It is forty two."}
    def rest(s): pass
ns["claude_talk"] = Slow()
class Page(Dev):
    real = False
    def call(s, method, **p): return {"result": {"value": "loading"}}
    def elements(s): time.sleep(8); return []
    def where(s): return "Shop | https://www.shop.example/a"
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
        # typed question, internet down
        typed("who is the person")
        check("typed question counts", wait(lambda: "Thinking, 6 s" in chat(), 9), chat())
        check("internet looks down", wait(lambda: "The internet looks down" in chat(), 12), chat())
        check("typed: nothing said aloud", spoke == [], spoke)
        check("line gone with the answer", wait(lambda: "It is forty two." in chat() and "Thinking," not in chat(), 5), chat())
        ns["internet_up"] = lambda: True; ns["SLOW_NET"].update(at=0, down=False); wait(idle, 5)
        # in a call, during quiet time
        o["voice_reply"] = True; o["quiet_until"] = time.time() + 900
        ui(lambda: box.start_call()); call = ns["CALL"]["id"]
        ui(lambda: box.call_said(call, "who invented the telephone"))
        state = lambda: ui(lambda: box.call_state.cget("text")) or ""
        line = lambda: ui(lambda: box.call_text.cget("text")) or ""
        check("call window counts", wait(lambda: state().startswith("Thinking, "), 9), (state(), line()))
        check("call window gives the reason", wait(lambda: "Claude is slow right now" in line(), 12), (state(), line()))
        check("quiet time: not said", "Still on it." not in spoke, spoke)
        check("call line back to normal", wait(lambda: not state().startswith("Thinking,"), 6), state())
        ui(box.end_call); o["quiet_until"] = 0; o["voice_reply"] = False; wait(idle, 5)
        # a page that is still loading
        ns["connect_browser"] = lambda: Page(); MOVE["wait"] = .3
        typed("open the shop page")
        check("page job counts while looking", wait(lambda: "Having a look, 6 s" in chat() or "Looking at your screen, 6 s" in chat(), 12), chat())
        ns["SLOW_USUAL"]["look"] = 1.0
        wait(idle, 20)
        check("slow_page saw loading", ns["SLOW_PAGE"]["loading"])
        # the answer hotkey
        def ask_any(png, *a):
            time.sleep(7.5); ns["events"].put(("text", "B\nBecause.")); busy.clear()
        ns["ask_any"] = ask_any; ns["provider"] = "claude"
        ns["connect_browser"] = lambda: (_ for _ in ()).throw(RuntimeError())
        ui(box.hide_chat); ui(box.start_ask)
        text = lambda: ui(lambda: box.text.get("1.0", "end")) or ""
        check("hotkey Thinking counts", wait(lambda: "Thinking, 6 s..." in text(), 10), text())
        check("hotkey answer replaces it", wait(lambda: "Because" in text() and "Thinking" not in text(), 5), text())
    except Exception:
        import traceback; check("ran through", False, traceback.format_exc())
    print("%d/%d END" % (sum(ok), len(ok)), flush=True); os._exit(0)
Box = ns["AnswerBox"]; ns["box_ref"] = []; orig = Box.__init__
def init(self, *a, **k): orig(self, *a, **k); ns["box_ref"].append(self)
Box.__init__ = init
threading.Thread(target=drive, daemon=True).start(); ns["main"]()
