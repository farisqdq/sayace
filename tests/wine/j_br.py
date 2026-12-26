import os, sys, random; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from j_lib import *

def drive(box):
    o = ns["options"]; grab = ns["grab_screen"]; area = (0, 0, 1280, 800)
    NO = ns["PRIVATE_NO"]
    # the real address-bar reader on a real window: under Wine there is no browser, so it must come back empty, not break
    plain = open_window("Plain", "#0000ff", 50, 500, 200, 150)
    t = time.perf_counter(); r = ns["private_address_bar"](plain.window); took = time.perf_counter() - t
    check("the real address reader comes back empty from a window with no address bar", r == ("", False) and took < 1.0, (r, took))
    # stand-ins: python.exe counts as a browser, and the address bar "shows" what the table says
    web = open_window("Log in - Google Chrome", "#ff00ff", 60, 60, 400, 300)
    note = open_window("Notes", "#00c800", 600, 200, 360, 280)
    shown = {web.window: "secure.chase.com/web/auth"}; reads = []
    ns["private_is_browser"] = lambda program: program == "python.exe"
    def bar(window, title=""):
        reads.append(window); return shown.get(window, ""), False
    ns["private_address_bar"] = bar
    front(note.window)
    o["never_look"] = ["chase.com"]; ns["PRIVATE_ADDRESSES"].clear()
    p = grab(area)
    check("browser window on a private address is blacked out", count(p, MAGENTA) == 0 and count(p, GREEN) > 50000, (count(p, MAGENTA), count(p, GREEN)))
    n = len([w for w in reads if w == web.window]); grab(area); grab(area)
    check("the address is kept for a second", len([w for w in reads if w == web.window]) <= n + 1, (n, reads))
    time.sleep(1.1); n = len(reads); grab(area)
    check("and read again after a second", len(reads) > n)
    shown[web.window] = "google.com/search?q=chase.com"; time.sleep(1.6); grab(area); time.sleep(.7)
    check("chase.com in the query of another site is shown", count(grab(area), MAGENTA) > 50000)
    shown[web.window] = "chase.com"; time.sleep(1.6)
    check("moving to the private site hides it again", count(grab(area), MAGENTA) == 0)
    web2 = open_window("Chase Online - Google Chrome", "#ff00ff", 300, 420, 300, 200)
    front(note.window); time.sleep(.3)
    check("address cannot be read: the title decides", count(grab(area), MAGENTA) == 0)
    front(web.window); ns["outside_window"]["handle"] = web.window
    check("asking about it names the site", ns["quick_command"]("what is on my screen") == "I don't look at Chase. It's on your never look list.")
    check("keys refused while it is in front", ns["press_keys"]("Ctrl+A") is False and ns["private_act"](ns["ScreenDevice"](area), "key", "Enter", None) == NO)
    o["never_look"] = []
    a = ns["quick_command"]("never look at this site")
    check("never look at this site takes the host from the address bar", o["never_look"] == ["secure.chase.com"] or o["never_look"] == ["chase.com"], (a, o["never_look"]))
    shown[web.window] = ""; o["never_look"] = []; ns["PRIVATE_ADDRESSES"].clear()
    a = ns["quick_command"]("never look at this site")
    check("unreadable address: asks for the site's name", "Say the site's name" in a and not o["never_look"], a)
    # pages of a browser Ace drives itself (stand-in for the DevTools connection)
    calls = []
    class Fake(ns["Browser"]):
        def __init__(self): self.real = False; self.href = "https://www.chase.com/a"
        def call(self, method, **params):
            calls.append(method)
            if method == "Runtime.evaluate" and params.get("expression", "").startswith("location.href + '\\n'"):
                return {"result": {"value": self.href + "\nTitle"}}
            if method == "Runtime.evaluate": return {"result": {"value": [800, 600] if "innerWidth" in params["expression"] else "SECRET " + self.href}}
            if method == "Page.captureScreenshot":
                import base64, io
                b = io.BytesIO(); ns["Image"].new("RGB", (800, 600), MAGENTA).save(b, "PNG"); return {"data": base64.b64encode(b.getvalue()).decode()}
            return {}
    o["never_look"] = ["chase.com"]
    d = Fake()
    img = d.image()
    check("private page: picture black, no screenshot taken", count(img, MAGENTA) == 0 and "Page.captureScreenshot" not in calls, calls)
    calls.clear()
    check("private page: no elements, words, field or title", d.elements() == [] and d.page_text() == "" and d.field() == {} and d.where() == "a private page",
          (d.elements(), d.page_text(), d.field(), d.where()))
    check("private page: no typing, keys, choosing, scrolling into view or upload", d.type("x") == NO and d.key("Enter") is False and d.choose(0, 0, "a") == NO
          and d.reveal(0) is None and d.upload(r"C:\x", 0) == NO, "")
    d.mouse("mousePressed", 5, 5, button="left", clickCount=1); d.click(5, 5)
    check("private page: no mouse event sent", not any(m.startswith("Input.") for m in calls) and "Page.captureScreenshot" not in calls, calls)
    ns["connect_browser"] = lambda: d
    check("read the whole page and page words refuse", ns["read_page"]() is None and ns["page_words"]() is None, "")
    check("job act refused on a private page", ns["private_act"](d, "click", "", (5, 5)) == NO)
    d.href = "https://example.com/?u=chase.com"
    check("another page is read as before", count(d.image(), MAGENTA) == 800 * 600 and "SECRET" in str(d.page_text()) and ns["private_act"](d, "click", "", (5, 5)) is None)
    d.href = "https://chase.com/"
    o["never_look"] = []; calls.clear()
    d.image()
    check("list empty: the page is not even asked for its address", calls == ["Page.captureScreenshot"], calls)
    # selection, the guide, the clipboard history, the answer hotkey, dictation
    o["never_look"] = ["chase.com"]; shown[web.window] = "chase.com"; ns["PRIVATE_ADDRESSES"].clear(); front(web.window)
    asked_ai.clear()
    got_events = []; real_put = ns["events"].put
    ns["events"].put = lambda item, *a: got_events.append(item)
    ns["selection_worker"]("shorten this", "rewrite", web.window, "", None) if ns["selection_worker"].__code__.co_argcount == 5 else None
    check("selection: refused before anything is copied", got_events and got_events[-1][0] == "selection_done" and "never look" in got_events[-1][1][1], got_events)
    got_events.clear()
    ns["guide_worker"].__code__.co_argcount
    import inspect
    ns["guide_worker"](*[area if n == "rect" else None for n in inspect.signature(ns["guide_worker"]).parameters])
    check("guide: says it, takes no picture", got_events and "never look" in got_events[-1][1]["say"], got_events)
    ns["events"].put = real_put
    check("nothing was sent to the AI", not asked_ai, asked_ai)
    # the clipboard: copied in a private window, it is neither kept nor sent to the phone
    o["never_look"] = ["chase.com"]; shown[web.window] = "chase.com"; ns["PRIVATE_ADDRESSES"].clear(); front(web.window)
    ns["clipboard_text"]("account 12345"); time.sleep(.2)
    tells = []; ns["portal_tell"] = lambda **k: tells.append(k)
    check("clipboard from a private window stays on the PC", (ns["clip_to_phone"](), tells)[1][0] == {"t": "clip", "text": ""} and "never look" in tells[1]["text"], tells)
    front(note.window); tells.clear(); ns["clip_to_phone"]()
    check("still private after leaving the window", tells[0]["text"] == "", tells)
    ns["clipboard_text"]("shopping list"); time.sleep(.2); tells.clear(); ns["clip_to_phone"]()
    check("copied elsewhere: sent as before", tells[0]["text"] == "shopping list", tells)
    # the settings panel
    o["never_look"] = []
    def on_window(f):
        done = []; box.root.after(0, lambda: done.append(f())); end = time.time() + 8
        while not done and time.time() < end: time.sleep(.05)
        return done[0] if done else None
    def walk(w):
        yield w
        for c in w.winfo_children(): yield from walk(c)
    def chip(text, nth=0):
        hits = []
        for w in walk(box.never_window):
            if w.winfo_class() == "Canvas":
                if any(w.type(i) == "text" and w.itemcget(i, "text") == text for i in w.find_all()): hits.append(w)
            elif w.winfo_class() in ("Label", "Button") and w.cget("text") == text: hits.append(w)
        return hits[nth]
    def press(text, nth=0):
        def go():
            w = chip(text, nth); w.update(); w.event_generate("<Button-1>", x=5, y=5); w.event_generate("<ButtonRelease-1>", x=5, y=5); box.root.update()
        on_window(go); time.sleep(.6)
    on_window(lambda: ns["never_panel"](box)); time.sleep(.8)
    def add(text):
        def go():
            box.never_field.focus_force(); box.never_field.delete(0, "end"); box.never_field.insert(0, text)
        on_window(go); press("Add")
    add("https://www.chase.com/login"); add("KeePass")
    check("settings: a name typed is added", o["never_look"] == ["chase.com", "KeePass"], o["never_look"])
    press("Take off", 0)
    check("settings: one is taken off", o["never_look"] == ["KeePass"], o["never_look"])
    press("Add banks")
    check("settings: Add banks", 30 < len(o["never_look"]) <= 60 and "chase.com" in o["never_look"], len(o["never_look"]))
    on_window(lambda: box.root.update()); o2 = list(o["never_look"]); ns["options"]["never_look"] = o2
    check("saved to the settings file", "chase.com" in ns["SETTINGS_FILE"].read_text(encoding="utf-8", errors="replace"))
    p = ns["ImageGrab"].grab(all_screens=True); p.save(os.path.join(TMP, "j_panel.png"))
    def fits():
        w = box.never_window; return w.winfo_rooty() >= 0 and w.winfo_rooty() + w.winfo_height() <= w.winfo_screenheight(), (w.winfo_rooty(), w.winfo_height())
    good, size = on_window(fits)
    check("settings: a full list still fits on the screen", good, size)
    press("Done")
    check("Done closes it", box.never_window is None)

start(drive)
