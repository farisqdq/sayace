# Loads the board's block out of ace.pyw into plain python, to check the layout and the drawing without Wine.
import ast, io, json, os, queue, random, re, socket, sys, threading, time, types, html, base64, subprocess, urllib.request, urllib.parse, collections
from pathlib import Path
from PIL import Image, ImageChops, ImageDraw, ImageStat
src = open(os.environ.get("APP") or os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "screen_answer.pyw"), encoding="utf-8").read()
ns = {k: v for k, v in globals().items() if not k.startswith("__") and k not in ("src", "ns")}
body = ast.parse(src).body
block_from = src.index("# ----- the look-it-up board and the camera")
block_to = src.index("def look_up(query):")
first, last = src[:block_from].count("\n"), src[:block_to].count("\n")
for node in body:
    constant = isinstance(node, ast.Assign) and any(n in ast.unparse(node.targets[0]) for n in (
        "BLACK", "WHITE", "BAD", "GOOD", "SET_BG", "SET_BUTTON", "STOP_WORDS", "LIMIT"))
    if constant or first <= node.lineno <= last or getattr(node, "name", "") in ("blend", "hide_secrets"):
        try:
            exec(compile(ast.Module([node], []), "ace", "exec"), ns)
        except Exception as e:
            if not constant:
                print("skipped", getattr(node, "name", node.lineno), e)
FONTS = "/usr/share/fonts/opentype/inter/"
ns["board_font_file"] = lambda bold: FONTS + ("Inter-SemiBold.otf" if bold else "Inter-Regular.otf")
