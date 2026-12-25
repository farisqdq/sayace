"""Full pass over the app under Wine. Every line is PASS or FAIL."""
import io, os, threading, time
W = "Z:\\opt\\ace-rig\\win\\"
os.environ["PATH"] = W + "fakebin;" + os.environ["PATH"]
def fake(lines): open(W + "fakebin\\claude.bat", "w").write("@echo off\n" + "".join(f"echo {l}\n" if l else "echo.\n" for l in lines))
fake(["C) Mars", "", "Mars looks red because of iron oxide."])
log = open(W + "full.log", "w")
def check(name, ok, detail=""): print("PASS" if ok else "FAIL", name, detail if not ok else "", file=log, flush=True)
src = open(r"Z:\home\user\sayace\screen_answer.pyw", encoding="utf-8").read()
ns = {"__name__": "app"}
exec(compile(src, "screen_answer", "exec"), ns)
holder = {}
class Box(ns["AnswerBox"]):
    def __init__(self):
        super().__init__(); holder["box"] = self
ns["AnswerBox"] = Box
def drive():
    try:
        from PIL import Image
        time.sleep(7); box = holder["box"]; ev = ns["events"]; u = ns["user32"]; opt = ns["options"]
        def text(): return box.text.get("1.0", "end").strip()
        def ui(fn, wait=1.0): box.root.after(0, fn); time.sleep(wait)
        def settle():
            time.sleep(1.5)
            for _ in range(160):
                time.sleep(0.5)
                if not ns["busy"].is_set() and "Thinking" not in text(): break
            time.sleep(0.8)
        def geo():
            if ns["notch_mode"] and box.shape: return "%dx%d+%d+%d" % tuple(box.shape)
            return box.root.winfo_geometry()
        check("first run shows the welcome, open", box.expanded and "Welcome" in text(), text()[:40])
        check("welcome is remembered", opt["welcomed"] and '"welcomed": true' in ns["SETTINGS_FILE"].read_text())
        check("opacity is 90%", abs(float(box.root.attributes("-alpha")) - 0.9) < 0.02, box.root.attributes("-alpha"))
        box.hold_until = 0; u.SetCursorPos(200, 600); time.sleep(1.8)
        check("shrinks to the pill when the mouse is away", not box.expanded and geo().startswith("88x22"), geo())
        u.SetCursorPos(640, 8); time.sleep(1.6)
        check("opens on hover, centered", box.expanded and "+430+0" in geo(), geo())
        u.SetCursorPos(640, 60)
        ui(lambda: box.crossfade(box.open_settings), 1.4)
        check("settings opens to full size, fully visible again", geo().startswith("700x538") and abs(float(box.root.attributes("-alpha")) - 0.9) < 0.02, (geo(), box.root.attributes("-alpha")))
        def lines(w): return [c for c in w.winfo_children() if len(c.winfo_children()) >= 2 and c.winfo_children()[0].winfo_class() == "Frame" and c.winfo_children()[0].winfo_children() and c.winfo_children()[0].winfo_children()[0].winfo_class() == "Label"] + [x for c in w.winfo_children() for x in lines(c)]
        rows = 0
        for p in box.SETTINGS_PAGES:
            ui(lambda p=p: (setattr(box, "settings_page", p), box.build_settings()), 0.4)
            rows += len(lines(box.settings_rows))
        ui(lambda: (setattr(box, "settings_page", "AI"), box.build_settings()), 0.4)
        check(f"settings has all {68} rows across its pages", rows == 69, rows)
        ui(lambda: box.crossfade(box.close_settings), 1.4); check("settings closes back to the answer", box.view == "answer" and geo().startswith("420x"), geo())
        for place, x in (("left", "+48+0"), ("right", "+1144+0"), ("center", "+596+0")):
            opt["place"] = place; ui(lambda: box.collapse(by_hand=True), 1.3)
            check(f"pill position {place}", geo().endswith(x), geo())
        u.SetCursorPos(640, 60)
        ev.put(("ask", None)); settle()
        check("answer hotkey answers (Claude first)", text().startswith("C) Mars") and box.last_who == "claude", text()[:60])
        check("answer line white, reasoning grey", "rest" in box.text.tag_names("3.0") and "rest" not in box.text.tag_names("1.0"))
        check("history has 1 answer", len(box.history) == 1)
        open(W + "fakebin\\claude.bat", "w").write("@echo off\necho FOLLOW\nfindstr \"^\"\nexit /b 0\n")  # echoes the prompt it was sent
        ui(lambda: (box.entry.focus_force(), box.entry_focus(), box.entry.insert(0, "why is it red"), box.entry_send()), 0.1); settle()
        check("typed follow-up is sent with the earlier answer", len(box.history) == 2 and len(text()) > 5, text()[:80])
        ui(lambda: box.follow_up("Give only the final answer, as short as possible."), 0.1); settle()
        check("Shorter asks again", len(box.history) == 3, len(box.history))
        ui(box.copy_answer, 0.6); check("Copy puts the answer on the clipboard", box.root.clipboard_get()[:15] == text()[:15])
        ui(lambda: box.browse(-1), 0.6); check("Older shows the previous answer", box.history_at == 1 and text() == box.history[1])
        ui(lambda: box.browse(1), 0.6)
        fake(["AREA OK"]); opt["pick_area"] = True
        ev.put(("ask", None)); time.sleep(1.5); check("area picker appears", box.picking is not None)
        class E: pass
        def drag():
            press, move, release, done = box.pick_handlers
            a = E(); a.x, a.y = 100, 200; press(a); b = E(); b.x, b.y = 700, 500; move(b); release(b)
        ui(drag, 0.1); settle()
        size = Image.open(io.BytesIO(box.last_png)).size
        check("only the dragged area is sent", size == (600, 300) and text().startswith("AREA OK"), (size, text()[:20]))
        opt["pick_area"] = False
        fake(["C) Mars"]); ev.put(("ask", None)); settle()
        ui(box.second_opinion, 0.1); settle()
        check("second opinion asks Gemini", box.last_who == "gemini" and "Gemini says:" in text(), text()[:120])
        check("usage counter counts both", "Claude" in ns["usage_line"]() and "Gemini" in ns["usage_line"](), ns["usage_line"]())
        for mode in ("translate", "answer"):
            opt["mode"] = mode
        tasks = {m: (opt.__setitem__("mode", m), ns["hot_task"]())[1] for m in ("translate", "answer")}; check("modes switch the prompt", "into English" in tasks["translate"] and "Find the question" in tasks["answer"] and "Today is" in tasks["answer"], tasks)
        opt["note"] = "Answer in French."; check("extra instructions are added", "Answer in French." in ns["hot_task"]()); opt["note"] = ""
        os.environ["PATH"] = os.environ["PATH"].replace(W + "fakebin;", "")
        ns["provider"] = "claude"; ev.put(("ask", None)); settle()
        check("Claude only, not installed: clear message", "not installed" in text(), text()[:60])
        ns["provider"] = "auto"; ev.put(("ask", None)); settle()
        check("falls back to Gemini when Claude is missing", box.last_who == "gemini" and len(text()) > 3 and "Gemini answered this one" in text() and box.grip.cget("text") == "Gemini", text()[-120:])
        ui(lambda: ev.put(("toggle_notch", None)), 3.5); check("box style", not ns["notch_mode"] and geo().startswith("420x320"), geo())
        ui(box.open_settings, 1.0); check("box style settings size", geo().startswith("700x538"), geo())
        ui(box.close_settings, 0.6); ui(lambda: ev.put(("toggle_notch", None)), 4.5); check("back to notch", ns["notch_mode"] and "+430+0" in geo(), geo())
        opt["review"] = True; u.SetCursorPos(400, 400); time.sleep(0.3)
        t0 = time.time(); ev.put(("auto", None)); time.sleep(3)
        while ns["auto_running"] and time.time() - t0 < 200: time.sleep(0.5)
        time.sleep(1.5)
        check("auto with review: page 1 answered, waits for Submit now", box.pending_submit is not None and "Answered 3 questions" in text(), text()[:80])
        ui(box.submit_now, 2.5); opt["review"] = False
        t0 = time.time(); ev.put(("auto", None)); time.sleep(3)
        while ns["auto_running"] and time.time() - t0 < 200: time.sleep(0.5)
        time.sleep(1.5)
        check("auto: page 2 answered and submitted", "pressed the submit button" in text() and "Answered 3 questions" in text(), text()[:200])
        check("run log written", ns["AUTO_LOG"].exists() and "Tokyo" in ns["AUTO_LOG"].read_text(encoding="utf-8"))
        errors = ns["ERROR_LOG"].read_text(encoding="utf-8") if ns["ERROR_LOG"].exists() else ""
        check("no errors logged by this version", f"v{ns['APP_VERSION']}" not in errors, errors[-400:])
    except Exception:
        import traceback; print("FAIL driver crashed", traceback.format_exc(), file=log, flush=True)
    ns["events"].put(("quit", None)); print("END", file=log, flush=True)
threading.Thread(target=drive, daemon=True).start()
ns["main"]()
