# The door: one start in a while, a rest after three failures, switches, a newer door, two at once, a missing program.
from f_lib import *
fast(wait=2)
options.update(portal=True, phone_opens=True, safe=False)
ns["save_settings"]()
add_phone()

def up():
    ns["DOOR"]["tried"] = ("", 0.0)
    tend()
    return wait(lambda: door_pid(), 15)

def gone(sec=6):
    return wait(lambda: not ns["door_running"](), sec)

# three starts that lead nowhere
(ROOT / "fail").write_text("")
RELAY.update(mode="knock", knock=[ROOM])
check("door up", up())
check("three tries", wait(lambda: len(started()) == 3, 35), started())
times = [float(line.split()[0]) for line in started()]
gaps = [round(b - a, 1) for a, b in zip(times, times[1:])]
check("no sooner than the gap apart (6 s here, a minute really)", gaps and min(gaps) >= 5.8, gaps)
time.sleep(11)
check("then it rests (14 s here, ten minutes really)", len(started()) == 3, len(started()))
check("and tries again after the rest", wait(lambda: len(started()) == 4, 11), len(started()))
RELAY["mode"] = "quiet"
(ROOT / "fail").unlink()

# each switch, read by the door itself (as when Ace is closed right after flipping it: no tending)
for name, flip, back in (("its own switch off", {"phone_opens": False}, {"phone_opens": True}),
                         ("portal off", {"portal": False}, {"portal": True}),
                         ("safe mode", {"safe": True}, {"safe": False})):
    check("door up before: " + name, up())
    options.update(flip); ns["save_settings"]()
    check("the door leaves by itself: " + name, gone())
    ns["DOOR"]["tried"] = ("", 0.0); tend(); time.sleep(2)
    check("and is not started again: " + name, not ns["door_running"]() and (ROOT / "door.stamp").read_text() == "off")
    options.update(back); ns["save_settings"]()
check("door up before removing the phone", up())
ns["change_phones"](lambda d: d.__setitem__("phones", []))
check("the last phone removed: the door leaves", gone())
tend()
check("and no door without a phone", not ns["door_running"]())
add_phone(fresh="abc", last=0, added=time.time() - 90000)
check("a home screen key never opened counts as no phone", not ns["door_wanted"]())
ns["change_phones"](lambda d: d.__setitem__("phones", []))
add_phone()

# a newer door replaces the older one
check("door up", up()); first = door_pid()
ns["APP_VERSION"] = "9.99"
check("an update's door replaces the old one", up() and wait(lambda: door_pid() not in (0, first), 15), (first, door_pid()))
second = door_pid()
k = ctypes.WinDLL("kernel32"); k.OpenProcess.restype = ctypes.c_void_p
def alive(pid):
    h = k.OpenProcess(0x100000, False, pid)
    if not h: return False
    r = k.WaitForSingleObject(ctypes.c_void_p(h), 0); k.CloseHandle(ctypes.c_void_p(h)); return r == 258
check("the old one's process has ended", wait(lambda: not alive(first), 8))

# two doors started at once
(ROOT / "door.stamp").write_text("off"); gone()
tend()  # (nothing yet: tried a moment ago)
conf = json.loads((ROOT / "door.json").read_text())
ns["DOOR"]["tried"] = ("", 0.0); tend(); wait(lambda: door_pid(), 15); (ROOT / "door.stamp").write_text("off"); gone()
(ROOT / "door.stamp").write_text(conf["stamp"]); (ROOT / "door.running").unlink()
python = ns["door_python"]()
both = [subprocess.Popen([str(python), "-I", "-S", str(ROOT / "door.py"), str(ROOT / "door.json")], cwd=str(ROOT)) for _ in range(2)]
wait(lambda: sum(p.poll() is None for p in both) == 1, 25); time.sleep(1)
check("two started at once: one stays", sum(p.poll() is None for p in both) == 1, [p.poll() for p in both])
check("and it is the one that says it runs", door_pid() in [p.pid for p in both if p.poll() is None], (door_pid(), [p.pid for p in both]))

# the program is being unpacked or was taken away: no start, and after a while it leaves
(ROOT / "door.stamp").write_text("off"); gone()
ns["DOOR_TIMES"].update(missing=8, gap=1)
spare = ROOT / "spare.py"; spare.write_text(Path(FAKE).read_text()); sys.argv[0] = str(spare)
(ROOT / "started.txt").unlink()
check("door up", up())
spare.unlink(); RELAY["mode"] = "knock"; time.sleep(5.5)
check("the program missing: a knock starts nothing", not started() and ns["door_running"](), started())
check("missing for long: the door leaves", gone(12))
check("nothing in error.log", not (ROOT / "error.log").exists(), (ROOT / "error.log").exists() and (ROOT / "error.log").read_text())
(ROOT / "door.stamp").write_text("off")
done()
