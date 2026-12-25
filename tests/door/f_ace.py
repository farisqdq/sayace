# The Ace that the door starts in the end-to-end test: the real app and its real main(), with the outside world faked.
import os, sys, time, json, threading, traceback
D = os.environ["F_DIR"]
def log(*what):
    with open(D + "\\ace.log", "a", encoding="utf-8") as f:
        f.write("%.2f " % time.time() + " ".join(str(w) for w in what) + "\n")
try:
    log("start", os.getpid(), os.environ.get("ACE_BY_PHONE"), sys.executable)
    ns = {"__name__": "sa"}
    exec(compile(open(os.environ["APP"], encoding="utf-8").read(), "screen_answer", "exec"), ns)
    for n in ("extension_server", "launcher_watch", "wake_watch", "update_loop", "follow_rename", "get_speech", "installed_apps",
              "crash_worker", "claude_watch", "extension_keep_awake", "claude_talk_ready", "ear_warm", "set_start_menu",
              "set_startup", "voice_forget"):
        ns[n] = lambda *a, **k: None
    ns["find_claude"] = lambda *a, **k: "claude"; ns["claude_warm_ok"] = lambda: False
    ns["speech_ready"] = lambda: False
    ns["PORTAL_URL"] = os.environ["F_URL"]
    ns["DOOR_TIMES"].update(json.loads(os.environ["F_TIMES"]))
    ns["capture_png"] = lambda *a, **k: (ns["blank_png"](), None)
    real = ns["phone_session"]
    def session(device):
        log("phone at the door")
        real(device)
    ns["phone_session"] = session
    Box = ns["AnswerBox"]; made = []; orig = Box.__init__
    def init(self, *a, **k):
        orig(self, *a, **k); made.append(self)
    Box.__init__ = init
    def watch():
        while not made: time.sleep(.2)
        box = made[0]; told = set()
        def ui(f):
            done = threading.Event(); box.root.after(0, lambda: (f(), done.set())); done.wait(10)
        def look():
            said = [i.get("text") for i in box.chat_log]
            if "Your phone opened me." in said and "said" not in told:
                told.add("said")
                log("said: Your phone opened me.", "expanded", box.expanded, "chat", bool(box.chat_window_open()) if hasattr(box, "chat_window_open") else "",
                    "toplevels", sum(1 for w in box.root.winfo_children() if w.winfo_class() == "Toplevel" and w.winfo_ismapped()))
            if ns["PORTAL"]["inside"] and "in" not in told:
                told.add("in"); log("phone is in", "door", ns["door_running"](), ns["DOOR"]["ok"])
        shown = False
        while True:
            time.sleep(.3)
            try: ui(look)
            except Exception: log(traceback.format_exc())
            if os.path.exists(D + "\\quit") and not shown:
                os.remove(D + "\\quit"); shown = True
                log("quit asked")
                ui(lambda: ns["events"].put(("quit", None)))
    threading.Thread(target=watch, daemon=True).start()
    import atexit
    exit_ = os._exit
    ns["main"]()
    log("main ended")
except BaseException:
    log(traceback.format_exc())
os._exit(0)
