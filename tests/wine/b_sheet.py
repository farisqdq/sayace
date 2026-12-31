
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
        import zipfile, ctypes, shutil
        from pathlib import Path
        qc = ns["quick_command"]
        docs = Path(os.environ["USERPROFILE"]) / "Documents"; docs.mkdir(exist_ok=True)
        for f in docs.glob("*zzrent*"): f.unlink()
        for name in ("sheets.bin",):
            (ns["DATA_DIR"] / name).unlink(missing_ok=True)
        path = docs / "zzrent sheet.xlsx"
        ns["xlsx_file"]([["Unit", "Date", "Amount"], ["1", "12/1/2026", "900"]], path)
        first = path.read_bytes()
        ns["short_text"] = lambda *a, **k: '["3", "12/25/2026", 950]'
        said = qc("Add to my zzrent sheet: unit 3 paid 950 today")
        check("first time: shows the row and asks", said.endswith("Add this row?") and "Unit: 3" in said and "Amount: 950" in said and path.read_bytes() == first, said)
        check("no", "left it" in qc("no") and path.read_bytes() == first)
        check("a later yes does nothing", qc("yes") is None and path.read_bytes() == first)
        qc("Add to my zzrent sheet: unit 3 paid 950 today")
        spoken = []
        real = box.spoken_request
        box.spoken_request = lambda words, reply=None, checked=False: spoken.append(reply)
        ui(lambda: box.heard("Yes.")); wait(lambda: spoken, 8)
        check("yes by voice adds it", spoken and spoken[0].startswith("Added to zzrent sheet.xlsx") and b"r=\"3\"" not in b"" and "950" in ns["xlsx_text"](path), spoken)
        said = qc("add to my zzrent sheet: unit 4 paid 800 today")
        check("second time: added straight away, says what", said.startswith("Added to zzrent sheet.xlsx:") and ns["xlsx_text"](path).count("\n") == 4, (said, ns["xlsx_text"](path)))
        ui(lambda: box.heard("undo that")); wait(lambda: len(spoken) > 1, 8)
        check("undo that takes the last row off", "Put zzrent sheet.xlsx back" in str(spoken[-1]) and ns["xlsx_text"](path).count("\n") == 3, (spoken[-1], ns["xlsx_text"](path)))
        box.spoken_request = real
        kernel = ctypes.windll.kernel32; kernel.CreateFileW.restype = ctypes.c_void_p; kernel.CloseHandle.argtypes = [ctypes.c_void_p]
        hold = kernel.CreateFileW(str(path), 0x80000000, 1, None, 3, 0x80, None)  # shared for reading only, as Excel holds it
        before = path.read_bytes()
        said = qc("add to my zzrent sheet: 5, today, 100")
        check("held open by another program: says so, nothing changed", "open in Excel" in said and path.read_bytes() == before, said)
        kernel.CloseHandle(hold)
        check("no temporary files left beside it", not list(docs.glob("*.tmp")), list(docs.glob("*.tmp")))
        check("unknown file", "couldn't find" in qc("add to my zznothing sheet: a, b"), qc("add to my zznothing sheet: a, b"))
        bad = docs / "zzbroken log.xlsx"; bad.write_bytes(b"not a zip")
        check("a broken file is reported, not touched", "couldn't read" in qc("add to my zzbroken log: a") and bad.read_bytes() == b"not a zip")
        bad.unlink()
        long = "add to my zzrent sheet: " + "x" * 3000
        check("very long text", qc(long).startswith("Added to"), qc(long)[:80])
        check("approved files are kept encrypted", b"zzrent" not in (ns["DATA_DIR"] / "sheets.bin").read_bytes())
        check("other commands unharmed: rundown words and notes", qc("add a note that zz test") and ns["paper_command"]("add a note that zz test", "add a note that zz test") is None)
        qc("clear my notes") if False else None
    except Exception:
        import traceback; check("ran through", False, traceback.format_exc())
    print("%d/%d END" % (sum(ok), len(ok)), flush=True); os._exit(0)
Box = ns["AnswerBox"]; ns["box_ref"] = []; orig = Box.__init__
def init(self, *a, **k): orig(self, *a, **k); ns["box_ref"].append(self)
Box.__init__ = init
threading.Thread(target=drive, daemon=True).start(); ns["main"]()
