import os, sys, time, threading, json
src = open(r"Z:\home\user\sayace\screen_answer.pyw", encoding="utf-8").read()
ns = {"__name__": "sa"}; exec(compile(src, "screen_answer", "exec"), ns)
ns["extension_server"] = lambda: None; ns["launcher_watch"] = lambda: None
OUT = "Z:\\opt\\ace-rig\\win\\"; log = open(OUT + "t50.log", "w")
def check(n, ok, d=""): print("PASS" if ok else "FAIL", n, "" if ok else d, file=log, flush=True)
def drive():
    try:
        time.sleep(4); box = ns["box_ref"][0]; root = box.root; o = ns["options"]; o["safe"] = False; o["voice_reply"] = True; o["quiet_until"] = 0; o["wake"] = False
        ui = lambda f, w=.5: (root.after(0, f), time.sleep(w)); ev = ns["events"]; text = lambda: box.chat_text.get("1.0", "end")
        shot = lambda n: ns["ImageGrab"].grab(all_screens=True).save(OUT + n)
        said = []; ns["speak"] = lambda t: said.append(t); ns["ace_talking"] = lambda: False
        ui(lambda: setattr(box, "chat_log", [])); ui(box.open_chat, 1); check("the empty chat is short and friendly", "What do you need?" in text() and len(text()) < 420, text()); shot("n0.png")
        ns["claude_warm_ok"] = lambda: True; ns["provider"] = "claude"; ns["claude_talk"].refill = lambda m: None; asked = []
        ns["claude_talk"].ask = lambda m, model, t, on_text=None: (asked.append(1), {"result": "JOB" if "bread" in m.split("The user says")[-1] else "It's Paris."})[1]
        jobs = []; real = box.start_task; box.start_task = lambda *a, **k: jobs.append((a[0], k.get("said")))
        def type_(t): box.chat_entry.delete(0, "end"); box.chat_entry.insert(0, t); box.chat_send()
        t0 = time.time(); ui(lambda: type_("what is the capital of France"), 0.7); check("a typed question is answered without a job", box.chat_log[-1].get("text") == "It's Paris." and not jobs, box.chat_log[-2:]); check("typed, so nothing is said aloud", not said, said)
        ui(lambda: type_("how is my bread doing"), .7); check("one it cannot answer becomes a job, once", jobs == [("how is my bread doing", True)] and sum(i.get("text") == "how is my bread doing" for i in box.chat_log) == 1, jobs)
        n = len(asked); ui(lambda: type_("open spotify"), .5); check("something to do goes straight to a job", len(asked) == n and jobs[-1][0] == "open spotify", jobs)
        box.chat_run = {"kind": "run", "plan": [], "done": 0, "steps": [], "state": "working"}; box.chat_log.append(box.chat_run); ns["auto_running"] = True; box.voice_job = True
        for k, p in (("task_now", "Looking at your screen"), ("task_step", "I'm opening Spotify"), ("task_step", "I'm turning it down to 30"), ("task_now", "Working out what to do next")): ev.put((k, p)); time.sleep(.25)
        time.sleep(.4); t = text(); tick, arrow = chr(0x2713), chr(0x25B8)
        check("each step stays, ticked, with what it does now below", f"{tick}  I'm opening Spotify" in t and f"{tick}  I'm turning it down to 30" in t and f"{arrow}  Working out what to do next..." in t and "Looking at" not in t, t); shot("n1.png")
        check("a step is said aloud, not all on top of each other", said == ["I'm opening Spotify"], said)
        ev.put(("task_step", "I'm clicking Send")); time.sleep(.4); check("the step being done has the arrow", f"{arrow}  I'm clicking Send" in text(), text())
        ns["task_gate"].clear(); ns["PORTAL"]["pc_only"] = False; box.listen_confirm = lambda *a: None; ev.put(("task_confirm", ("I'm sending the email to Ms. Carter", False))); time.sleep(.6); check("asks plainly, on screen and aloud", "Okay if I do this?" in text() and said[-1] == "I'm sending the email to Ms. Carter. Shall I?", said); shot("n2.png")
        ui(lambda: box.answer_task(False)); ns["auto_running"] = False; box.voice_job = False
        # the dots
        ns["ear_ready"] = lambda: None; ns["EAR"]["running"] = True; ui(box.start_call, 1.2); EAR = ns["EAR"]
        def moves(sec=.8):
            seen = set(); e = time.time() + sec
            while time.time() < e:
                EAR["loud_at"] = time.time() if loud else 0; EAR["level"] = .5; got = []
                root.after(0, lambda: got.append(box.call_dots.coords(box.call_marks[0]))); time.sleep(.05); seen.add(tuple(got[0]) if got else None)
            seen.discard(None); return len(seen)
        loud = False; time.sleep(.3); a = moves(); loud = True; b = moves(); shot("n3.png"); loud = False; EAR["loud_at"] = 0; time.sleep(.6); c = moves()
        ns["ace_talking"] = lambda: True; loud = True; time.sleep(.3); d = moves(); ns["ace_talking"] = lambda: False; ns["CALL"]["muted"] = True; time.sleep(.2); m = moves()
        check("dots still when quiet, bounce while it hears you, still while it talks or is muted", a == 1 and b > 4 and c == 1 and d == 1 and m == 1, (a, b, c, d, m))
    except Exception:
        import traceback; check("ran through", False, traceback.format_exc())
    print("END", file=log, flush=True); os._exit(0)
Box = ns["AnswerBox"]; ns["box_ref"] = []; orig = Box.__init__
def init(self, *a, **k): orig(self, *a, **k); ns["box_ref"].append(self)
Box.__init__ = init
threading.Thread(target=drive, daemon=True).start(); ns["main"]()
