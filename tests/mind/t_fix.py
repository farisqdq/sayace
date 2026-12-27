
import os, time, threading, json, re
ns = {"__name__": "sa"}; exec(compile(open(os.environ.get("APP", r"Z:\home\user\screen-answer\screen_answer.pyw"), encoding="utf-8").read(), "screen_answer", "exec"), ns)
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
        e0 = time.time() + 30
        while time.time() < e0 and not ns["box_ref"]: time.sleep(.1)
        time.sleep(1.5); box = ns["box_ref"][0]; root = box.root; o = ns["options"]; busy = ns["busy"]
        o.update(voice_reply=True, calls=True, wake=False, safe=False, follow_up=False, quiet_until=0, my_voice=False, local_model="", connected_apps=True, apps_told=[], talk_model="haiku", claude_model="sonnet", job_ears=False, read_back=False)
        ns["provider"] = "claude"
        spoken = []; ns["speak"] = lambda t, rest=False: spoken.append(str(t)); ns["speech_ready"] = lambda: False
        def ui(f): done = threading.Event(); out = []; root.after(0, lambda: (out.append(f()), done.set())); done.wait(15); return out[0] if out else None
        def wait(f, sec=12):
            e = time.time() + sec
            while time.time() < e and not f(): time.sleep(.02)
            return f()
        def typed(t):
            def go(): box.open_chat(); box.chat_entry.delete(0, "end"); box.chat_entry.insert(0, t); box.chat_send()
            ui(go)
        texts = lambda: [str(i.get("text") or "") for i in box.chat_log]
        has = lambda part: any(part in t for t in texts())

        used = []
        class Warm:
            def __init__(s, name): s.name = name
            def ask(s, message, model, timeout, on=None):
                t = json.loads(message)["message"]["content"][0]["text"]; used.append((s.name, model, t)); time.sleep(.2)
                return {"result": "Answer to " + t.split("The user says: ")[1]}
            def rest(s): pass
        ns["claude_talk"] = Warm("warm"); ns["claude_once"] = Warm("once"); ns["claude_talk_ready"] = lambda: None
        def shot(name):
            os.system("")
            png = ns_grab()
            open(r"Z:\home\user\screen-answer\build\t\t_x_" + name + ".png", "wb").write(png)
        from PIL import ImageGrab
        def ns_grab():
            import io
            b = io.BytesIO(); ImageGrab.grab().save(b, "PNG"); return b.getvalue()
        G, C, S = "mcp__claude_ai_Gmail__", "mcp__claude_ai_Google_Calendar__", "mcp__claude_ai_Slack__"
        ALL = [G + "search_threads", G + "get_thread", G + "send_message", G + "create_draft", C + "list_events", C + "create_event", C + "delete_event"]
        world = {"runs": [], "sent": [], "plan": None, "read": None, "fail": False, "noresult": False}
        def lines(result, calls=(), error=False, results=True, report=True):
            out = [json.dumps({"type": "system", "subtype": "init", "mcp_servers": [{"name": "claude.ai Gmail", "status": "connected"}, {"name": "claude.ai Google Calendar", "status": "connected"}], "tools": ALL})]
            for n, (name, args) in enumerate(calls):
                out += [json.dumps({"type": "assistant", "message": {"content": [{"type": "tool_use", "id": str(n), "name": name, "input": args}]}})]
                if results: out += [json.dumps({"type": "user", "message": {"content": [{"type": "tool_result", "tool_use_id": str(n), "content": "ok"}]}})]
            return "\n".join(out + ([json.dumps({"type": "result", "result": result, "is_error": error})] if report else []))
        def apps_claude(prompt, extra, timeout, halt):
            world["runs"].append(prompt)
            if world["fail"]: return 1, "", "getaddrinfo ENOTFOUND api.anthropic.com"
            if prompt == "Say ok.": return 0, lines("ok"), ""
            if prompt.startswith("Do not call any tool"): return 0, lines("send_message(to, subject, body)"), ""
            if prompt.startswith("Call the tool"):
                name = prompt.split()[3]; args = json.loads(prompt.split("\n", 1)[1]); world["sent"].append((name, args))
                if world["noresult"]: return 1, lines("", [(name, args)], results=False, report=False), "socket hang up"
                return 0, lines("", [(name, args)]), ""
            if "plan exactly one action" in prompt: return 0, lines(world["plan"]), ""
            return 0, lines(world["read"]), ""
        ns["apps_claude"] = apps_claude
        def fresh():
            ns["APPS"].update(known=False, at=0, servers=[], tools=[], pending=None)
            if ns["APPS_FILE"].exists(): ns["APPS_FILE"].unlink()
        o.update(apps_told=[], voice_reply=True, chat_pos=None)
        tasks = []; real_start = box.start_task
        def rec_start(task, **k): tasks.append(task)
        # 1. ordinary "open the chat with Sam" request
        box.start_task = rec_start
        for n, said in enumerate(("open the chat with Sam on Discord", "show me the conversation with my boss")):
            ui(box.new_chat); tasks.clear(); typed(said)
            check("fix1 goes where it went before, not to old chats: " + said, wait(lambda: tasks == [said] or has("Answer to " + said), 8) and not has("find a chat") and not has("Opening"), (tasks, texts()))
        fresh(); world["fail"] = True; ui(box.new_chat); tasks.clear(); typed("do I have any new email")
        check("fix5 offline: the usual way, no Connect line", wait(lambda: tasks, 10) and not has("Connect Gmail") and not o["apps_told"], (tasks, texts(), o["apps_told"]))
        world["fail"] = False; world["read"] = json.dumps({"say": "Two new emails.", "details": "From Ann\nFrom Bo", "from": []})
        ui(box.new_chat); tasks.clear(); typed("do I have any new email")
        check("fix5 back online: Gmail is asked", wait(lambda: has("Two new emails."), 8) and not tasks and not has("Connect Gmail"), (tasks, texts()))
        box.start_task = real_start
        good = json.dumps({"action": {"tool": G + "send_message", "args": {"to": "sam.lee@x.example", "body": "I'm running late"}, "goes_to": ["sam.lee@x.example"], "will": "Email Sam that you are running late"}})
        world["plan"] = good; world["noresult"] = True; ui(box.new_chat); typed("email Sam that I'm running late"); wait(lambda: box.chat_waiting == "confirm", 8); typed("yes")
        check("fix6 no result: not called sent", wait(lambda: has("couldn't tell if it went through"), 8) and "Sent." not in texts(), texts()[-3:])
        world["noresult"] = False; wait(lambda: ns["BACK"]["running"] == 0, 5)
        ui(box.hide_chat); o["voice_reply"] = False
        world["read"] = json.dumps({"say": "You have one meeting, lunch with Sam at noon.", "details": "12:00 Lunch with Sam", "from": []})
        ui(box.new_chat); ui(box.hide_chat); ui(lambda: box.heard("what's on my calendar today"))
        check("fix8 spoken, Talks back off: the chat pops up with the answer", wait(lambda: has("12:00 Lunch") and box.side_open, 10), (box.side_open, texts()))
        o["voice_reply"] = True
        ui(box.new_chat); ui(box.hide_chat); ui(lambda: box.start_call()); time.sleep(1)
        say = lambda t: ui(lambda: box.call_said(ns["CALL"]["id"], t))
        keep = lambda: ns["CALL"].update(active=time.time())
        say("what's on my calendar today")
        check("fix8 in a call: the chat pops up with the answer", wait(lambda: has("12:00 Lunch") and box.side_open, 10), (box.side_open, texts()))
        time.sleep(1); shot("fix_call_calendar")
        ui(box.hide_chat); o["voice_reply"] = True
        keep(); say("make a spreadsheet of my monthly costs: rent 900, food 300")
        ns["run_claude"] = lambda *a, **k: (0, "Item,Cost\nRent,900\nFood,300", "")
        check("fix8 file ready pops up in the chat", wait(lambda: has("Your spreadsheet is ready") and box.side_open, 15), (box.side_open, texts()[-3:]))
        world["plan"] = good; world["sent"].clear(); keep()
        say("email Sam that I'm running late"); wait(lambda: box.chat_waiting == "confirm", 8); time.sleep(.5)
        say("what's the capital of France"); check("fix2 another question is answered while it waits", wait(lambda: has("Answer to what's the capital"), 8), texts()[-4:])
        time.sleep(1); say("Okay."); time.sleep(1.5)
        check("fix2 a later Okay sends nothing", not world["sent"] and box.chat_waiting == "confirm", (world["sent"], box.chat_waiting, texts()[-3:]))
        ui(lambda: box.answer_task(True)); check("fix2 the Allow button still sends it", wait(lambda: len(world["sent"]) == 1, 8), texts()[-3:]); wait(lambda: ns["BACK"]["running"] == 0, 5)
        world["sent"].clear(); ns["APP_YES_FOR"] = 2.0; ns["CALL_IDLE"] = 3.0; keep()
        say("email Sam that I'm running late"); wait(lambda: box.chat_waiting == "confirm", 8); time.sleep(3)
        say("sure"); time.sleep(1.5); check("fix2 a late yes sends nothing", not world["sent"], world["sent"])
        check("fix2 the call ends by itself with the question open", wait(lambda: not ns["CALL"]["on"], 14), ns["CALL"]["on"])
        ui(lambda: box.heard("sure")); time.sleep(1.5); check("fix2 sure after hanging up sends nothing", not world["sent"], world["sent"])
        ui(box.stop_task); wait(lambda: box.chat_waiting is None, 5)
        ns["APP_YES_FOR"] = 45.0; ns["CALL_IDLE"] = 30.0
        ui(box.new_chat); ui(lambda: box.start_call()); say("email Sam that I'm running late"); wait(lambda: box.chat_waiting == "confirm", 8); ui(box.end_call)
        ui(lambda: box.heard("yes")); time.sleep(1.5); check("fix2 hang up closes the spoken yes at once", not world["sent"], world["sent"])
        ui(box.stop_task); wait(lambda: box.chat_waiting is None, 5)
        ns["APP_ASK_FOR"] = 3.0; ui(box.new_chat); typed("email Sam that I'm running late"); wait(lambda: box.chat_waiting == "confirm", 8)
        check("fix2 the question closes by itself", wait(lambda: box.chat_waiting is None and has("I didn't get a yes"), 8) and ns["APPS"]["pending"] is None and not world["sent"], (box.chat_waiting, texts()[-2:]))
        ns["APP_ASK_FOR"] = 180.0
        C_ = C
        import datetime
        day = (datetime.date.today() + datetime.timedelta(days=2)).isoformat()
        found = json.dumps({"items": [{"id": "7f3k2a9q", "summary": "Coffee with Ben", "start": {"dateTime": day + "T15:00:00+01:00"}, "attendees": [{"email": "ben@x.example"}]}]})
        plain_lines = lines
        def with_events(result, calls=(), **k):
            out = plain_lines(result, calls, **k).split("\n")
            out.insert(1, json.dumps({"type": "assistant", "message": {"content": [{"type": "tool_use", "id": "ev", "name": C + "list_events", "input": {}}]}}))
            out.insert(2, json.dumps({"type": "user", "message": {"content": [{"type": "tool_result", "tool_use_id": "ev", "content": [{"type": "text", "text": found}]}]}}))
            return "\n".join(out)
        world["plan"] = json.dumps({"action": {"tool": C + "delete_event", "args": {"eventId": "7f3k2a9q"}, "will": "Delete it"}})
        old = ns["apps_claude"]
        ns["apps_claude"] = lambda prompt, extra, timeout, halt: (0, with_events(world["plan"]), "") if "plan exactly one action" in prompt else old(prompt, extra, timeout, halt)
        ui(box.new_chat); typed("cancel my meeting with Ben"); wait(lambda: box.chat_waiting == "confirm", 8); time.sleep(1.2); shot("fix_delete")
        q = str((box.chat_run or {}).get("confirm"))
        check("fix9 the delete question names the event and when", "Coffee with Ben" in q and "15:00" in q and "7f3k2a9q" not in q, q)
        typed("no"); time.sleep(.5)
    except Exception:
        import traceback; check("ran through", False, traceback.format_exc())
    print("%d/%d END" % (sum(ok), len(ok)), flush=True); os._exit(0)
Box = ns["AnswerBox"]; ns["box_ref"] = []; orig = Box.__init__
def init(self, *a, **k): orig(self, *a, **k); ns["box_ref"].append(self)
Box.__init__ = init
threading.Thread(target=drive, daemon=True).start(); ns["main"]()
