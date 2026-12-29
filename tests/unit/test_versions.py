"""Going back a version: the launcher always starts the newest code, so these tests start small stand-ins for whole versions the same way."""
import hashlib, json, os, re, subprocess, sys, tempfile, time
from pathlib import Path
sys.path.insert(0, os.path.dirname(__file__))
from load import load, APP
bad = 0
def check(name, good, extra=""):
    global bad
    bad += not good; print(("PASS " if good else "FAIL ") + name, extra if not good else "")
source = open(APP, encoding="utf-8").read()
top = source[source.index("VERSIONS = Path("):source.index("_older = version_older()")]; top += source[source.index("_older = version_older()"):].split("sys.exit()\n")[0] + "sys.exit()\n"
home = Path(tempfile.mkdtemp()); data = home / "ScreenAnswer"; folder = data / "versions"; folder.mkdir(parents=True)
def version(number, extra=""):  # a whole version in small: the real beginning of the file, then a word on who ran
    return f'import hashlib, json, os, re, sys\nfrom pathlib import Path\nAPP_VERSION = "{number}"\n{top}\n{extra}\nif __name__ == "__main__":\n    print("RAN", APP_VERSION)\n'
def start(number, extra=""):  # what the launcher does
    code = "exec(compile(open(%r).read(), 'screen_answer', 'exec'), {'__name__': '__main__'})" % str(home / "new.py")
    (home / "new.py").write_text(version(number, extra)); done = subprocess.run([sys.executable, "-c", code], env=dict(os.environ, APPDATA=str(home)), capture_output=True, text=True)
    return done.stdout.strip() + done.stderr[-300:]
ran = []
def app(number, running=False, waits="", log=()):
    ran.clear()
    ns = load(["VERSIONS", "VERSION_WAITS", "VERSION_OLD", "VERSION_BACK", "VERSION_SURE", "file_lately", "version_note", "version_code", "version_write", "version_older", "version_order", "version_before", "version_keep", "version_lift", "version_back"],
              {"hashlib": hashlib, "APP_VERSION": number, "DATA_DIR": data, "auto_running": running, "log_error": lambda w: print("ERROR", w), "report": lambda *a: ran.append(a), "restart_now": lambda why: ran.append(why)})
    ns["VERSIONS"] = folder; ns["VERSION_WAITS"]["number"] = waits; ns["activity_lines"] = lambda: list(log)
    class Timer:
        def __init__(self, wait, work, args=()): self.work, self.args = work, args
        def start(self): self.work(*self.args)
    ns["threading"] = type("T", (), {"Timer": Timer}); ns["time"] = type("T", (), {"sleep": lambda s: None, "time": time.time}); return ns
def keep(number): (data / "app.py").write_text(version(number)); app(number)["version_keep"]()
note = lambda: json.loads((folder / "back.json").read_text())
check("the first of them has nothing to go back to", "after the next update" in app("5.70")["version_back"]() and not (folder / "back.json").exists())
keep("5.70"); check("kept once it has run a while", (folder / "5.70.py").exists() and start("5.71") == "RAN 5.71")
keep("5.71"); said = app("5.71")["version_back"]()
check("go back: says so, and restarts", said.startswith("Going back from 5.71 to 5.70.") and any("I'm back on 5.70" in str(r) for r in ran), (said, ran))
check("the newest is downloaded, and the one before it runs", start("5.71") == "RAN 5.70", start("5.71")); check("in its place, not as well", start("5.71").count("RAN") == 1 or start("5.71") == "RAN 5.71")
app("5.70")["version_keep"](); check("it stays up, so its tries start again", note()["tries"] == 0, note()); check("and still there after many starts", [(start("5.71"), app("5.70")["version_keep"]())[0] for _ in range(5)] == ["RAN 5.70"] * 5)
check("a newer one that comes out runs", start("5.72") == "RAN 5.72"); 
keep("5.72"); check("and ends the going back", not (folder / "back.json").exists())
check("the one turned away from was thrown out", not (folder / "5.71.py").exists()); keep("5.71"); app("5.72")["version_back"](); check("back from that one: to the one just before it", start("5.72") == "RAN 5.71"); app("5.71")["version_keep"]()
app("5.71")["version_back"](); check("and once more: both are left out", start("5.72") == "RAN 5.70" and note()["left"] == ["5.71", "5.72"], note())
keep("5.71"); app("5.70")["version_lift"](); check("update yourself: the newest again", start("5.72") == "RAN 5.72")
# an old one that is no help
(folder / "5.71.py").write_text(version("5.71", "raise SystemExit(1)")); app("5.72")["version_back"]()
tries = [start("5.72") for _ in range(5)]; check("an old one that will not stay up is given up on after three starts", tries == ["", "", "", "RAN 5.72", "RAN 5.72"], tries)
app("5.72")["version_back"](); (folder / "5.71.py").write_text(version("5.71", "# changed since")); check("a file that was changed since is not run", start("5.72") == "RAN 5.72")
(folder / "5.71.py").write_text(version("5.71") + "\n)("); check("a broken one is not gone back to", "don't have an older" in app("5.72")["version_back"]())
for what in ("{", "[]", '{"left": "5.72", "use": "5.70"}', '{"left": ["5.72"], "use": "..\\\\..\\\\evil"}', '{"left": ["5.72"], "use": "5.70"}', '{"left": ["5.72"], "use": "5.72", "sha": ""}'):
    (folder / "back.json").write_text(what); check(f"a note that makes no sense: the newest runs {what[:34]}", start("5.72") == "RAN 5.72")
(folder / "back.json").unlink(missing_ok=True); (folder / "5.71.py").write_text(version("5.71"))
for number in ("5.73", "5.74", "5.100"): keep(number)
check("three are kept, by number and not by letter", sorted(p.stem for p in folder.glob("*.py")) == ["5.100", "5.73", "5.74"], sorted(p.stem for p in folder.glob("*.py")))
check("not in the middle of a job", "middle of a job" in app("5.100", True)["version_back"]())
words = app("5.100")["VERSION_BACK"]
for said in ("go back to the last version", "go back to the previous version", "go back to the old version", "undo the update", "undo the last update", "roll back the update", "go back a version", "use the old version", "downgrade", "go back to the version before this one",
             "switch back to the old version", "go back to the last version of ace"): check(f"heard: {said!r}", words.fullmatch(said))
for said in ("go back", "undo that", "go back to the last page", "go back to the last chat", "update yourself", "what version is this", "open the last version of my essay", "go back to the last version of my essay", "use the last one", "undo that update"): check(f"not: {said!r}", not words.fullmatch(said))
lately = [{"kind": "file", "at": time.time() - 60}]; old = [{"kind": "file", "at": time.time() - 3600}, {"kind": "watch", "at": time.time()}]
check("a file changed a minute ago: the old version may be about that", app("5.100", log=lately)["file_lately"]() and not app("5.100", log=old)["file_lately"]() and not app("5.100")["file_lately"]())
sure = app("5.100")["VERSION_SURE"]; check("undo the update is always about Ace", sure.search("undo the update") and sure.search("go back to the last version of ace") and not sure.search("go back to the last version"))
for number in ("5.73", "5.100"): keep(number)
app("5.100", waits="5.101")["version_back"](); check("a newer one that is waiting is left out as well", start("5.101") == "RAN 5.74" and note()["left"] == ["5.100", "5.101"], (start("5.101"), note())); check("and the one after it runs", start("5.102") == "RAN 5.102")
app("5.74")["version_keep"](); (folder / "back.json").chmod(0o444); real = folder / "back.json"; text = real.read_text()
code = "import os\nos.replace = lambda *a: (_ for _ in ()).throw(OSError('disk full'))\n"
(home / "new.py").write_text(version("5.101").replace("import hashlib, json, os, re, sys\n", "import hashlib, json, os, re, sys\n" + code)); done = subprocess.run([sys.executable, "-c", "exec(compile(open(%r).read(), 'screen_answer', 'exec'), {'__name__': '__main__'})" % str(home / "new.py")], env=dict(os.environ, APPDATA=str(home)), capture_output=True, text=True)
check("a full disk: still the version they asked for", done.stdout.strip() == "RAN 5.74" and real.read_text() == text, done.stdout + done.stderr[-300:])
print("all good" if not bad else f"{bad} bad")
