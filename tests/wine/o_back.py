# Going back a version with the whole app: a stand-in for the launcher starts the "newest" code, which goes back, restarts, and must come up as the one before.
import os, re, subprocess, sys, tempfile, time, json
from pathlib import Path
SOURCE = open(os.environ.get("APP", r"Z:\home\user\sayace\screen_answer.pyw"), encoding="utf-8").read()
home = Path(tempfile.mkdtemp()); data = home / "ScreenAnswer"; (data / "versions").mkdir(parents=True); log = home / "log.txt"; ok = []
def check(name, good, extra=""): ok.append(bool(good)); print(("PASS " if good else "FAIL ") + name, extra if not good else "", flush=True)
HOOK = '''
for _n in ("extension_server", "launcher_watch", "wake_watch", "door_watch", "portal_loop", "get_speech", "claude_watch", "update_loop"): globals()[_n] = lambda *a, **k: None
find_claude = lambda: "claude"; claude_warm_ok = lambda: False
def _tell(what):
    with open(%r, "a") as f: f.write("%%s %%s %%d\\n" %% (APP_VERSION, what, os.getpid()))
_note, _init = restart_note, AnswerBox.__init__
def restart_note():
    said = _note(); _tell("note: %%s" %% said) if said else None; return said
def _made(self, *a, **k):
    _init(self, *a, **k); _tell("up"); self.root.after(9000, _later, self)
def _later(self):
    _tell("said: " + repr([i.get("text", "") for i in self.chat_log][-2:]))
    if os.path.exists(%r): os.remove(%r); _tell("back: " + str(quick_command("Go back to the last version.")))
    else: self.root.after(1500, os._exit, 0)
AnswerBox.__init__ = _made
''' % (str(log), str(home / "go"), str(home / "go"))
def version(number): return re.sub(r'^APP_VERSION = "[^"]+"', f'APP_VERSION = "{number}"', SOURCE, count=1, flags=re.M).replace('\nif __name__ == "__main__":\n    main()', HOOK + '\nif __name__ == "__main__":\n    main()')
(home / "new.py").write_text(version("9.02"), encoding="utf-8"); (data / "versions" / "9.01.py").write_bytes(version("9.01").encode("utf-8"))
(data / "settings.json").write_text(json.dumps({"welcomed": True, "seen_version": "9.02", "tuned": 99, "wake": False, "provider": "claude", "start_menu": False, "voice_reply": False}))
(home / "L.py").write_text(f"import os\nsource = open({str(home / 'new.py')!r}, encoding='utf-8').read()\nopen({str(data / 'app.py')!r}, 'w', encoding='utf-8').write(source)\nexec(compile(source, 'screen_answer', 'exec'), {{'__name__': '__main__'}})\n")
(home / "go").write_text("x"); env = dict(os.environ, APPDATA=str(home)); subprocess.Popen([sys.executable, str(home / "L.py")], env=env)
def lines(): return log.read_text().splitlines() if log.exists() else []
def wait(part, sec):
    end = time.time() + sec
    while time.time() < end and not any(part in line for line in lines()): time.sleep(.3)
    return any(part in line for line in lines())
check("the newest one starts", wait("9.02 up", 60), lines()); check("it says that it goes back", wait("Going back from 9.02 to 9.01", 40), lines())
check("the one before it comes up", wait("9.01 up", 60), lines()); check("and says why", wait("9.01 note: I'm back on 9.01. I'll stay on it until something newer than 9.02 comes out.", 20), lines())
wait("9.01 said", 30); check("the news of an update is not told again", not any("Ace updated" in line for line in lines()), lines()); check("only one of them is up", len([line for line in lines() if " up " in line]) == 2, lines())
time.sleep(4); note = json.loads((data / "versions" / "back.json").read_text()); check("the note is there", note["left"] == ["9.02"] and note["use"] == "9.01", note)
errors = (data / "error.log").read_text(encoding="utf-8", errors="replace") if (data / "error.log").exists() else ""; check("nothing went wrong on the way", "Traceback" not in errors, errors[-1500:])
(home / "new.py").write_text(version("9.03"), encoding="utf-8"); subprocess.Popen([sys.executable, str(home / "L.py")], env=env); check("a newer one that comes out runs", wait("9.03 up", 60), lines()[-3:])
time.sleep(13); print("%d/%d END" % (sum(ok), len(ok)), flush=True)
