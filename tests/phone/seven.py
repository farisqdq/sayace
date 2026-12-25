import os, sys, time, threading, json
src = open(os.environ["APP"], encoding="utf-8").read()
ns = {"__name__": "sa"}; exec(compile(src, "screen_answer", "exec"), ns)
ns["extension_server"] = lambda: None; ns["launcher_watch"] = lambda: None; ns["PORTAL_URL"] = "http://127.0.0.1:8797"
OUT = r"Z:\opt\ace-rig\seven\t\\"
def put(name, what): open(OUT + name, "w").write(json.dumps(what, default=str))
def ask(name, sec=60):
    e = time.time() + sec
    while time.time() < e:
        if os.path.exists(OUT + name): time.sleep(.1); return True
        if os.path.exists(OUT + "p_end"): os._exit(0)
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
        LOOKS = ['{"store": "Home Depot", "date": "2026-12-24", "total": 42.1, "what": "plumbing parts"}']; ns["look_text"] = lambda q, png: LOOKS[0]
        ui(box.open_chat); time.sleep(.5); ui(box.connect_phone); wait(lambda: codes, 10); put("s_code", codes[0])
        wait(lambda: ns["load_phones"]()["phones"], 50); wait(lambda: ns["PORTAL"]["inside"], 60); time.sleep(1); put("s_in", 1)
        clip = ns["clipboard_text"]
        ask("p_paste", 40); wait(lambda: "hello from my phone" in str(clip()), 6); put("s_paste", clip())
        clip("the PC copied this\r\nsecond line"); time.sleep(.3); put("s_copied", 1); ask("p_copy", 40)
        real_private = ns["clip_private"]; ns["load_signins"] = lambda: {"school": {"user": "x", "secret": "hunter22pass"}}
        clip("hunter22pass"); time.sleep(.3); put("s_secret", real_private("hunter22pass")); ask("p_secret", 40)
        clip(""); time.sleep(.2); put("s_empty", 1); ask("p_empty", 40)
        # a receipt photographed on the phone
        ask("p_photo", 40); wait(lambda: ns["PORTAL"]["photo"], 15); time.sleep(.3); put("s_photo", 1); ask("p_receipt", 30)
        wait(lambda: ns["receipt_sheet"]().exists(), 10); time.sleep(.5); put("s_receipt", [ns["receipt_rows"](), [p.name for p in (ns["made_folder"]() / "Receipts").iterdir()][-1:]])
        # gone, and back: the PC is reached while the PIN is typed
        ask("p_gone", 40); wait(lambda: not ns["PORTAL"]["inside"], 60); put("s_gone", 1)
        ask("p_atpin", 60); wait(lambda: ns["PORTAL"]["link"] and ns["PORTAL"]["link"].open, 40); put("s_reached", [bool(ns["PORTAL"]["link"] and ns["PORTAL"]["link"].open), ns["PORTAL"]["inside"]])
        ask("p_wrong", 40); time.sleep(.5); put("s_wrong", ns["PORTAL"]["inside"]); ask("p_in", 60); put("s_done", ns["PORTAL"]["inside"])
        t = time.time(); ns["PORTAL"]["inside"] = True; ask("p_end", 40)
    except Exception:
        import traceback; put("s_error", traceback.format_exc()); time.sleep(3)
    os._exit(0)
Box = ns["AnswerBox"]; ns["box_ref"] = []; orig = Box.__init__
def init(self, *a, **k): orig(self, *a, **k); ns["box_ref"].append(self)
Box.__init__ = init
threading.Thread(target=drive, daemon=True).start(); ns["main"]()
