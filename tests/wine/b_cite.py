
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
        time.sleep(1.5); box = ns["box_ref"][0]; root = box.root; steady(box); o = ns["options"]; o.update(voice_reply=False, calls=False, wake=False, safe=False, follow_up=False, quiet_until=0, my_voice=False, local_model="")
        def ui(f): done = threading.Event(); root.after(0, lambda: (f(), done.set())); done.wait(15)
        def wait(f, sec=12):
            e = time.time() + sec
            while time.time() < e and not f(): time.sleep(.05)
            return f()
        qc = ns["quick_command"]; clip = ns["clipboard_text"]
        (ns["DATA_DIR"] / "sources.bin").unlink(missing_ok=True)
        check("no page: says so", qc("cite this") == "A page has to be open in the browser I work in.", qc("cite this"))
        PAGE = {"meta": {"author": ["Jane Smith"], "og:site_name": ["Nature Today"], "article:published_time": ["2024-03-05"]}, "ld": [], "title": "Why Bees Matter - Nature Today", "url": "https://x.org/bees"}
        calls = []
        class Fake:
            def call(s, method, **params):
                calls.append((method, params)); return {"result": {"value": json.dumps(PAGE)}}
            def close(s): pass
        ns["connect_browser"] = lambda: Fake()
        said = qc("cite this")
        wait(lambda: "Jane" in clip(), 4); check("MLA by default, on the clipboard and shown", said.startswith("Copied.") and "Smith, Jane. \"Why Bees Matter.\" Nature Today, 5 Mar. 2024, https://x.org/bees. Accessed" in clip(), (said, clip()))
        check("read through Runtime.evaluate, by value", calls[0][0] == "Runtime.evaluate" and calls[0][1]["returnByValue"] is True)
        qc("cite this in APA"); check("APA", clip() == "Smith, J. (2024, March 5). Why Bees Matter. Nature Today. https://x.org/bees", clip())
        PAGE.clear(); PAGE.update(meta={}, ld=[], title="An Apple a Day", url="https://y.org/a")
        said = qc("cite this page")
        check("says what was missing, invents nothing", "The page shows no author, site name or date, so I left those out." in said, said)
        said = qc("give me my works cited")
        lines = clip().replace("\r", "").split("\n")
        check("works cited: two entries, one per address, A to Z, last style (MLA)", len(lines) == 2 and lines[0].startswith('"An Apple') and lines[1].startswith("Smith, Jane"), lines)
        check("kept encrypted", b"Apple" not in (ns["DATA_DIR"] / "sources.bin").read_bytes())
        ui(lambda: box.heard("Cite this page in APA.")); check("by voice", wait(lambda: clip() == "An Apple a Day. (n.d.). https://y.org/a", 8), clip())
        qc("my sources"); check("style follows the last one used", "(n.d.)" in clip() and "Smith, J." in clip(), clip())
        ui(lambda: box.open_chat())
        spoken = []; real = box.chat_say
        box.chat_say = lambda t, *a, **k: spoken.append(t)
        ui(lambda: box.handle("chat_quick", qc("paste my sources"))); check("shows in the chat", spoken and "Smith, J." in spoken[0], spoken)
        box.chat_say = real
        check("clear", qc("clear my sources") == "Your sources list is empty now." and qc("works cited").startswith("You have no sources"))
        check("clear twice is fine", qc("clear my sources") == "Your sources list is empty now.")
        PAGE["url"] = "chrome-search://x"; check("a browser's own page counts as none", qc("cite this").startswith("A page has to be open"))
    except Exception:
        import traceback; check("ran through", False, traceback.format_exc())
    print("%d/%d END" % (sum(ok), len(ok)), flush=True); os._exit(0)
Box = ns["AnswerBox"]; ns["box_ref"] = []; orig = Box.__init__
def init(self, *a, **k): orig(self, *a, **k); ns["box_ref"].append(self)
Box.__init__ = init
threading.Thread(target=drive, daemon=True).start(); ns["main"]()
