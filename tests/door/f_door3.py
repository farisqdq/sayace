# The door under Wine: an Ace that dies just after making its mutex is not a good start; the quit mark.
from f_lib import *
fast(wait=4)
text = Path(FAKE).read_text()
Path(FAKE).write_text(text.replace("end = time.time() + 80", 'end = time.time() + (2 if os.path.exists(D + "\\\\die") else 80)'))
options.update(portal=True, phone_opens=True, safe=False)
ns["save_settings"]()
add_phone()
def up():
    ns["DOOR"]["tried"] = ("", 0.0)
    tend()
    return wait(lambda: door_pid(), 15)
(ROOT / "die").write_text("")
RELAY.update(mode="knock", knock=[ROOM])
check("door up", up())
check("three starts that die 2 s after their mutex", wait(lambda: len(started()) == 3, 35), started())
time.sleep(12)
check("then it rests", len(started()) == 3, len(started()))
(ROOT / "die").unlink()
(ROOT / "door.stamp").write_text("off"); wait(lambda: not ns["door_running"](), 8)
(ROOT / "started.txt").unlink(missing_ok=True)

# Quit while a phone page is open
RELAY["mode"] = "quiet"
mine = fake_ace(); wait(lambda: running("Local\\AceRunning"))
check("door up again", up())
RELAY["mode"] = "knock"
(ROOT / "door.quit").write_text("")     # as door_quit leaves it, while Ace is still running
time.sleep(2)
check("the mark waits while Ace runs", (ROOT / "door.quit").exists())
(ROOT / "started.txt").unlink()           # (that Ace wrote its own line)
close_aces(); mine.wait(10)
time.sleep(12)
check("the page goes on knocking: Ace stays closed", not started(), started())
check("and the mark has been read", not (ROOT / "door.quit").exists())
RELAY["knock"] = []; time.sleep(3)      # (the page is put away)
RELAY["knock"] = [ROOM]
check("after one quiet look a knock opens it", wait(lambda: started(), 10), started())
check("nothing in error.log", not (ROOT / "error.log").exists())
(ROOT / "door.stamp").write_text("off")
close_aces()
done()
