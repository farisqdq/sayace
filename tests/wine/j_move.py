import os, sys, random; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from j_lib import *

def restack():
    # Wine has no window manager here, and what it draws can fall out of step with the order Windows reports.
    # Switching "topmost" on and off from the back window to the front one draws them in the reported order.
    mine = {u.FindWindowW(None, p.title) for p in running if p.poll() is None}
    order = [entry[0] for entry in ns["private_windows"]() if entry[0] in mine] if ns["options"]["never_look"] else []
    for window in reversed(order): top(window)
def drive(box):
    o = ns["options"]; grab = ns["grab_screen"]; area = (0, 0, 1280, 800)
    bank = open_window("Secretbank - accounts", "#ff00ff", 60, 60, 400, 300)
    notes = open_window("Notes", "#00c800", 300, 200, 360, 280)
    front(notes.window)
    o["never_look"] = ["Secretbank"]
    used = []
    real_cover = ns["private_cover"]
    ns["private_cover"] = lambda image, lists, where: (used.__setitem__(slice(None), lists), real_cover(image, lists, where))[1]
    # the way the phone looks: no waiting, one picture after another
    around = ns["private_around"]; phone = [False]
    ns["private_around"] = lambda take, wait=True: around(take, wait and not phone[0])
    def private_try(where): return real_grab(where)
    real_grab = grab
    def grab(where):
        phone[0] = random.random() < .7
        return real_grab(where)
    # many windows, moving, opening and closing
    o["never_look"] = ["Secretbank"]
    bank2 = open_window("Secretbank - card", "#ff00ff", 700, 80, 260, 220)
    other = open_window("Photos", "#0000ff", 500, 400, 300, 250)
    if os.environ.get('J_PART') == 'slow':
        # the same at the pace of a hand: one move every 300 ms or so, so that most pictures are real ones
        stop2 = threading.Event()
        def slow():
            random.seed(5); windows = [bank.window, bank2.window, notes.window, other.window]
            while not stop2.is_set():
                w = random.choice(windows); what = random.random()
                if what < .7: move(w, random.randint(-100, 1100), random.randint(-20, 650))
                elif what < .85: top(w); restack()
                elif what < .92: u.ShowWindow(w, 0); restack()
                else: u.ShowWindow(w, 4); restack()
                time.sleep(.4)
        for w in (bank.window, bank2.window, notes.window, other.window): u.ShowWindow(w, 9); restack()
        time.sleep(.5)
        threading.Thread(target=slow, daemon=True).start()
        def popups():
            k = 0
            while not stop2.is_set():
                k += 1
                p = open_window("Secretbank - popup %d" % k, "#ff00ff", random.randint(0, 900), random.randint(0, 500), 250, 200, wait=False)
                time.sleep(2.5); p.terminate(); time.sleep(.8)
        threading.Thread(target=popups, daemon=True).start()
        m, bad, black, seen_green, start_at = 0, 0, 0, 0, time.time()
        while m < 230 and time.time() - start_at < float(os.environ.get('J_SECS', '25')):
            r = grab(area); m += 1; c = count(r, MAGENTA)
            if c and bad < 3:
                print("   listed:", [(e[2], e[1], e[3]) for e in ns["private_windows"]()], flush=True)
                for nm, w in (("bank", bank.window), ("bank2", bank2.window), ("notes", notes.window)):
                    print("   ", nm, rect_of(w), "visible", u.IsWindowVisible(ctypes.c_void_p(w)), "iconic", u.IsIconic(ctypes.c_void_p(w)), flush=True)
                print("    magenta box", r.convert("RGB").point(lambda v: v).getbbox(), __import__("PIL.ImageChops").ImageChops.difference(r.convert("RGB"), ns["Image"].new("RGB", r.size, MAGENTA)).convert("L").point(lambda v: 255 if v == 0 else 0).getbbox(), flush=True)
            if c and bad < 6: print('     box', __import__('PIL.ImageChops').ImageChops.difference(r.convert('RGB'), ns['Image'].new('RGB', r.size, MAGENTA)).convert('L').point(lambda v: 255 if v == 0 else 0).getbbox(), [[(e[2], e[1]) for e in l] for l in used], flush=True)
            if c: bad += 1; print("   slow leak", c, flush=True); r.save(os.path.join(TMP, "j_leak_slow.png"))
            if count(r, (0, 0, 0)) > 1280 * 800 - 4000: black += 1
            if count(r, GREEN) > 3000: seen_green += 1
            time.sleep(.02)
        stop2.set(); time.sleep(3.4)  # (the last popup goes within 3.3 s)
        for w in (bank.window, bank2.window, notes.window, other.window): u.ShowWindow(w, 4)
        restack(); top(notes.window); restack(); time.sleep(.2)
        for turn in range(6): r = private_try(area); time.sleep(.2)
        check("and once they hold still it is shown again", count(r, GREEN) > 3000 and count(r, MAGENTA) == 0, (count(r, GREEN), count(r, MAGENTA)))
        check("moving at the pace of a hand: %d pictures, %d all black, %d showing the normal window, no private pixel" % (m, black, seen_green), m >= 25 and bad == 0 and seen_green >= 3, (m, bad, black, seen_green))
        return
    stop = threading.Event(); moves = [0]
    def mover():
        random.seed(3); windows = [bank.window, bank2.window, notes.window, other.window]
        while not stop.is_set():
            w = random.choice(windows); what = random.random()
            if what < .70: move(w, random.randint(-100, 1100), random.randint(-20, 650))
            elif what < .80: top(w); restack()
            elif what < .86: u.ShowWindow(w, 0); restack()
            elif what < .97: u.ShowWindow(w, 4); restack()
            else: u.ShowWindow(w, 4); restack()
            moves[0] += 1
            time.sleep(random.choice((.1, .2, .35)) if os.environ.get('J_PART') == 'steady' else random.choice((.002, .02, .08)))
    threading.Thread(target=mover, daemon=True).start()
    def opener():
        k = 0
        while not stop.is_set():
            k += 1
            p = open_window("Secretbank - popup %d" % k, "#ff00ff", random.randint(0, 900), random.randint(0, 500), 250, 200, wait=False)
            time.sleep(1.6); p.terminate(); time.sleep(.4)
    threading.Thread(target=opener, daemon=True).start()
    worst, leaks, n, began, dark, shown = 0, 0, 0, time.time(), 0, 0
    while n < 240 and time.time() - began < float(os.environ.get('J_SECS', '25')):
        r = grab(area); c = count(r, MAGENTA); n += 1
        if count(r, (0, 0, 0)) > 1280 * 800 - 4000: dark += 1
        if count(r, GREEN) > 3000: shown += 1
        if c: leaks += 1; worst = max(worst, c)
        if c: print('   leak', c, 'box', __import__('PIL.ImageChops').ImageChops.difference(r.convert('RGB'), ns['Image'].new('RGB', r.size, MAGENTA)).convert('L').point(lambda v: 255 if v == 0 else 0).getbbox(), 'used', [[(e[2], e[1]) for e in l if e[1] != (0, 780, 1280, 800) and e[1] != (430, 0, 850, 360)] for l in used], flush=True)
        if c and c == worst: r.save(os.path.join(TMP, "j_leak.png"))
        time.sleep(.01)
    stop.set(); time.sleep(.3)
    print("   pictures %d: %d with a leak, %d all black, %d showing the normal window" % (n, leaks, dark, shown), flush=True)
    check("moving, opening, closing: %d pictures, %d moves, no private pixel" % (n, moves[0]), n >= 60 and leaks == 0, (n, leaks, worst))

start(drive)
