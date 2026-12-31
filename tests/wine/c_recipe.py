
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
MOVES = []; seen = []; SHORT = []
def move(client, config, png, ask):
    seen.append(ask); time.sleep(.2)
    return (MOVES.pop(0) if MOVES else {"action": "done", "note": "Made it."}), "claude"
ns["task_move"] = move
def short(prompt, *a, **k):
    SHORT.append(prompt)
    return 'Here: ["customer", "amount", "what for"]' if "JSON list" in prompt else ""
ns["short_text"] = short
Dev.where = lambda s: "Invoices - Housecall Pro"
asked = []; ns["claude_talk"].ask = lambda m, model, t, on=None: (asked.append(m), {"result": "Answer."})[1]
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
        o["voice_reply"] = False
        def say(t, sec=6):
            n = len(replies()); typed(t); wait(lambda: len(replies()) > n, sec); return last()
        def job(t):
            n = len(seen); typed(t); wait(lambda: len(seen) > n, 8); wait(idle, 25); time.sleep(.8)
        r = say("save that job as new invoice"); check("nothing to save yet: plain message with 'job'", "no finished job" in r, r)
        typed("save that as new invoice"); check("nothing to save yet, short form: left for the AI", wait(lambda: asked or seen, 8) and not any("Saved" in x for x in replies()), replies())
        wait(idle, 10); time.sleep(.5); ns["LAST_JOB"].clear()
        r = say("my recipes"); check("no recipes yet", "No recipes yet" in r, r)
        MOVES[:] = [{"action": "click", "note": "I'm clicking New invoice", "point": [500, 500]},
                    {"action": "type", "text": "Jones", "note": "I'm typing the customer", "point": [400, 400]},
                    {"action": "type", "text": "hunter2", "note": "I'm typing the password", "point": [300, 300]},
                    {"action": "done", "note": "Made the invoice."}]
        job("make an invoice for Jones, 100 dollars for a filter, password hunter2")
        r = say("save that as email"); check("everyday word refused", "can't call it" in r, r)
        r = say("save this as a recipe called open chrome"); check("a command refused", "can't call it" in r, r)
        r = say("save that as a recipe called x"); check("too short refused", "short name" in r, r)
        r = say("save that as new invoice", 10); check("saved", "Saved the recipe \"new invoice\"" in r, r)
        raw = ns["RECIPES_FILE"].read_bytes()
        check("file is encrypted", b"invoice" not in raw and b"Jones" not in raw)
        kept = ns["recipes_load"]()
        check("one recipe, with changes and route", len(kept) == 1 and kept[0]["changes"] == ["customer", "amount", "what for"] and any("New invoice" in s for s in kept[0]["route"]), kept)
        check("no password kept", "hunter2" not in json.dumps(kept), kept)
        check("password never sent to the small model", all("hunter2" not in p for p in SHORT if "JSON list" in p), SHORT)
        r = say("save this as a recipe called new invoice", 10); check("second save replaces", "replaced" in r and len(ns["recipes_load"]()) == 1, r)
        r = say("my recipes"); check("listed", r == "Your recipes: new invoice.", r)
        r = say("what recipes do you have"); check("listed, other words", r == "Your recipes: new invoice.", r)
        # run it
        seen.clear(); job("new invoice for Smith, 420 dollars for a furnace igniter")
        first = seen[0] if seen else ""
        check("runs as a job with the new words", "Job: new invoice for Smith, 420 dollars for a furnace igniter\n" in first, first[:300])
        check("with the hint", "saved recipe \"new invoice\"" in first and "may be out of date" in first and "New invoice" in first and "make an invoice for Jones" in first, first[:1500])
        check("user's words shown once", sum(i.get("text") == "new invoice for Smith, 420 dollars for a furnace igniter" for i in box.chat_log) == 1)
        # long wording, over 12 words, typed
        seen.clear(); job("run new invoice for Mrs Patel on Oak Street, 95 dollars for a service call and a new filter please")
        check("long typed line runs the recipe", seen and "saved recipe" in seen[0], seen[:1])
        # spoken
        seen.clear(); ui(lambda: box.heard("Ace, do new invoice for Brown, 80 dollars")); wait(lambda: seen, 10); wait(idle, 20); time.sleep(.5)
        check("spoken run", seen and "saved recipe" in seen[0] and "The user said this aloud" in seen[0], seen[:1])
        # confirmations as always: money
        MOVES[:] = [{"action": "click", "note": "I'm paying the invoice", "point": [500, 500]}]
        o["ask"] = False; typed("new invoice for Lee, pay it"); got = wait(lambda: box.chat_waiting == "confirm", 10)
        check("a recipe job still asks before paying", got)
        ui(lambda: box.answer_task(False)); wait(idle, 10); o["ask"] = True; time.sleep(.5)
        r = say("save that as lee job"); check("a stopped job is not saved", "no finished job" in r or "Saved" not in r, r); wait(idle, 10)
        # words that only look like it
        for t in ("new invoices are not showing up", "what is a new invoice", "save this as a pdf", "forget the recipe card I showed you in that email yesterday"):
            seen.clear(); n = len(asked); typed(t); wait(lambda: seen or len(asked) > n, 6); wait(idle, 10); time.sleep(.3)
            check("left alone: " + t, not any("saved recipe \"" in s for s in seen) and "recipe" not in last().lower(), (last(), seen[:1]))
        # phone
        seen.clear(); ns["PORTAL"]["inside"] = True
        ui(lambda: box.phone_said("new invoice for the Garcia family on Elm Road, 300 dollars for a new thermostat and fitting it"))
        check("from the phone, long", wait(lambda: seen and "saved recipe" in seen[0], 10), seen[:1]); wait(idle, 10); time.sleep(.5)
        seen.clear(); ui(lambda: box.phone_said("new invoice for Kim")); check("from the phone, short", wait(lambda: seen and "saved recipe" in seen[0], 10), seen[:1]); wait(idle, 10)
        ns["PORTAL"]["inside"] = False; time.sleep(.5)
        # the panel
        ui(lambda: box.open_chat()); ui(lambda: box.flip_panel("plans"))
        check("panel lists it with Run and Remove", "Recipes\nnew invoice\nRun\nRemove\n" in chat(), chat())
        def click(label):
            def go():
                t = box.chat_text; at = t.search(label, t.search("Recipes\n", "1.0"), "end"); t.see(at); t.update()
                x, y, w, h = t.bbox(at); t.event_generate("<Motion>", x=x + 2, y=y + h // 2); t.event_generate("<Button-1>", x=x + 2, y=y + h // 2)
            ui(go)
        click("Run"); time.sleep(.6)
        check("Run fills the box, starts nothing", ui(box.chat_entry.get) == "new invoice " and idle(), (ui(box.chat_entry.get), ns["auto_running"]))
        ui(lambda: box.flip_panel("plans")); click("Remove"); time.sleep(.5)
        check("Remove removes", ns["recipes_load"]() == [] and "None yet. After a job" in chat(), chat())
        ui(lambda: box.flip_panel("plans"))
        # forget by words, and a fact that must survive
        job("make a report"); r = say("save that as weekly payroll", 10); check("saved another", "Saved" in r, r)
        ns["save_facts"](["my recipe for payroll is secret sauce", "piano lesson 2 is Tuesday"])
        r = say("forget the recipe weekly payroll"); check("forgotten", r == "Forgot the recipe weekly payroll." and ns["recipes_load"]() == [], r)
        check("facts untouched", len(ns["load_facts"]()) == 2, ns["load_facts"]())
        ns["save_facts"](["my lasagna recipe needs ricotta"]); r = say("forget the lasagna recipe")
        check("a remembered fact about a recipe is still forgotten as before", r.startswith("Forgotten:") and ns["load_facts"]() == [], r)
        r = say("forget the recipe nothing here"); check("unknown recipe", "don't have a recipe" in r, r)
        ns["RECIPES_FILE"].write_bytes(b"garbage"); r = say("my recipes"); check("broken file", "No recipes yet" in r, r)
        ns["kept_save"](ns["RECIPES_FILE"], [{"name": "r%s number" % i, "words": "", "route": [], "changes": []} for i in range(40)])
        # the same words said out loud again are still taken as spoken
        ns["kept_save"](ns["RECIPES_FILE"], [{"name": "new invoice", "words": "", "route": [], "changes": []}])
        for k in range(2):
            seen.clear(); ui(lambda: box.heard("new invoice for Ray")); wait(lambda: seen, 10); wait(idle, 15); time.sleep(.8)
            check("spoken run %d is spoken" % (k + 1), seen and "The user said this aloud" in seen[0], seen[:1])
        ns["kept_save"](ns["RECIPES_FILE"], [{"name": "r%s number" % i, "words": "", "route": [], "changes": []} for i in range(40)])
        job("do the thing"); r = say("save that as forty first", 10); check("at most 40", "most I keep" in r, r)
    except Exception:
        import traceback; check("ran through", False, traceback.format_exc())
    print("%d/%d END" % (sum(ok), len(ok)), flush=True); os._exit(0)
Box = ns["AnswerBox"]; ns["box_ref"] = []; orig = Box.__init__
def init(self, *a, **k): orig(self, *a, **k); ns["box_ref"].append(self)
Box.__init__ = init
threading.Thread(target=drive, daemon=True).start(); ns["main"]()
