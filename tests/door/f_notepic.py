# The words' own window, drawn: run DOOR_NOTE as Ace would and take a picture of it.
import ast, json, os, subprocess, sys, time, ctypes
from ctypes import wintypes
src = open(os.environ["APP"], encoding="utf-8").read()
for node in ast.parse(src).body:
    if isinstance(node, ast.Assign) and getattr(node.targets[0], "id", "") == "DOOR_NOTE": code = ast.literal_eval(node.value)
how = {"text": "Ace is closed. Your phone can still open it.\nTo stop that: Settings, Phone.", "ms": 6000, "font": ["Segoe UI", 10],
       "scaling": 1.333, "bg": "#161514", "fg": "#faf9f5", "pad": [26, 18], "round": 16, "screen": [0, 0, 1280, 800]}
p = subprocess.Popen([sys.executable, "-I", "-c", code, json.dumps(how)])
user32 = ctypes.WinDLL("user32"); user32.FindWindowW.restype = ctypes.c_void_p
time.sleep(3)
w = user32.FindWindowW(None, "Ace is closed")
r = wintypes.RECT(); user32.GetWindowRect(ctypes.c_void_p(w), ctypes.byref(r))
print("window", bool(w), r.left, r.top, r.right, r.bottom, flush=True)
from PIL import ImageGrab
ImageGrab.grab().save(os.environ["APPDATA"] + "\\f_note.png")
p.wait(20)
print("ended", p.returncode); print("END", flush=True)
