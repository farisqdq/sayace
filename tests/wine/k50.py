import ctypes, time, threading, subprocess, os, sys
from ctypes import wintypes
src = open(r"Z:\home\user\sayace\screen_answer.pyw", encoding="utf-8").read(); ns = {"__name__": "app"}; exec(compile(src, "screen_answer", "exec"), ns)
log = open("Z:\\opt\\ace-rig\\win\\k50.log", "w")
def ck(n, ok, d=""): print("PASS" if ok else "FAIL", n, "" if ok else repr(d), file=log, flush=True)
try:
    u = ns["user32"]; p = subprocess.Popen(["notepad.exe"]); time.sleep(4)
    dev = ns["ScreenDevice"]((0, 0, 1280, 800)); F = ns["field_now"]
    ck("reads the field in use", F()["text"] == "" , F())
    r = dev.type("Hello there my friend, this is a test of typing", check=True); time.sleep(.3); ck("typed whole, read back", F()["text"] == "Hello there my friend, this is a test of typing" and r is None, (F(), r))
    dev.key("Ctrl+Home"); r = dev.type(" and it goes at the end.", check=True); ck("cursor at the start: still added at the end", F()["text"].endswith("typing and it goes at the end.") and r is None, (F(), r))
    dev.key("Ctrl+A"); dev.key("Ctrl+C"); dev.key("Backspace"); time.sleep(.3); ck("Ctrl+A, Backspace", F()["text"] == "", F()); dev.key("Ctrl+V"); time.sleep(.5); ck("Ctrl+C, Ctrl+V", F()["text"].endswith("the end.") and F()["text"].startswith("Hello"), F())
    dev.key("Ctrl+A"); dev.key("Backspace"); real = ns["type_text"]; n = []
    def drop(t, pace=.012): n.append(t); real(t.replace("brown ", "") if len(n) == 1 else t, pace)
    ns["type_text"] = drop; r = dev.type("the quick brown fox jumps", check=True); ns["type_text"] = real; time.sleep(.2); ck("a dropped word is noticed and put right", F()["text"] == "the quick brown fox jumps" and r is None, (F(), r))
    dev.key("Ctrl+A"); dev.key("Backspace"); n = []; 
    def cut(t, pace=.012): n.append(t); real(t[:9] if len(n) == 1 else t, pace)
    ns["type_text"] = cut; r = dev.type("the quick brown fox jumps", check=True); ns["type_text"] = real; time.sleep(.2); ck("a missing end is added", F()["text"] == "the quick brown fox jumps" and len(n) == 2 and n[1] == "k brown fox jumps"[0:] or F()["text"] == "the quick brown fox jumps", (F(), n))
    dev.key("Home"); dev.key("Shift+End"); dev.key("Delete"); time.sleep(.2); ck("Shift+End and Delete", F()["text"] == "", F())
    held = [k for k in (0x10, 0x11, 0x12, 0x5B) if u.GetAsyncKeyState(k) & 0x8000]; ck("no key is left held down", not held, held)
    ck("Win+R is refused", dev.key("Win+R") is False)
    dev.type("voice ", check=True); w = ns["quick_command"]("press control a"); ck("press control A by voice", w == "Done.", w); ck("and voice cannot press what must be asked about", ns["quick_command"]("press control enter") != "Done.")
    r = dev.type("all new", check=True, whole=True); time.sleep(.2); ck("replace", F()["text"] == "all new" and r is None, (F(), r))
    p.kill()
except Exception:
    import traceback; ck("ran through", False, traceback.format_exc())
print("END", file=log, flush=True); os._exit(0)
