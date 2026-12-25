import os, sys, time, threading, json
src = open(r"Z:\opt\ace-rig\e41\n52.py", encoding="utf-8").read()
ns = {"__name__": "sa"}; exec(compile(src, "screen_answer", "exec"), ns)
ns["extension_server"] = lambda: None; ns["launcher_watch"] = lambda: None; ns["PORTAL_URL"] = "http://127.0.0.1:8795"
OUT = r"Z:\opt\ace-rig\six\t\\"
def put(name, what): open(OUT + name, "w").write(json.dumps(what, default=str))
def ask(name, sec=60):
    e = time.time() + sec
    while time.time() < e:
        if os.path.exists(OUT + name): time.sleep(.1); return True
        time.sleep(.05)
    return False
def wait(f, s=10):
    e = time.time() + s
    while time.time() < e and not f(): time.sleep(.05)
    return f()
try: ns["PORTAL_FILE"].unlink()
except OSError: pass
codes = []; real = ns["qr_code"]; ns["qr_code"] = lambda t: (codes.append(t), real(t))[1]
from pathlib import Path; home = Path(os.environ["USERPROFILE"]) / "Documents"; home.mkdir(exist_ok=True)
body = os.urandom(1_300_000); (home / "history essay six.docx").write_bytes(body)
def drive():
    try:
        time.sleep(4); wait(lambda: ns["box_ref"], 30); box = ns["box_ref"][0]; root = box.root
        for _ in range(60):
            try: root.after(0, lambda: None); break
            except RuntimeError: time.sleep(.5)
        time.sleep(1); o = ns["options"]; o.update(safe=False, portal=False, countdown=0, awake=True, names=True)
        ui = lambda f: root.after(0, f)
        jobs, clicks, looks, sent, awake = [], [], [], [], []
        box.start_task = lambda *a, **k: jobs.append(a[0]); ns["click_at"] = lambda x, y, *a, **k: clicks.append((x, y))
        def look(prompt, png): looks.append((prompt, len(png), ns["picture_type"](png))); return LOOK[0]
        LOOK = ["It adds five."]; ns["look_text"] = look
        ns["push_send"] = lambda address, title, text, tag: (sent.append((title, text, tag, address["endpoint"])), True)[1]
        realka = ns["keep_awake"]; ns["keep_awake"] = lambda w: (awake.append(bool(w)) if not awake or awake[-1] != bool(w) else None, realka(w))[1]
        tk = ns["tk"]; made = []
        def windows():   # things to point at, as another program would show them
            pass
        ns["short_text"] = lambda p, small=True: "Paris."
        put("s_awake0", list(awake)); ui(box.open_chat); time.sleep(.5); ui(box.connect_phone); wait(lambda: codes, 10); put("s_code", codes[0])
        wait(lambda: ns["load_phones"]()["phones"], 50); wait(lambda: ns["PORTAL"]["inside"], 60); time.sleep(1); put("s_in", [awake[-1:], ns["AWAKE"]["on"]])
        NAME = {"n": 'button "Five"', "own": False}; realthing = ns["thing_at"]; put("s_own", realthing(*[int(v) for v in (box.side.winfo_rootx() + 20, box.side.winfo_rooty() + 20)]) if getattr(box, "side", None) and box.side.winfo_viewable() else None)
        ns["thing_at"] = lambda x, y: (NAME["n"], NAME["own"])
        ask("p_click"); wait(lambda: clicks, 6); put("s_click", [clicks[:], ns["GHOST"]["at"], ns["portal_screens"]()[0]])
        ask("p_what"); wait(lambda: looks, 6); put("s_what", [looks[-1][0][-400:], looks[-1][2]])
        clicks.clear(); NAME["n"] = 'button "Pay now $20"'; put("s_pay", 1); ask("p_pay"); time.sleep(1.5); put("s_paid", clicks[:])
        NAME["n"] = 'button "Send message"'; put("s_send", 1); ask("p_send"); time.sleep(.5); n = len(clicks); put("s_sendwait", n); ask("p_allowed"); wait(lambda: clicks, 5); put("s_sent", clicks[:])
        clicks.clear(); put("s_swap", 1); ask("p_swap"); time.sleep(.6); NAME["n"] = 'button "Delete account"'; put("s_swapped", 1); ask("p_swapyes"); time.sleep(1.5); put("s_swapdone", clicks[:])
        NAME["own"] = True; ask("p_mine"); time.sleep(1.5); put("s_mine", clicks[:]); NAME.update(own=False, n='field "Name"')
        ask("p_here"); wait(lambda: jobs, 8); put("s_here", jobs[:]); jobs.clear()
        # photo
        LOOK[0] = "The answer to number 3 is 42."; ask("p_photo"); wait(lambda: ns["PORTAL"]["photo"], 15); time.sleep(.3); put("s_photo", [str(ns["PORTAL"]["photo"]), os.path.getsize(ns["PORTAL"]["photo"])])
        ask("p_ask"); wait(lambda: "photo" in looks[-1][0] and "number 3" in looks[-1][0], 8); put("s_asked", [looks[-1][0][-200:], looks[-1][1], jobs[:]])
        LOOK[0] = "JOB: Milk, eggs, bread"; ask("p_job"); wait(lambda: jobs, 10); put("s_job", jobs[:]); jobs.clear()
        # a file
        ask("p_file", 90); wait(lambda: ns["PORTAL"]["offer"], 8); put("s_file", bool(ns["PORTAL"]["offer"]))
        import hashlib; put("s_sum", hashlib.sha256(body).hexdigest())
        # the buzz
        ask("p_sub", 60); wait(lambda: ns["load_phones"]()["phones"][0].get("push"), 5); put("s_sub", [x.get("push") for x in ns["load_phones"]()["phones"]])
        ns["buzz"]("no", "no"); time.sleep(.5); a = len(sent); ask("p_hidden"); wait(lambda: not ns["PORTAL"]["looking"], 5); ns["buzz"]("Ace has a question", "Which one?"); time.sleep(.5); put("s_buzz", [a, sent[:]])
        # away, a question waits, back again
        ask("p_gone"); wait(lambda: not ns["PORTAL"]["inside"], 60); wait(lambda: not ns["AWAKE"]["on"], 8); put("s_gone", [ns["AWAKE"]["on"]])
        def pending(): box.chat_waiting = "confirm"; box.chat_run = {"confirm": ("Send the mail to Sam", 0), "ask": ""}
        ui(pending); ask("p_back", 90); put("s_done", ns["load_phones"]() and [list(p) for p in ns["load_phones"]()["phones"]])
        ask("p_end", 60)
    except Exception:
        import traceback; put("s_error", traceback.format_exc())
    os._exit(0)
Box = ns["AnswerBox"]; ns["box_ref"] = []; orig = Box.__init__
def init(self, *a, **k): orig(self, *a, **k); ns["box_ref"].append(self)
Box.__init__ = init
threading.Thread(target=drive, daemon=True).start(); ns["main"]()
