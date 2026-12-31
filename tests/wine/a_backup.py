
import os, time, threading, json, re, sys, tempfile, shutil
BASE = tempfile.mkdtemp(prefix="acea_")
os.environ["APPDATA"] = BASE + "\\appdata"; os.environ["USERPROFILE"] = BASE + "\\Users\\zelda"; os.environ["USERNAME"] = "zelda"
os.makedirs(os.environ["APPDATA"]); os.makedirs(os.environ["USERPROFILE"] + "\\Documents")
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
        time.sleep(1.5); box = ns["box_ref"][0]; root = box.root; o = ns["options"]; o.update(voice_reply=False, calls=True, wake=False, safe=False, follow_up=False, quiet_until=0, my_voice=False, local_model="", countdown=0, job_ears=False); busy = ns["busy"]
        def ui(f): done = threading.Event(); root.after(0, lambda: (f(), done.set())); done.wait(15)
        def wait(f, sec=12):
            e = time.time() + sec
            while time.time() < e and not f(): time.sleep(.05)
            return f()
        def typed(t):
            def go(): box.open_chat(); box.chat_entry.delete(0, "end"); box.chat_entry.insert(0, t); box.chat_send()
            ui(go)
        chat = lambda: [i.get("text", "") for i in box.chat_log]
        idle = lambda: not busy.is_set() and not ns["auto_running"]
        DATA = ns["DATA_DIR"]; q = ns["quick_command"]
        opened = []; os.startfile = lambda p, *a: opened.append(str(p))
        from pathlib import Path
        sd, fd = ns["simpledialog"], ns["filedialog"]; real_ask = sd.askstring
        answers, titles = [], []
        def fake_ask(title, prompt, **k): titles.append((prompt, k.get("show"))); return answers.pop(0)
        picked = {"path": ""}; fd.askopenfilename = lambda **k: picked["path"]
        def swap(name):
            d = Path(BASE) / name / "ScreenAnswer"; d.mkdir(parents=True, exist_ok=True)
            ns.update(DATA_DIR=d, SETTINGS_FILE=d / "settings.json", FACTS_FILE=d / "facts.bin", ACTIVITY_FILE=d / "activity.bin", SIGNINS_FILE=d / "signins.bin", VOICE_FILE=d / "my_voice.bin", PORTAL_FILE=d / "phones.bin", KEY_FILE=d / "key.txt")
        swap("one")
        later = time.time() + 5000
        o.update(notes=["note: essay needs three sources"], teams="Kentucky", note="always answer briefly", folder="", text_size=15, ask=False,
                 reminders=[{"at": later, "text": "Reminder: feed the cat."}, {"at": 5.0, "text": "Reminder: long gone."}],
                 schedules=[{"job": "check my grades", "at": "00:00", "days": "daily", "last": ""}],
                 tv={"ip": "192.168.1.9", "name": "Den", "token": "TVTOKENXYZ"})
        ns["save_facts"](["my dog is called Biscuit"]); ns["save_settings"]()
        ns["save_signins"]({"school": {"user": "u", "secret": "SIGNINSECRET", "host": ""}}); ns["VOICE_FILE"].write_bytes(b"VOICEPRINTBYTES")
        check("new options exist", o["backup_made"] == 0.0 and o["backup_said"] == 0.0)
        # real dialogs, typed into like a person would
        seen = []
        def fill(word, tries=200):
            found = []
            def look(w):
                for c in w.winfo_children():
                    if c.winfo_class() == "Entry" and c.winfo_toplevel() not in (box.side, box.root) and c.winfo_viewable() and c.winfo_toplevel().title() == "Ace": found.append(c)
                    look(c)
            look(root)
            if found:
                e = found[-1]; seen.append(e.cget("show")); e.insert(0, word); e.event_generate("<Return>") if False else None
                top = e.winfo_toplevel(); e.focus_force(); top.update(); e.event_generate("<Return>"); words.pop(0)
                if words: root.after(600, fill, words[0])
            elif tries: root.after(50, fill, word, tries - 1)
        words = ["Correct-Horse-9", "Correct-Horse-9"]
        r = q("back yourself up"); check("says where to type", "password" in r.lower(), r)
        ui(lambda: root.after(100, fill, words[0]))
        made = lambda: sorted(ns["made_folder"]().glob("*.acebackup"))
        check("real dialogs: backup made", wait(lambda: made(), 20), (seen, chat()[-2:], words))
        check("password typing is hidden", seen == ["*", "*"], seen)
        wait(lambda: any("Backed up" in t for t in chat()), 5)
        check("told where", any("Backed up" in t for t in chat()), chat()[-2:])
        path = made()[0]; raw = path.read_bytes()
        check("name", path.name == "Ace backup %s.acebackup" % time.strftime("%Y-%m-%d"), path.name)
        check("header", raw.startswith(b"ACEBACKUP\x01"))
        for plain in (b"essay", b"Biscuit", b"Kentucky", b"feed the cat", b"check my grades", b"briefly", b"settings", b"facts", b"SIGNINSECRET", b"Correct-Horse"):
            check("not in file: %s" % plain.decode(), plain not in raw)
        got = ns["backup_read"](path, "Correct-Horse-9")
        check("no sign-ins, voiceprint or tv token", not any(s in json.dumps(got) for s in ("SIGNINSECRET", "VOICEPRINT", "TVTOKENXYZ")), got)
        check("date remembered", o["backup_made"] > 0 and "Last backup:" in ns["last_backup_words"](), ns["last_backup_words"]())
        # a different PC
        swap("two")
        o.update(notes=["a note made on the new PC"], teams="", note="", text_size=13, ask=True, reminders=[], schedules=[], tv={}, backup_made=0.0)
        ns["save_facts"](["new pc fact"]); ns["save_settings"]()
        before = (ns["SETTINGS_FILE"].read_bytes(), ns["FACTS_FILE"].read_bytes(), json.dumps(o, sort_keys=True))
        same = lambda: before == (ns["SETTINGS_FILE"].read_bytes(), ns["FACTS_FILE"].read_bytes(), json.dumps(o, sort_keys=True))
        def restore(p, pw):
            picked["path"] = str(p); answers[:] = [pw]; n = len(box.chat_log); ui(lambda: ns["restore_ask"](box)); return chat()[-1]
        sd.askstring = fake_ask
        r = restore(path, "wrong-password"); check("wrong password: plain words, nothing changed", "wrong" in r and "Nothing was changed" in r and same(), r)
        cut = path.parent / "cut.acebackup"
        for size in (len(raw) - 7, 40, 12, 3, 0):
            cut.write_bytes(raw[:size]); r = restore(cut, "Correct-Horse-9"); check("truncated to %d: nothing changed" % size, "Nothing was changed" in r and same(), r)
        cut.write_bytes(raw[:60] + bytes([raw[60] ^ 1]) + raw[61:]); r = restore(cut, "Correct-Horse-9"); check("one flipped bit", "damaged" in r and same(), r)
        cut.write_bytes(b"ACEBACKUP\x02" + raw[10:]); r = restore(cut, "Correct-Horse-9"); check("newer format", "newer" in r and same(), r)
        cut.write_bytes(b"hello there, just a text file"); r = restore(cut, "x"); check("not a backup", "not an Ace backup" in r and same(), r)
        r = restore(path.parent / "missing.acebackup", "x"); check("missing file", "could not read" in r and same(), r)
        picked["path"] = ""; ui(lambda: ns["restore_ask"](box)); check("cancel picking", "nothing was changed" in chat()[-1] and same(), chat()[-1])
        picked["path"] = str(path); answers[:] = [None]; ui(lambda: ns["restore_ask"](box)); check("cancel password", same(), chat()[-1])
        r = restore(path, "Correct-Horse-9"); check("restored", "are back" in r, (r, chat()[-3:]))
        check("password dialog hidden", titles[-1][1] == "*", titles[-1])
        check("notes merged", o["notes"] == ["note: essay needs three sources", "a note made on the new PC"], o["notes"])
        check("facts merged and sealed", ns["load_facts"]() == ["my dog is called Biscuit", "new pc fact"] and b"Biscuit" not in ns["FACTS_FILE"].read_bytes(), ns["load_facts"]())
        check("settings back", o["teams"] == "Kentucky" and o["note"] == "always answer briefly" and o["text_size"] == 15 and o["ask"] is False, (o["teams"], o["note"], o["text_size"], o["ask"]))
        check("only the coming reminder", [r_["text"] for r_ in o["reminders"]] == ["Reminder: feed the cat."], o["reminders"])
        check("schedule back, not run at once", o["schedules"][0]["job"] == "check my grades" and o["schedules"][0]["last"] == time.strftime("%Y-%m-%d"), o["schedules"])
        check("tv back without its token", o["tv"] == {"ip": "192.168.1.9", "name": "Den"}, o["tv"])
        saved = json.loads(ns["SETTINGS_FILE"].read_text()); check("saved to disk", saved["teams"] == "Kentucky" and saved["notes"] == o["notes"])
        check("sign-ins not brought", ns["load_signins"]() == {} and not ns["VOICE_FILE"].exists())
        r = restore(path, "Correct-Horse-9"); check("restoring twice adds nothing twice", len(o["notes"]) == 2 and len(ns["load_facts"]()) == 2 and len(o["reminders"]) == 1 and len(o["schedules"]) == 1)
        def backup(*a):
            answers[:] = list(a); ui(lambda: ns["backup_ask"](box)); return chat()[-1]
        n = len(made())
        check("cancelled", "no backup" in backup(None) and len(made()) == n)
        check("too short", "too short" in backup("abc") and len(made()) == n)
        check("mismatch", "different" in backup("abcdefg", "abcdefh") and len(made()) == n)
        o["notes"] = ["n" * 300 + str(i) for i in range(50)]; ns["save_facts"](["f" * 300] * 80)
        r = backup("abcdefg", "abcdefg"); backup("abcdefg", "abcdefg"); check("long memory, and a second file the same day", len(made()) == n + 2, made())
        # commands
        rc = ns["record_command"]
        for p in ("back yourself up", "back up your memory", "make a backup of yourself", "restore a backup"):
            events = []; put = ns["events"].put; ns["events"].put = lambda item: events.append(item[0])
            r = q(p); ns["events"].put = put; check("phrase: " + p, r and r.startswith("Okay") and events == ["record_window"], (r, events))
        for p in ("back up my documents to the e drive", "restore the window", "restore chrome", "back up", "how do i back up my phone", "restore my faith"):
            check("left alone: " + p, rc(p) is None)
        # the monthly word
        said_it = lambda: sum("A backup of me" in t for t in chat())
        o.update(backup_made=0.0, backup_said=0.0); box.started = time.time(); time.sleep(2.2); check("not right after starting", said_it() == 0)
        box.started = time.time() - 1000; check("says it once", wait(lambda: said_it() == 1, 5)); time.sleep(2.5); check("only once", said_it() == 1, said_it())
        o.update(backup_said=time.time() - 31 * 86400, backup_made=time.time() - 5 * 86400); time.sleep(2.2); check("quiet with a recent backup", said_it() == 1)
        o.update(backup_made=time.time() - 31 * 86400); check("again after a month", wait(lambda: said_it() == 2, 5))
        # settings rows
        ui(lambda: (setattr(box, "settings_page", "Startup"), box.build_settings()))
        texts = []
        def walk(w):
            for c in w.winfo_children():
                try: texts.append(str(c.cget("text")))
                except Exception: pass
                walk(c)
        ui(lambda: walk(box.settings))
        check("settings rows", all(t in texts for t in ("Problem report", "Back up Ace", "Restore a backup")) and any(t.startswith("Last backup:") for t in texts), texts)
    except Exception:
        import traceback; check("ran through", False, traceback.format_exc())
    print("%d/%d END" % (sum(ok), len(ok)), flush=True); os._exit(0)
Box = ns["AnswerBox"]; ns["box_ref"] = []; orig = Box.__init__
def init(self, *a, **k): orig(self, *a, **k); ns["box_ref"].append(self)
Box.__init__ = init
threading.Thread(target=drive, daemon=True).start(); ns["main"]()
