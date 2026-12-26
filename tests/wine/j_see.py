import os, sys, random; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from j_lib import *

def drive(box):
    o = ns["options"]; grab = ns["grab_screen"]; area = (0, 0, 1280, 800)
    bank = open_window("Secretbank - accounts", "#ff00ff", 60, 60, 400, 300)
    notes = open_window("Notes", "#00c800", 300, 200, 360, 280)
    front(notes.window); top(bank.window); top(notes.window); time.sleep(.5)
    r = grab(area); plain = count(r, MAGENTA)
    check("list empty: the private colour is in the picture (sanity)", plain > 30000, plain)
    green_before = count(r, GREEN)
    o["never_look"] = ["Secretbank"]
    r = grab(area); r.save(os.path.join(TMP, "j_shot.png"))
    check("private colour gone", count(r, MAGENTA) == 0, count(r, MAGENTA))
    g = count(r, GREEN)
    check("the normal window on top stays visible", g > green_before * .97, (g, green_before))
    br = rect_of(bank.window)
    check("the private part is black with the grey word", count(r, (0, 0, 0), br) > 40000 and sum(
        n for n, c in r.crop(br).getcolors(1 << 24) if 60 < c[0] == c[1] == c[2] < 200) > 20, (br, count(r, (0, 0, 0), br)))
    seen = ns["private_windows"]()
    print("   rects:", [(e[2], e[1], e[3]) for e in seen][:6])
    top(bank.window); time.sleep(.4); r = grab(area)
    check("private on top: still nothing", count(r, MAGENTA) == 0, count(r, MAGENTA))
    front(notes.window)  # (Wine keeps a minimised window's pixels on the screen, so the normal one goes on top first)
    u.ShowWindow(bank.window, 6); time.sleep(.8); r = grab(area)
    check("minimised private window: nothing blacked out over the normal one", count(r, GREEN) > 360 * 280 * .9 and not any(e[2] for e in ns["private_windows"]()), count(r, GREEN))
    u.ShowWindow(bank.window, 9); time.sleep(.6)
    # negative coordinates, as with a screen to the left of the main one
    move(bank.window, -150, -40); time.sleep(.5); r = grab(area)
    check("window partly off the screen at negative coordinates", count(r, MAGENTA) == 0, count(r, MAGENTA))
    r = grab((-400, -200, 880, 600))
    check("picture of an area that starts below zero", count(r, MAGENTA) == 0 and count(r, GREEN) > 1000, (count(r, MAGENTA), count(r, GREEN)))
    move(bank.window, 60, 60)
    # by program file name
    o["never_look"] = ["python.exe"]
    r = grab(area)
    check("by program file name", count(r, MAGENTA) == 0 and count(r, GREEN) == 0, (count(r, MAGENTA), count(r, GREEN)))
    o["never_look"] = ["Secretbank"]
    bank2 = open_window("Secretbank - card", "#ff00ff", 700, 80, 260, 220)
    other = open_window("Photos", "#0000ff", 500, 400, 300, 250)
    # the same while the list is empty must show the colour, so the test can see a leak at all
    o["never_look"] = []
    for w in (bank.window, bank2.window): u.ShowWindow(w, 9); u.ShowWindow(w, 4); top(w)
    move(bank.window, 60, 60); time.sleep(.6)
    check("list empty again: visible", count(grab(area), MAGENTA) > 30000)
    # cost
    extra = [open_window("Plain %d" % k, "#808080", 20 * k, 420 + 8 * k, 160, 100, wait=False) for k in range(16)]
    time.sleep(5)
    u.IsWindowVisible.argtypes = [ctypes.c_void_p]
    def timed(f, n=60):
        t = time.perf_counter()
        for _ in range(n): f()
        return (time.perf_counter() - t) / n * 1000
    grabber = ns["ImageGrab"].grab
    bare = timed(lambda: grabber(bbox=area, all_screens=True))
    o["never_look"] = []
    empty = timed(lambda: ns["private_grab"](area))
    calls = timed(lambda: ns["private_front"](), 2000)
    pt = timed(lambda: ns["private_point"](5, 5), 2000)
    check("list empty: each check costs under 0.1 ms", calls < .1 and pt < .1, (calls, pt))
    o["never_look"] = ["Nothinghere"]
    none = timed(lambda: ns["private_grab"](area))
    o["never_look"] = ["Secretbank"]
    some = timed(lambda: ns["private_grab"](area))
    listing = timed(lambda: ns["private_windows"]())
    print("   windows listed: %d; ms per picture: plain %.2f, list empty %.2f, list with nothing open %.2f, two private windows %.2f; one listing %.2f"
          % (len(ns["private_windows"]()), bare, empty, none, some, listing), flush=True)
    check("list empty adds nothing to a picture", empty - bare < 1.0, (empty, bare))
    check("time added per picture with 20 windows is small", some - bare < 60, some - bare)

start(drive)
