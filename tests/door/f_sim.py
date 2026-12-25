# Linux: the door's own source, unchanged, run with a pretend clock and pretend Windows at the REAL times.
import ast, ctypes, json, os, sys, tempfile
src = open("/home/user/sayace/screen_answer.pyw", encoding="utf-8").read()
for node in ast.parse(src).body:
    name = getattr(node.targets[0], "id", "") if isinstance(node, ast.Assign) and not isinstance(node.targets[0], ast.Tuple) else ""
    if name == "DOOR_SOURCE": door = ast.literal_eval(node.value)
    if name == "DOOR_TIMES": TIMES = ast.literal_eval(node.value)
assert door.rstrip().endswith("main()")
ok = []
def check(name, good, extra=""):
    ok.append(bool(good)); print(("PASS " if good else "FAIL ") + name, "" if good else extra, flush=True)

class Fake:
    def __getattr__(s, n):
        f = lambda *a: 0
        setattr(s, n, f); return f
ctypes.WinDLL = lambda *a, **k: Fake()

class Clock:
    def __init__(s): s.real, s.jump = 0.0, 0.0             # real: seconds since start (also a freshly booted PC)
    def time(s): return 1000000.0 + s.real + s.jump
    def monotonic(s): return s.real
    def sleep(s, n):
        s.real += n
        s.tick(s.real)

def run(end, knocking, up_for=None, at=lambda t, s: None):
    """One door for `end` seconds. knocking(t): the rooms' numbers (0, 1) with a phone knocking. up_for(n): how long the
    n-th started Ace lives after it made its mutex (None: it never makes it). at: things that happen on the PC."""
    d = tempfile.mkdtemp(); p = lambda n: os.path.join(d, n)
    open(p("settings"), "w").write(json.dumps({"portal": True, "phone_opens": True, "safe": False}))
    keys = ["11" * 32, "22" * 32]
    open(p("phones"), "w").write(json.dumps({"phones": [{"key": k, "added": 0, "last": 5} for k in keys]}))
    open(p("stamp"), "w").write("abc")
    conf = dict(url="x", command="ace", cwd=d, needs=[], settings=p("settings"), phones=p("phones"), stamp_file=p("stamp"),
                running_file=p("running"), quit_file=p("quit"), ace_mutex="A", door_mutex="D", times=TIMES, stamp="abc")
    open(p("conf"), "w").write(json.dumps(conf))
    clock = Clock()
    class World: starts, looks, until, clock_, quit_file = [], [], -1.0, clock, p("quit")
    world = World()
    g = {"__name__": "door"}
    exec(compile(door.rstrip()[:-len("main()")], "door", "exec"), g)
    rooms = [g["room"](k) for k in keys]
    class Sub:
        def Popen(s, *a, **k):
            life = up_for(len(world.starts)) if up_for else None
            world.starts.append(clock.real)
            if life is not None: world.until = clock.real + life
    def knocked(url, asked):
        world.looks.append(clock.real); return {rooms[i] for i in knocking(clock.real)}
    def tick(t):
        at(t, world)
        if t > end: open(p("stamp"), "w").write("off")
    clock.tick = tick
    g.update(time=clock, subprocess=Sub(), unseal=lambda data: data, knocked=knocked, there=lambda name: clock.real < world.until)
    sys.argv[1:] = [p("conf")]
    g["main"]()
    return world

def ace(a, b):
    """Ace is running from a to b."""
    def at(t, w):
        if a <= t < b: w.until = b
    return at

def quit_at(when, extra=lambda t, w: None):
    """Ace runs until `when`, where the user quits it (the mark is left, then it ends)."""
    def at(t, w):
        extra(t, w)
        if t < when: w.until = when
        elif not getattr(w, "marked", False):
            w.marked = True; open(w.quit_file, "w").close()
    return at

print("times used:", TIMES)
always = lambda t: {0}
w = run(3600, always, up_for=lambda n: 3)
check("dies 3 s after making its mutex: three starts, then ten minutes' rest",
      len(w.starts) <= 18 and w.starts[3] - w.starts[2] >= 600, (len(w.starts), [round(t) for t in w.starts[:8]]))
print("   starts in an hour: %d, first at %s" % (len(w.starts), [round(t) for t in w.starts[:6]]))
w = run(3600, always)
check("never makes its mutex: the same", len(w.starts) <= 16 and w.starts[3] - w.starts[2] >= 600, [round(t) for t in w.starts[:8]])
w = run(3600, always, up_for=lambda n: 45)
check("dies 45 s after its mutex: still counted as failed", w.starts[3] - w.starts[2] >= 600, [round(t) for t in w.starts[:8]])
w = run(1500, always, up_for=lambda n: 3 if n in (0, 1) else 120 if n == 2 else 3)
check("a start that stays past the settling time clears the count", w.starts[5] - w.starts[4] < 600 <= w.starts[6] - w.starts[5],
      [round(t) for t in w.starts[:8]])
w = run(7200, lambda t: {0} if t > 300 else set(), up_for=lambda n: 7000, at=lambda t, w: setattr(w.clock_, "jump", -3600.0) if t > 100 else None)
check("clock set back an hour: the knock at 300 s is answered at once", w.starts and w.starts[0] < 312, (w.starts[:2], w.looks[:3]))
w = run(7200, lambda t: {0} if t > 300 else set(), up_for=lambda n: 7000, at=lambda t, w: setattr(w.clock_, "jump", 3600.0) if t > 100 else None)
check("clock set forward an hour: the same", w.starts and w.starts[0] < 312, w.starts[:2])

# Quit at 100 s. The page stops at the PIN screen after 2 minutes and the relay forgets 25 s later.
w = run(600, lambda t: {0} if t < 100 + 145 or 400 < t else set(), up_for=lambda n: 9000, at=quit_at(100))
check("quit with the page open: stays closed while the page goes on knocking", w.starts and w.starts[0] >= 400, w.starts[:2])
check("and a new knock later opens it", w.starts and w.starts[0] < 412, w.starts[:2])
w = run(400, lambda t: {0} if t < 130 or t > 160 else set(), up_for=lambda n: 9000, at=quit_at(100))
check("quiet for one look, then a knock: opened", w.starts and 160 < w.starts[0] < 172, w.starts[:2])
w = run(400, lambda t: {0} if t >= 108 else set(), up_for=lambda n: 9000, at=quit_at(100))
check("a page opened 8 s after the quit is answered", w.starts and w.starts[0] < 122, w.starts[:2])
w = run(400, lambda t: {0} | ({1} if t > 150 else set()), up_for=lambda n: 9000, at=quit_at(100))
check("another phone, not knocking at the quit, is heard while the first page still knocks", w.starts and 150 < w.starts[0] < 162, w.starts[:2])
w = run(600, always, up_for=lambda n: 9000, at=quit_at(100))
check("a page that never stops (PIN typed on it after the quit) is answered after three minutes",
      w.starts and 280 <= w.starts[0] < 295, w.starts[:2])
w = run(300, always, up_for=lambda n: 9000, at=ace(0, 100))
check("no quit mark (crash or kill): a knock opens it after the grace time", w.starts and 109 <= w.starts[0] < 114, w.starts[:2])
w = run(600, always, up_for=lambda n: 9000, at=quit_at(20))
check("quit soon after Ace was opened: not counted as a failed start", w.starts and len(w.starts) == 1, w.starts)
print("%d/%d END" % (sum(ok), len(ok)), flush=True)
