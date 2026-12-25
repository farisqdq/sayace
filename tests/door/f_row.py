# The settings row, on the Phone page.
import os, time, threading
ns = {"__name__": "sa"}; exec(compile(open(os.environ["APP"], encoding="utf-8").read(), "screen_answer", "exec"), ns)
for n in ("extension_server", "launcher_watch", "wake_watch", "follow_rename", "set_startup", "set_start_menu", "door_watch", "update_loop", "get_speech", "crash_worker"): ns[n] = lambda *a, **k: None
ns["find_claude"] = lambda *a, **k: "claude"; ns["claude_warm_ok"] = lambda: False
made = []; Box = ns["AnswerBox"]; orig = Box.__init__
def init(self, *a, **k): orig(self, *a, **k); made.append(self)
Box.__init__ = init
def drive():
    try:
        time.sleep(3); box = made[0]
        def ui(f): d = threading.Event(); box.root.after(0, lambda: (f(), d.set())); d.wait(15)
        def labels(w):
            out = []
            for c in w.winfo_children():
                if c.winfo_class() == "Label": out.append(c)
                out += labels(c)
            return out
        was = ns["options"]["phone_opens"]
        ui(lambda: (setattr(box, "settings_page", "Phone"), box.open_settings(), setattr(box, "settings_page", "Phone"), box.build_settings(), box.show())); time.sleep(2)
        found = []
        ui(lambda: found.extend(str(l.cget("text")) for l in labels(box.root) if "open Ace" in str(l.cget("text")) or "small helper" in str(l.cget("text"))))
        print("PASS row and hint shown" if len(found) >= 2 else "FAIL row and hint", was, found[:3], flush=True)
        ui(lambda: ns["ImageGrab"].grab().save(os.environ["APPDATA"] + "\\f_row.png"))
    except Exception:
        import traceback; print(traceback.format_exc())
    print("END", flush=True); os._exit(0)
threading.Thread(target=drive, daemon=True).start(); ns["main"]()
