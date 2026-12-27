"""One picture from the camera, with a pretend camera that takes the messages the way Windows does: 0x400 + 25 reads the file
name as one byte a letter, 0x400 + 125 as Windows' own wide letters."""
import os, sys, ctypes, types, tempfile, io
from pathlib import Path
sys.path.insert(0, os.path.dirname(__file__))
from load import load
from PIL import Image
ok = []
def check(name, good, extra=""): ok.append(bool(good)); print(("PASS " if good else "FAIL ") + name, "" if good else extra)
folder = Path(tempfile.mkdtemp()); os.chdir(folder); (folder / "data").mkdir(); sent = []
class Call:
    def __init__(self, do): self.do = do
    def __call__(self, *a): return self.do(*a)
def message(window, what, w, l):
    sent.append(what - 0x400)
    if what - 0x400 in (25, 125):
        name = ctypes.cast(l, ctypes.c_char_p).value.decode() if what == 0x400 + 25 else ctypes.cast(l, ctypes.c_wchar_p).value
        Image.new("RGB", (640, 480), (90, 120, 40)).save(name, "BMP")
    return 1
class Wide(ctypes.c_wchar_p): pass
fake = types.SimpleNamespace(cast=ctypes.cast, c_wchar_p=ctypes.c_wchar_p, c_void_p=ctypes.c_void_p, c_int=ctypes.c_int,
    windll=types.SimpleNamespace(avicap32=types.SimpleNamespace(capCreateCaptureWindowW=Call(lambda *a: 7))))
ns = load(["camera_png"], {"ctypes": fake, "wintypes": types.SimpleNamespace(HWND=1, LPCWSTR=1, DWORD=1, UINT=1, WPARAM=1), "io": io,
    "user32": types.SimpleNamespace(SendMessageW=Call(message), DestroyWindow=lambda w: sent.append("closed")), "DATA_DIR": folder / "data", "Image": Image})
ns["time"] = types.SimpleNamespace(sleep=lambda s: None)
png = ns["camera_png"]()
check("a picture comes back", png[:4] == b"\x89PNG" and Image.open(io.BytesIO(png)).size == (640, 480))
check("the camera is let go", sent[-2:] == [11, "closed"], sent)
check("nothing is left on the disk", not [f for f in folder.rglob("*") if f.is_file()], list(folder.rglob("*")))
print("all good" if all(ok) else "%d FAILED" % (len(ok) - sum(ok)), len(ok))
