# the reviewer's findings, one check or more each (J_PART picks a half)
import os, sys, time, threading, subprocess, ctypes; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from j_lib import *

def drive(box):
    o = ns["options"]; grab = ns["grab_screen"]; area = (0, 0, 1280, 800); q = ns["quick_command"]
    bank = open_window("Account activity - Google Chrome", "#ff00ff", 60, 60, 400, 300)
    notes = open_window("Notes", "#00c800", 600, 200, 360, 280)
    web2 = open_window("News - Google Chrome", "#808080", 500, 520, 300, 200)
    front(notes.window)
    real_is = ns["private_is_browser"]
    ns["private_is_browser"] = lambda program: program == "python.exe"
    shown = {bank.window: "secure.chase.com/web/accounts", web2.window: "news.example.com"}
    delay = {"bank": .3, "other": .3}; broken = set()
    def read(self):  # stands in for UI Automation only: the sharing, the waiting and the cache are the real ones
        w = self.windows[0]; time.sleep(delay["bank"] if w == bank.window else delay["other"])
        self.address = shown.get(w, ""); self.typing = False
        if w in broken: self.address = ""; self.error = "no address bar"
    ns["_AddressReader"].read = read
    fresh = lambda: ns["PRIVATE_ADDRESSES"].clear()
    if os.environ.get("J_PART", "a") == "a":
        o["never_look"] = ["chase.com"]; fresh(); time.sleep(.5)
        # 1
        fresh(); time.sleep(.1); res = {}
        a = threading.Thread(target=lambda: res.__setitem__("a", count(grab(area), MAGENTA))); a.start(); time.sleep(.08)
        b = threading.Thread(target=lambda: res.__setitem__("b", count(grab(area), MAGENTA))); b.start(); a.join(8); b.join(8)
        check("two pictures at once: neither shows the bank page", res.get("a") == 0 and res.get("b") == 0, res)
        check("nor the next one", count(grab(area), MAGENTA) == 0)
        time.sleep(1.2); fresh(); res = {}
        a = threading.Thread(target=lambda: res.__setitem__("a", ns["private_point"](200, 200))); a.start(); time.sleep(.08)
        b = threading.Thread(target=lambda: res.__setitem__("b", ns["private_point"](200, 200))); b.start(); a.join(8); b.join(8)
        check("two click checks at once: both refuse", res == {"a": "Chase", "b": "Chase"}, res)
        time.sleep(1.5); fresh(); delay.update(bank=2.0)
        t = time.perf_counter(); p = ns["private_point"](200, 200); took = time.perf_counter() - t
        check("a browser that does not answer in time: its window is private, and nothing is kept for it",
              p == "?" and took < 1.8 and not any(k[0] == bank.window for k in ns["PRIVATE_ADDRESSES"]), (p, took))
        t = time.perf_counter(); c = count(grab(area), MAGENTA); took = time.perf_counter() - t
        check("and it is not in the picture", c == 0, (c, took))
        check("the refusal says it could not check", ns["private_says"](p).startswith("I couldn't check"), ns["private_says"](p))
        time.sleep(3); fresh(); delay.update(bank=.05, other=.9)
        for n in range(3):
            c = count(grab(area), MAGENTA)
            check("another browser window answering slowly does not uncover the bank page (%d)" % n, c == 0, c)
        time.sleep(1.5); fresh(); first = ns["private_point"](650, 620); time.sleep(.5); then = ns["private_point"](650, 620)
        check("a slow window is private until its address comes, then judged by it", (first, then) == ("?", ""), (first, then))
        time.sleep(1.5); fresh(); delay.update(other=.05); broken.add(web2.window)
        check("a bar that was looked at and cannot be read: the title decides", ns["private_point"](650, 620) == "", ns["private_point"](650, 620))
        broken.clear()
        # 3
        for url, want in (("secure.bankofamerica.com/login", "bankofamerica.com"), ("secure05b.chase.com/x", "chase.com"),
                          ("online.hsbc.co.uk/x", "hsbc.co.uk"), ("mail.google.com/mail", "mail.google.com")):
            o["never_look"] = []; fresh(); shown[bank.window] = url
            front(bank.window); ns["outside_window"]["handle"] = bank.window
            said = q("never look at this site")
            check("'this site' on %s adds %s" % (url, want), o["never_look"] == [want], (said, o["never_look"]))
        o["never_look"] = ["bankofamerica.com"]; fresh(); shown[bank.window] = "www.bankofamerica.com/accounts"
        check("the same bank's other host is hidden", count(grab(area), MAGENTA) == 0)
        # 5
        o["never_look"] = ["chase.com"]; fresh(); shown[bank.window] = "secure.chase.com/x"
        front(notes.window); time.sleep(1.6); ns["CLIPS"].clear(); box.clip_due = time.time() + 60
        box.clip_seen = ns["user32"].GetClipboardSequenceNumber()
        front(bank.window); ns["clipboard_text"]("ACCOUNT 000123456789"); front(notes.window); time.sleep(.2)
        ui(box.watch_clipboard) if "ui" in globals() else box.watch_clipboard()
        check("copied on a private page and switched away at once: not kept, not sendable",
              not ns["CLIPS"] and ns["private_clipboard"](), ns["CLIPS"])
        time.sleep(1.8); ns["clipboard_text"]("a shopping list"); time.sleep(.5); box.watch_clipboard()
        check("a later copy elsewhere is kept as before", ns["CLIPS"] == ["a shopping list"] and not ns["private_clipboard"](), ns["CLIPS"])
        # the page under a rewrite of a selection becomes private while the AI is thinking
        shown[bank.window] = "docs.example.com/x"; fresh(); front(bank.window); time.sleep(.2)
        pressed = []
        def key(vk, ctrl=False):
            pressed.append(vk)
            if vk == 0x43: ns["clipboard_text"]("some words")
        real_key = ns["press_key"]; ns["press_key"] = key
        def think(*a, **k):
            shown[bank.window] = "secure.chase.com/pay"; u.SetForegroundWindow(bank.window); time.sleep(1.3); return "rewritten"
        ns["short_text"] = think
        ns["selection_worker"]("shorten this", "change", bank.window, "typed", ""); ns["press_key"] = real_key
        check("nothing is pasted into a page that became private meanwhile", pressed == [0x43], pressed)
        o["never_look"] = []; time.sleep(.6)
        check("list empty: the watch ends", not ns["PRIVATE_CLIP"]["thread"].is_alive())
    else:
        ns["private_is_browser"] = real_is
        o["never_look"] = ["chase.com"]
        # 2
        told = []; real_put = ns["events"].put
        ns["events"].put = lambda item, *a: (told.append(item) if item[0] == "pc_note" else real_put(item, *a))
        real_grab = ns["ImageGrab"].grab
        def locked(*a, **k): raise OSError("screen grab failed")
        ns["ImageGrab"].grab = locked; ns["PRIVATE_TOLD"]["broke"] = False
        try: grab(area); raised = False
        except OSError: raised = True
        check("PC locked: the picture fails as before, no note", raised and not told, (raised, told))
        class Eye:
            def take(self, a, s): raise OSError("the screen cannot be seen now")
        try: ns["private_take"](Eye(), area, (320, 200)); raised = False
        except OSError: raised = True
        check("PC locked, phone: the same", raised and not told, (raised, told))
        ns["ImageGrab"].grab = real_grab
        keep = ns["private_windows"]
        ns["private_windows"] = lambda: (_ for _ in ()).throw(OSError("x"))
        r = grab(area); grab(area); ns["private_windows"] = keep
        check("a listing failure is still black and told once", r.getbbox() is None or count(r, (0, 0, 0)) > 1280 * 800 - 4000 and len(told) == 1, len(told))
        ns["events"].put = real_put; ns["PRIVATE_TOLD"]["broke"] = False
        # 8: a screen that still shows what was there before the window was raised over the private one
        o["never_look"] = ["Secretbank"]
        sb = open_window("Secretbank - card", "#ff00ff", 100, 420, 300, 220); cover = open_window("Cover", "#0000ff", 700, 420, 340, 260)
        front(sb.window); CARD = (100, 420, 400, 640)
        stale = real_grab(bbox=area, all_screens=True)
        move(cover.window, 80, 400); top(cover.window)
        ns["ImageGrab"].grab = lambda *a, **k: stale.copy()
        t = time.perf_counter(); r = grab(area); took = time.perf_counter() - t
        eye = ns["private_take"]
        ns["ImageGrab"].grab = real_grab
        # (the stale picture was given for longer than a window takes to draw: what matters is the first moment)
        ns["PRIVATE_OVER"].clear(); calls = []
        def late(*a, **k):
            calls.append(time.time()); return stale.copy() if time.time() - calls[0] < .2 else real_grab(*a, **k)
        ns["ImageGrab"].grab = late; time.sleep(.6)
        r = grab(area); ns["ImageGrab"].grab = real_grab
        check("a window raised over a private one but not drawn yet: nothing private in the picture", count(r, MAGENTA, CARD) == 0, count(r, MAGENTA, CARD))
        check("and the normal window shows once it has been there a moment", count(r, BLUE) > 340 * 260 * .9, count(r, BLUE))
        t = time.perf_counter(); r = grab(area); took = time.perf_counter() - t
        check("the next picture does not wait again", took < .25 and count(r, BLUE) > 340 * 260 * .9, took)
        class Still:
            def take(self, a, s): return stale.tobytes("raw", "BGRX")
        ns["PRIVATE_OVER"].clear()
        t = time.perf_counter(); raw = ns["private_take"](Still(), area, (1280, 800)); took = time.perf_counter() - t
        pic = ns["Image"].frombuffer("RGB", (1280, 800), raw, "raw", "BGRX", 0, 1)
        check("phone: no wait, the place stays black until the window has settled", count(pic, MAGENTA, CARD) == 0 and took < .25, (count(pic, MAGENTA, CARD), took))
        cover.terminate(); sb.terminate(); time.sleep(.8)
        # 7
        two = subprocess.Popen([sys.executable, os.path.join(os.path.dirname(os.path.abspath(__file__)), "j_two.py"), "Downloads - File Explorer"])
        two.log = ""; two.title = "x"; running.append(two); time.sleep(2.5)
        o["never_look"] = []; r = grab(area); bar, pop = count(r, BLUE), count(r, (0, 255, 255))
        o["never_look"] = ["File Explorer"]; r = grab(area)
        check("the program's untitled bar away from the window stays visible and clickable",
              bar > 50000 and count(r, BLUE) > bar * .9 and ns["private_point"](640, 770) == "", (bar, count(r, BLUE)))
        check("its untitled popup over the window is private too", pop > 5000 and count(r, (0, 255, 255)) == 0 and count(r, MAGENTA, (40, 40, 340, 240)) == 0,
              (pop, count(r, (0, 255, 255))))
        two.terminate(); time.sleep(.5)
        # 6
        o["never_look"] = ["Secretapp"]
        app = open_window("Secretapp", "#ff00ff", 700, 500, 250, 150); front(app.window); ns["outside_window"]["handle"] = app.window
        check("keys for a job are still refused there", ns["press_keys"]("alt+f4") is False and ns["press_keys"]("ctrl+w") is False
              and app.poll() is None)
        check("other keys by the user's command are still refused", q("press ctrl a") == ns["PRIVATE_LEFT"], q("press ctrl a"))
        check("the user's own ctrl w goes through", q("press ctrl w") == "Done.")
        said = q("press alt f4"); time.sleep(.8)
        check("the user's own alt f4 closes a private app", said == "Done." and (app.poll() is not None or not u.IsWindowVisible(ctypes.c_void_p(app.window))), said)

start(drive)
