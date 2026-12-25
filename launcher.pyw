"""Entry point of ScreenAnswer.exe.

Downloads the newest app code at startup and runs it, so the exe itself
never needs rebuilding. Falls back to the last downloaded copy, then to
the copy packed inside the exe, when the download fails.
"""

import sys
import urllib.request
from pathlib import Path

# Not used here: imported so they are packed into the exe for the app code.
import ctypes.wintypes  # noqa: F401
import io, json, os, queue, threading, time  # noqa: F401,E401
import tkinter, tkinter.messagebox, tkinter.simpledialog  # noqa: F401,E401
import PIL.Image, PIL.ImageGrab  # noqa: F401,E401
from google import genai  # noqa: F401
from google.genai import errors, types  # noqa: F401

UPDATE_URL = "https://screen-answer-updates.vercel.app/screen_answer.txt"
CACHE = Path(os.environ.get("APPDATA", Path.home())) / "ScreenAnswer" / "app.py"
BUNDLED = Path(getattr(sys, "_MEIPASS", Path(__file__).parent)) / "screen_answer.pyw"


def newest_source():
    try:
        with urllib.request.urlopen(UPDATE_URL, timeout=5) as response:
            source = response.read().decode("utf-8")
        compile(source, "update", "exec")  # reject a broken or non-Python download
        if "def main(" not in source:
            raise ValueError("not the app")
        CACHE.parent.mkdir(parents=True, exist_ok=True)
        CACHE.write_text(source, encoding="utf-8")
        return source
    except Exception:
        pass
    for path in (CACHE, BUNDLED):
        try:
            return path.read_text(encoding="utf-8")
        except OSError:
            continue
    raise SystemExit("Screen Answer: no app code found.")


exec(compile(newest_source(), "screen_answer", "exec"), {"__name__": "__main__"})
