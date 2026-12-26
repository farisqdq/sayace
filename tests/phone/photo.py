"""The PC's side of photo.js: the real app, linked to the page, says what it has after each step."""
import os, sys, time, threading, json
ns = {"__name__": "sa"}; exec(compile(open(os.environ["APP"], encoding="utf-8").read(), "screen_answer", "exec"), ns)
ns["extension_server"] = lambda: None; ns["launcher_watch"] = lambda: None; ns["door_watch"] = lambda *a, **k: None
ns["PORTAL_URL"] = "http://127.0.0.1:" + os.environ["PORT"]
OUT = os.environ["T_DIR"] + "\\"
def put(name, what):
    open(OUT + name + ".part", "w").write(json.dumps(what, default=str)); os.replace(OUT + name + ".part", OUT + name)
def asked(name): return os.path.exists(OUT + name)
def wait(f, s=10):
    e = time.time() + s
    while time.time() < e and not f(): time.sleep(.05)
    return f()
try: ns["PORTAL_FILE"].unlink()
except OSError: pass
codes = []; real = ns["qr_code"]; ns["qr_code"] = lambda t: (codes.append(t), real(t))[1]
def drive():
    try:
        wait(lambda: ns["box_ref"], 30); time.sleep(4); box = ns["box_ref"][0]; root = box.root; o = ns["options"]
        o.update(safe=False, portal=False, countdown=0, awake=True, names=True)
        ns["look_text"] = lambda q, png: "It is a cat."; opened = []; ns["os"].startfile = lambda p: opened.append(p)
        ui = lambda f: root.after(0, f); folder = ns["made_folder"]() / "From phone"
        for old in folder.glob("*.jpg"): old.unlink()
        ui(box.new_chat); time.sleep(.5); ui(box.connect_phone); wait(lambda: codes, 10); put("s_code", codes[0])
        step = 0
        def shot(name):
            root.update_idletasks(); ns["ImageGrab"].grab().save(OUT + name + ".png")
        while not asked("p_end") and time.time() < START + 170:
            time.sleep(.1)
            if asked("p_%d" % (step + 1)):
                step += 1; time.sleep(.6); log = [i for i in box.chat_log if i.get("photo")]
                marks = [t for t in box.chat_text.tag_names() if t.startswith("pick_photo")]
                put("s_%d" % step, {"photos": len(log), "files": [p.stat().st_size for p in sorted(folder.glob("*.jpg"))], "open": box.side_open,
                    "drawn": len(box.chat_text.image_names()), "clicks": len(marks), "text": box.chat_text.get("1.0", "end")[-300:], "inside": ns["PORTAL"]["inside"],
                    "you": [i.get("text") for i in box.chat_log if i["kind"] == "you"]})
                ui(lambda n=step: shot("pc%d" % n)); time.sleep(.5)
        if box.chat_log:  # gone from the disk: the chat still opens
            for old in folder.glob("*.jpg"): old.unlink()
            box.__dict__.get("chat_photos", {}).clear(); ui(box.show_chat); time.sleep(.6); put("s_gone", box.chat_text.get("1.0", "end")[-300:])
    except Exception:
        import traceback; put("s_error", traceback.format_exc())
    time.sleep(1); os._exit(0)
START = time.time(); Box = ns["AnswerBox"]; ns["box_ref"] = []; orig = Box.__init__
def init(self, *a, **k): orig(self, *a, **k); ns["box_ref"].append(self)
Box.__init__ = init
threading.Thread(target=drive, daemon=True).start(); ns["main"]()
