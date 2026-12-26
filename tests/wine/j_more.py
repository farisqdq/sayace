import os, sys, time, threading, subprocess, ctypes; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from j_lib import *

def drive(box):
    o = ns["options"]; grab = ns["grab_screen"]; area = (0, 0, 1280, 800); q = ns["quick_command"]
    bank = open_window("Account activity - Google Chrome", "#ff00ff", 60, 60, 400, 300)
    notes = open_window("Notes", "#00c800", 600, 200, 360, 280)
    web2 = open_window("News - Google Chrome", "#808080", 500, 520, 300, 200)
    front(notes.window)
    ns["private_is_browser"] = lambda program: program == "python.exe"
    # stand in for UI Automation only: the real private_address_bar, with its lock and its time limit, still runs
    shown = {bank.window: "secure.chase.com/web/accounts", web2.window: "news.example.com"}; delay = {"bank": .3, "other": .3}
    Reader = ns["_AddressReader"]
    def read(self):
        w = self.windows[0]; time.sleep(delay["bank"] if w == bank.window else delay["other"])
        self.address = shown.get(w, ""); self.typing = False
    Reader.read = read
    o["never_look"] = ["chase.com"]; ns["PRIVATE_ADDRESSES"].clear()
    c = count(grab(area), MAGENTA)
    check("sanity: one caller, the address is read and the bank page is hidden", c == 0, c)
    # 1: two pictures at once (the phone's thread and a job's thread)
    ns["PRIVATE_ADDRESSES"].clear(); time.sleep(.1); res = {}
    a = threading.Thread(target=lambda: res.__setitem__("a", count(grab(area), MAGENTA))); a.start(); time.sleep(.08)
    b = threading.Thread(target=lambda: res.__setitem__("b", count(grab(area), MAGENTA))); b.start(); a.join(8); b.join(8)
    check("two pictures at once: neither shows the bank page", res.get("a") == 0 and res.get("b") == 0, res)
    c = count(grab(area), MAGENTA)
    check("and the next picture within a second does not show it", c == 0, c)
    # 2: a click while another thread is reading the address
    time.sleep(1.2); ns["PRIVATE_ADDRESSES"].clear(); res = {}
    a = threading.Thread(target=lambda: res.__setitem__("a", ns["private_point"](200, 200))); a.start(); time.sleep(.08)
    b = threading.Thread(target=lambda: res.__setitem__("b", ns["private_point"](200, 200))); b.start(); a.join(8); b.join(8)
    check("two click checks at once: both refuse", res.get("a") == "Chase" and res.get("b") == "Chase", res)
    # 3: one slow browser window (0.9 s), one thread only
    time.sleep(1.5); ns["PRIVATE_ADDRESSES"].clear(); delay["other"] = .9; delay["bank"] = .05
    top(web2.window); ctypes.windll.user32.SetForegroundWindow(ctypes.c_void_p(web2.window)); time.sleep(.5)
    order = [e[0] for e in ns["private_windows"]()]
    print("   order: other browser before bank:", order.index(web2.window) < order.index(bank.window))
    time.sleep(1.5); ns["PRIVATE_ADDRESSES"].clear()
    c = count(grab(area), MAGENTA)
    check("another browser window that answers slowly does not uncover the bank page", c == 0, c)
    delay["other"] = .05; time.sleep(1.5)
    # 4: explorer-like: an untitled window of the same program (the taskbar)
    o["never_look"] = []
    two = subprocess.Popen([sys.executable, os.path.join(os.path.dirname(os.path.abspath(__file__)), "j_folder.py"), "Downloads - File Explorer"]); running.append(two); two.log = ""; two.title = "x"
    time.sleep(2.5)
    r = grab(area); before = count(r, (0, 0, 255))
    o["never_look"] = ["File Explorer"]
    r = grab(area); after = count(r, (0, 0, 255))
    check("an app entry that matches one window's title leaves that program's untitled bar visible", before > 50000 and after > before * .9, (before, after))
    w = u.FindWindowW(None, "Downloads - File Explorer")
    print("   click on the untitled bar:", repr(ns["private_point"](640, 770)))
    two.terminate(); time.sleep(.5)
    # 5: the user's own command to close a private app
    o["never_look"] = ["Secretapp"]
    app = open_window("Secretapp", "#ff00ff", 700, 500, 250, 150); front(app.window); ns["outside_window"]["handle"] = app.window
    print("   close secretapp ->", repr(q("close secretapp")))
    print("   close this window ->", repr(q("close this window")))
    a = q("press alt f4"); time.sleep(.5)
    check("the user's own command closes a private app", app.poll() is not None or not u.IsWindowVisible(ctypes.c_void_p(app.window)), a)
    print("   minimize this ->", repr(q("minimize this")), "iconic", u.IsIconic(ctypes.c_void_p(app.window)))
    # 6: phrases
    o["never_look"] = []
    for said in ("never look at chase.com again", "never look at this app again", "don't ever look at this site again",
                 "never ever look at my secretapp again", "never look at chase"):
        r = ns["never_command"](said); print("   %r -> %r  list=%r" % (said, r, o["never_look"]))
    check("'never look at chase.com again' adds it", "chase.com" in o["never_look"], o["never_look"])
    # 7: 'this site' on a bank's sign-in subdomain
    o["never_look"] = []; ns["PRIVATE_ADDRESSES"].clear(); shown[bank.window] = "secure.bankofamerica.com/login/sign-in"
    front(bank.window); ns["outside_window"]["handle"] = bank.window
    print("   never look at this site ->", repr(q("never look at this site")), o["never_look"])
    shown[bank.window] = "www.bankofamerica.com/accounts"; ns["PRIVATE_ADDRESSES"].clear(); front(notes.window); top(bank.window); time.sleep(.4)
    c = count(grab(area), MAGENTA)
    check("after 'never look at this site', the same bank's other host is hidden too", c == 0, c)
    # 8: Add banks and the real sign-in hosts
    o["never_look"] = []; ns["private_add_banks"]()
    print("   list size", len(o["never_look"]))
    for url in ("https://secure.royalbank.com/statics/login-service-ui/index", "https://www1.royalbank.com/cgi-bin/rbaccess/rbunxcgi",
                "https://connexion-mabanque.bnpparibas/login", "https://mabanque.bnpparibas/fr/connexion"):
        print("   ", url, "->", repr(ns["private_address"](url)))
    check("Add banks covers RBC's sign-in page", ns["private_address"]("https://secure.royalbank.com/x") != "")
    # 9: copied on a private page, then switched away before the once-a-second look
    o["never_look"] = ["chase.com"]; ns["PRIVATE_ADDRESSES"].clear(); shown[bank.window] = "secure.chase.com/x"
    ns["CLIPS"].clear(); box.clip_due = time.time() + 30; box.clip_seen = ns["user32"].GetClipboardSequenceNumber()
    front(bank.window)
    ns["clipboard_text"]("ACCOUNT 000123456789")   # (the owner is a window with no title, as a browser's is)
    front(notes.window); time.sleep(.2)
    box.watch_clipboard()
    check("copied on a private page and switched within a second: not kept", not any("123456789" in c for c in ns["CLIPS"]), ns["CLIPS"])
    # 10: rewrite of a selection, the tab changes to the bank while the AI is thinking
    shown[bank.window] = "docs.example.com/x"; ns["PRIVATE_ADDRESSES"].clear(); front(bank.window); time.sleep(.2)
    pressed = []
    def key(vk, ctrl=False):
        pressed.append(chr(vk) if ctrl else vk)
        if ctrl and vk == 0x43: ns["clipboard_text"]("some words")
    ns["press_key"] = key
    def think(*a, **k):
        shown[bank.window] = "secure.chase.com/pay"; u.SetForegroundWindow(bank.window); time.sleep(1.3); return "rewritten"
    ns["short_text"] = think
    ns["selection_worker"]("shorten this", "change", bank.window, "typed", "")
    check("nothing is pasted into a page that became private meanwhile", "V" not in pressed, pressed)

start(drive)
