# The door: starting, what it holds, memory, a knock with Ace running, closed, killed, unknown room, bad relay.
from f_lib import *
fast()
options.update(portal=True, phone_opens=True, safe=False)
ns["save_settings"]()
tend()
check("no phone connected: no door", not ns["door_running"]() and not (ROOT / "door.py").exists())
add_phone()
spawned = []
Popen = subprocess.Popen
class Spy(Popen):
    def __init__(s, cmd, *a, **k):
        spawned.append((cmd, k))
        super().__init__(cmd, *a, **k)
mine = fake_ace()
wait(lambda: running("Local\\AceRunning"))
ns["subprocess"].Popen = Spy
tend()
ns["subprocess"].Popen = Popen
check("the door starts", wait(lambda: door_pid(), 15), (ROOT / "door.stamp").exists())
pid = door_pid()
command = spawned[0][0]
check("it runs from the copy under ScreenAnswer\\door, named Ace.exe",
      "\\ScreenAnswer\\door\\" in command[0] and command[0].endswith("\\Ace.exe"), command)
tend()
check("tending again starts no second one", len(spawned) == 1 and ns["DOOR"]["ok"] and door_pid() == pid)

# what it holds open: nothing from the runtime an update replaces
k = ctypes.WinDLL("kernel32"); ps = ctypes.WinDLL("psapi")
k.OpenProcess.restype = ctypes.c_void_p
handle = ctypes.c_void_p(k.OpenProcess(0x0410, False, pid))
modules, need = (ctypes.c_void_p * 400)(), wintypes.DWORD()
ps.EnumProcessModules(handle, modules, ctypes.sizeof(modules), ctypes.byref(need))
names = []
for m in modules[:need.value // ctypes.sizeof(ctypes.c_void_p)]:
    text = ctypes.create_unicode_buffer(600)
    ps.GetModuleFileNameExW(handle, ctypes.c_void_p(m), text, 600)
    names.append(text.value)
held = [n for n in names if "\\screenanswer\\runtime\\" in n.lower()]
check("no file of the runtime is loaded by the door (%d modules)" % len(names), names and not held, held)
check("no tkinter, google, PIL or site-packages in it",
      not [n for n in names if any(w in n.lower() for w in ("tkinter", "tcl86", "tk86", "site-packages", "pil\\"))])
class Counters(ctypes.Structure):
    _fields_ = [("cb", wintypes.DWORD), ("faults", wintypes.DWORD)] + [(n, ctypes.c_size_t) for n in
                ("peak", "working", "a", "b", "c", "d", "pagefile", "peakpage")]
time.sleep(3)
mem = Counters(); mem.cb = ctypes.sizeof(mem)
ps.GetProcessMemoryInfo(handle, ctypes.byref(mem), mem.cb)
size = sum(f.stat().st_size for f in Path(command[0]).parent.rglob("*") if f.is_file())
# for comparison, the same Python doing nothing
bare = Popen([command[0], "-I", "-S", "-c", "import time; time.sleep(8)"]); time.sleep(3)
h2 = ctypes.c_void_p(k.OpenProcess(0x0410, False, bare.pid)); base = Counters(); base.cb = ctypes.sizeof(base)
ps.GetProcessMemoryInfo(h2, ctypes.byref(base), base.cb); bare.kill()
print("MEMORY an idle Python in this Wine: working set %.1f MB, commit %.1f MB" % (base.working / 1e6, base.pagefile / 1e6), flush=True)
print("MEMORY working set %.1f MB, commit %.1f MB; copy on disk %.1f MB" % (mem.working / 1e6, mem.pagefile / 1e6, size / 1e6), flush=True)

# knock while Ace runs
RELAY.update(mode="knock", knock=[ROOM], looks=0)
time.sleep(7)
check("a knock while Ace runs: nothing, and the relay is not even asked", RELAY["looks"] == 0 and len(started()) == 1, (RELAY["looks"], started()))

# closed
RELAY["mode"] = "quiet"
close_aces(); mine.wait(10)
gone = time.time()
check("after closing it looks (after the grace time)", wait(lambda: RELAY["looks"] > 0, 12) and time.time() - gone >= 2, time.time() - gone)
check("it asks only for this phone's room", RELAY["asked"] == [ROOM], RELAY["asked"])
(ROOT / "started.txt").unlink()
RELAY["mode"] = "knock"; at = time.time()
check("a knock after it was closed starts Ace", wait(lambda: started(), 8), RELAY)
print("   knock to start: %.1fs (look every %ss in this test)" % (time.time() - at, 1), flush=True)
time.sleep(5)
check("once only, and marked as opened by the phone", len(started()) == 1 and started()[0].split()[1] == "1", started())

# killed
victim = int(started()[0].split()[2])
(ROOT / "started.txt").unlink()
h = ctypes.c_void_p(k.OpenProcess(1, False, victim))
k.TerminateProcess(h, 1)
check("Ace killed: the mutex is gone", wait(lambda: not running("Local\\AceRunning"), 8))
check("a knock after it was killed starts it again", wait(lambda: started(), 15), started())
close_aces()
RELAY["mode"] = "quiet"; time.sleep(7); (ROOT / "started.txt").unlink()

# unknown room and a relay that is down or talks rubbish
for mode in ("unknown", "rubbish", "list", "string", "huge", "null", "error", "down"):
    RELAY.update(mode=mode, looks=0)
    wait(lambda: RELAY["looks"] >= 1, 6); time.sleep(.6)
    check("relay %s: no start, the door stays" % mode, not started() and door_pid() == pid and RELAY["looks"] >= 1, (started(), RELAY["looks"]))
server.shutdown(); server.server_close(); time.sleep(4)
check("relay gone altogether: the door stays", door_pid() == pid and not started())

# its command line and files hold no key
texts = " ".join(command) + "".join((ROOT / n).read_text() for n in ("door.py", "door.json", "door.stamp", "door.running"))
secrets = [KEY, ns["url_key"](KEY), "11" * 64, ROOM]
check("command line and the door's files hold no key, PIN or room", not [s for s in secrets if s in texts])
print("   command:", command[1:3], command[3].split("\\")[-1], command[4].split("\\")[-1], flush=True)
conf = json.loads((ROOT / "door.json").read_text())
check("it starts Ace with exactly the start-with-Windows command", conf["command"] == ns["startup_command"](), conf["command"])
check("nothing in error.log", not (ROOT / "error.log").exists())
options["phone_opens"] = False; tend()
check("switched off: the door leaves", wait(lambda: not ns["door_running"](), 6))
done()
