import os, sys, random; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from j_lib import *

def drive(box):
    o = ns["options"]; grab = ns["grab_screen"]; area = (0, 0, 1280, 800)
    NO, LEFT = ns["PRIVATE_NO"], ns["PRIVATE_LEFT"]
    bank = open_window("Secretbank - accounts", "#ff00ff", 60, 200, 400, 300)
    notes = open_window("Notes", "#00c800", 600, 200, 360, 280)
    screen = ns["ScreenDevice"](area); screen.window = notes.window
    inside, outside = (260, 350), (780, 340)
    ctypes.windll.user32.SetProcessDpiAwareness if False else None
    o["never_look"] = ["Secretbank"]; ns["browser"] = None
    # clicks
    front(notes.window)
    before = got(bank).get("clicks")
    check("click_at refuses a private point", ns["click_at"](*inside) is False)
    screen.click(*inside); time.sleep(.5)
    check("screen click leaves the private window alone", got(bank).get("clicks") == before, got(bank))
    screen.click(*outside); time.sleep(.6)
    check("a click in the normal window still works", got(notes).get("clicks") == 1, got(notes))
    check("choose refuses", screen.choose(*inside, "abc") == NO)
    front(notes.window)
    screen.drag((outside[0], outside[1]), inside); time.sleep(.4)
    check("drag into a private window refused", got(bank).get("clicks") == before)
    screen.at = inside; screen.wheel(-3); time.sleep(.4)
    check("wheel over a private window refused", got(bank).get("wheel") == 0, got(bank))
    screen.at = outside; screen.wheel(-3); time.sleep(.6)
    check("wheel over a normal one works", got(notes).get("wheel", 0) >= 1, got(notes))
    # typing and keys with the private window in front
    front(bank.window)
    check("the private window is in front", u.GetForegroundWindow() == bank.window, (u.GetForegroundWindow(), bank.window))
    k = got(bank).get("keys")
    check("press_keys refuses", ns["press_keys"]("Ctrl+A") is False)
    ns["type_text"]("hello"); time.sleep(.6)
    check("type_text types nothing into it", got(bank).get("keys") == k, got(bank))
    check("window_elements gives nothing", ns["window_elements"]() == [] and screen.elements() == [])
    check("field_now reads nothing", ns["field_now"]()["text"] is None)
    screen.window = bank.window
    check("where() names no title", screen.where() == "a private window", screen.where())
    check("screen.type refuses", screen.type("hello") == NO)
    front(notes.window); screen.window = notes.window
    ns["type_text"]("hi"); time.sleep(.6)
    check("typing into a normal window still works", "hi" in got(notes).get("keys", ""), got(notes))
    # what a job asks before it acts
    act = ns["private_act"]
    for name, args in [("click", ("", inside)), ("type", ("x", inside)), ("replace", ("x", inside)), ("secret", ("x", inside)), ("select", ("x", inside)), ("scroll", ("down", inside))]:
        check("job %s in the private window refused" % name, act(screen, name, *args) == NO)
    check("job click elsewhere allowed", act(screen, "click", "", outside) is None)
    front(bank.window)
    check("job key with private in front refused", act(screen, "key", "Enter", None) == NO and act(screen, "type", "x", None) == NO)
    front(notes.window)
    check("job key with a normal window in front allowed", act(screen, "key", "Enter", None) is None)
    o["never_look"] = ["Secretbank", "chase.com"]
    check("job navigate to a private address refused", all(act(screen, "navigate", a, None) == NO for a in ("chase.com", "https://www.chase.com/login")) and act(screen, "navigate", "https://example.com/?q=chase.com", None) is None)
    check("wait and done are never refused", act(screen, "wait", "", None) is None and act(screen, "done", "", None) is None)
    # the window list, titles and the user's own window commands
    handle, title = ns["named_window"]("secretbank")
    check("named_window gives the handle and no title", handle == bank.window and title == "", (handle, title))
    check("named_window of a normal one keeps its title", ns["named_window"]("notes")[1] == "Notes", ns["named_window"]("notes"))
    front(notes.window); ns["outside_window"]["handle"] = bank.window
    r = ns["window_command"]("secretbank", "minimize"); time.sleep(.8)
    u.IsIconic.argtypes = [ctypes.c_void_p]
    check("the user's own window command still works, without the title", u.IsIconic(bank.window) and "accounts" not in str(r), r)
    u.ShowWindow(bank.window, 9); time.sleep(.6)
    # words about the screen
    front(bank.window); ns["outside_window"]["handle"] = bank.window
    asked_ai.clear()
    a = ns["quick_command"]("what is on my screen")
    check("what is on my screen, private in front: said at once", a == "I don't look at Secretbank. It's on your never look list." and not asked_ai, (a, asked_ai))
    check("read this", ns["quick_command"]("read this") == a, ns["quick_command"]("read this"))
    r = ns["private_in_front"]
    o["never_look"] = []
    check("never look at this app", "python.exe" not in str(ns["quick_command"]("never look at this")) and len(o["never_look"]) == 1, o["never_look"])
    print("   added:", o["never_look"], flush=True)
    o["never_look"] = []
    front(bank.window)
    check("never look at this site without a browser", "site's name" in ns["quick_command"]("never look at this site") and not o["never_look"])
    a = ns["quick_command"]("never look at Secretbank - accounts")
    check("an open window by its title", o["never_look"] == ["Secretbank - accounts"] or o["never_look"] == ["accounts"], (a, o["never_look"]))
    o["never_look"] = []
    check("an ordinary sentence is left to the AI", ns["never_command"]("never look at the answers first") is None and not o["never_look"])
    print("   installed app lookup:", ns["private_known_app"]("nonexistent thing zz") == "", flush=True)
    # phone words
    o["never_look"] = ["Secretbank"]
    box.chat_log.clear()
    ns["PORTAL"]["inside"] = True
    said = []
    real = box.chat_say; box.chat_say = lambda t, *a, **k: said.append(t)
    box.call_soon = None
    box.phone_said("you can look at Secretbank again"); 
    check("taking off from the phone refused", o["never_look"] == ["Secretbank"] and said and "at the PC" in said[0], (said, o["never_look"]))
    box.chat_say = real; ns["PORTAL"]["inside"] = False
    a = ns["quick_command"]("you can look at Secretbank again")
    check("taking off at the PC works", o["never_look"] == [] and "again" in a, a)
    # phone picture
    o["never_look"] = ["Secretbank"]
    eye = ns["ScreenEye"]()
    size = (640, 400)
    front(notes.window)
    def phone():
        return ns["Image"].frombuffer("RGB", size, ns["private_take"](eye, area, size), "raw", "BGRX", 0, 1)
    o["never_look"] = []
    plain = count(phone(), MAGENTA)
    o["never_look"] = ["Secretbank"]
    pic = phone()
    check("phone picture: private colour shown with an empty list, gone with the entry", plain > 5000 and count(pic, MAGENTA) == 0 and count(pic, GREEN) > 5000, (plain, count(pic, MAGENTA), count(pic, GREEN)))
    point = ns["private_point"](*inside)
    check("a phone tap on the private window is known", point == "Secretbank", point)
    tells = []
    real_tell = ns["portal_tell"]; ns["portal_tell"] = lambda **k: tells.append(k)
    was = got(bank).get("clicks")
    ns["point_work"](inside[0], inside[1], "click"); time.sleep(.5)
    check("phone point on it: said, not clicked", got(bank).get("clicks") == was and any("never look" in t.get("text", "") for t in tells), tells)
    ns["portal_tell"] = real_tell
    # proof, clipboard history
    front(bank.window)
    saved = []
    ns["save_proof"] = lambda png, title: saved.append(title) or "x"
    try: ns["proof_now"]()
    except Exception as e: print("   proof_now:", repr(e), flush=True)
    check("proof picture: the title is left out", saved == [""], saved)
    # the whole list fails
    front(notes.window)
    real_list = ns["private_windows"]
    def boom(): raise OSError("x")
    ns["private_windows"] = boom
    notes_pc = []
    real_put = ns["events"].put
    ns["events"].put = lambda item, *a: notes_pc.append(item) if item[0] == "pc_note" else real_put(item, *a)
    pics = [grab(area), grab(area), phone()]
    check("listing fails: black pictures", all(count(p, MAGENTA) == 0 and count(p, GREEN) == 0 for p in pics), [count(p, GREEN) for p in pics])
    check("listing fails: told once", len(notes_pc) == 1, notes_pc)
    check("listing fails: no click", ns["click_at"](*outside) is False)
    o["never_look"] = []
    check("listing fails but the list is empty: a normal picture", count(grab(area), GREEN) > 10000)
    ns["private_windows"] = real_list; ns["events"].put = real_put
    # the real listing failing part way
    o["never_look"] = ["Secretbank"]; ns["PRIVATE_TOLD"]["broke"] = False
    real_name = ns["private_name_of"]
    ns["private_name_of"] = lambda *a, **k: (_ for _ in ()).throw(ValueError())
    p = grab(area)
    check("a failure inside the listing gives a black picture", count(p, GREEN) == 0 and count(p, MAGENTA) == 0)
    ns["private_name_of"] = real_name

start(drive)
