"""Load ace.pyw on Linux for unit tests: the Windows parts are stubbed out."""
import sys, types, ctypes, ctypes.wintypes, os, tempfile
from unittest.mock import MagicMock
for name in ("winreg", "winsound", "google", "google.genai", "PIL", "tkinter", "tkinter.font", "tkinter.filedialog", "tkinter.simpledialog"):
    sys.modules[name] = MagicMock()
ctypes.windll = MagicMock(); ctypes.WinDLL = MagicMock(); ctypes.WINFUNCTYPE = ctypes.CFUNCTYPE
tmp = tempfile.mkdtemp(); os.environ["APPDATA"] = tmp; os.environ["LOCALAPPDATA"] = tmp + "/local"
ns = {"__name__": "ace_test", "__file__": "ace.pyw"}
path = os.environ.get("APP", os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "screen_answer.pyw"))
exec(compile(open(path, encoding="utf-8").read(), path, "exec"), ns)
